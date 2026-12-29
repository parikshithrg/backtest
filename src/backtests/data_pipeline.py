"""Reusable pull -> capture -> normalise -> validate -> seal orchestration."""
from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
import uuid

from .stock_history_scope import STOCK_START
from .data_store import atomic_json, digest, encoded, utc_now
from .data_validation import validate
from .market_provider import windows


@dataclass(frozen=True)
class PullRequest:
    symbol: str
    end: date
    completed_through: date
    start: date | None = None
    refresh: bool = False
    def __post_init__(self):
        if not isinstance(self.symbol,str) or not self.symbol.strip():raise ValueError('stock symbol/name required')
        if type(self.end) is not date or type(self.completed_through) is not date:raise ValueError('date-only cutoffs required')
        if self.end>self.completed_through:raise ValueError('requested end exceeds completed-session cutoff')
        if self.start is not None and (type(self.start) is not date or self.start>self.end):raise ValueError('invalid start/end')


class DataPipeline:
    def __init__(self,store,provider,known_issues=None,progress=None):
        if known_issues is None:
            known_issues=json.loads((Path(__file__).resolve().parents[2]/'data/reference/known_market_data_issues.json').read_text())['issues']
        self.store=store;self.provider=provider;self.known_issues=tuple(known_issues)
        self.progress=progress or (lambda event:None)
    def pull(self,request):
        job_id=uuid.uuid4().hex;path=self.store.root/'jobs'/(job_id+'.json')
        job=dict(job_id=job_id,status='RUNNING',started_at_utc=utc_now(),request=dict(
            symbol=request.symbol,start=request.start.isoformat() if request.start else None,
            end=request.end.isoformat(),completed_through=request.completed_through.isoformat(),refresh=request.refresh),
            captures=[],steps_done=0)
        def update(phase,**extra):
            job.update(phase=phase,**extra);atomic_json(path,job)
            self.progress(dict(job_id=job_id,status=job['status'],phase=phase,steps_done=job['steps_done'],
                               steps_total=job.get('steps_total'),**({'dataset_id':job['dataset_id']} if 'dataset_id' in job else {})))
        update('resolve_symbol')
        try:
            instrument,capture=self.provider.resolve(request.symbol,refresh=request.refresh)
            job['captures'].append(capture)
            listing=date.fromisoformat(instrument['listing_date'])
            start=max(request.start or listing,date.fromisoformat(STOCK_START))
            if start<listing:start=listing
            if start>request.end:raise ValueError('requested period ends before NSE listing')
            chunks=tuple(windows(start,request.end));job['steps_total']=1+3*len(chunks)
            job['steps_done']=1;raw_bars=[];actions=[];sessions=[]
            for phase,method in [('prices',self.provider.prices),('actions',self.provider.actions),('calendar',self.provider.calendar)]:
                for left,right in chunks:
                    update(phase,window_start=left.isoformat(),window_end=right.isoformat())
                    rows,capture=method(instrument,left,right,refresh=request.refresh) if phase!='calendar' else method(left,right,refresh=request.refresh)
                    job['captures'].append(capture);job['steps_done']+=1
                    if phase=='prices':
                        if any(r.get('source_sha256')!=capture['sha256'] for r in rows):raise ValueError('bar/capture provenance mismatch')
                        raw_bars.extend(rows)
                    elif phase=='actions':actions.extend(rows)
                    else:sessions.extend(rows)
                    update(phase)
            # The reference index is an independent session comparison, not an
            # assertion that its archive is an exhaustive exchange calendar.
            calendar=dict(basis=self.provider.calendar_basis,sessions=sorted(set(sessions)))
            update('validate')
            bars,report=validate(raw_bars,instrument,start,request.end,request.completed_through,calendar,self.known_issues)
            # Identical action observations can recur in overlapping provider outputs.
            actions=sorted({digest(encoded(a)):a for a in actions}.values(),key=lambda a:(a.get('ex_date') or '',a.get('purpose') or ''))
            metadata=dict(provider=self.provider.name,price_basis=self.provider.price_basis,
                interval='1d',requested_start=request.start.isoformat() if request.start else STOCK_START,working_start=STOCK_START,
                effective_start=start.isoformat(),requested_end=request.end.isoformat(),
                completed_through=request.completed_through.isoformat(),listing_coverage=instrument['listing_basis'],
                captures=job['captures'],issues_sha256=digest(encoded(self.known_issues)),
                action_coverage='provider observations only; empty response is not certified absence',
                data_origin='historical')
            files={'instrument.json':encoded(instrument),'bars.jsonl':b''.join(encoded(r) for r in bars),
                   'actions.json':encoded(actions),'calendar.json':encoded(calendar),'validation.json':encoded(report)}
            dataset_id=self.store.seal(files,metadata)
            update('complete',status='COMPLETE' if not report['errors'] else 'QUARANTINED',dataset_id=dataset_id,
                   validation_status=report['status'],finished_at_utc=utc_now())
            return dataset_id
        except Exception as error:
            update('failed',status='FAILED',error_type=type(error).__name__,error=str(error),finished_at_utc=utc_now())
            raise


def inspect_dataset(store,dataset_id):
    manifest,files=store.load(dataset_id)
    return dict(dataset_id=dataset_id,instrument=json.loads(files['instrument.json']),
        metadata=manifest['payload']['metadata'],validation=json.loads(files['validation.json']),
        actions=json.loads(files['actions.json']))


def compare_datasets(store,before_id,after_id):
    _,before=store.load(before_id);_,after=store.load(after_id)
    a=json.loads(before['instrument.json']);b=json.loads(after['instrument.json'])
    if any(a[k]!=b[k] for k in ('exchange','symbol','series','isin')):raise ValueError('cannot compare different instrument identities')
    def rows(body):return {r['session']:r for r in map(json.loads,body.splitlines())}
    old,new=rows(before['bars.jsonl']),rows(after['bars.jsonl'])
    changed=[]
    for day in sorted(old.keys()&new.keys()):
        fields=[k for k in old[day] if k!='source_sha256' and old[day][k]!=new[day][k]]
        if fields:changed.append(dict(session=day,fields=fields,before=old[day],after=new[day]))
    return dict(before=before_id,after=after_id,added=sorted(new.keys()-old.keys()),
                removed=sorted(old.keys()-new.keys()),changed=changed,
                actions_changed=[{k:v for k,v in r.items() if k!='source_sha256'} for r in json.loads(before['actions.json'])]
                    !=[{k:v for k,v in r.items() if k!='source_sha256'} for r in json.loads(after['actions.json'])])
