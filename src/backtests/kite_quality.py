"""Full-source Kite assessment and isolated analytical dataset publication.

No strategy runs, price repairs, action reapplication or execution admission.
"""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timedelta
import csv
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sqlite3

from .kite_collection import ROOT,HOME,atomic,now

POLICY=ROOT/'config/kite_quality_policy_v1.json'
ACTION_SOURCE=ROOT/'outputs/bulk-evidence-20261215/actions/per_stock_v3.json'
RAW_NSE=ROOT/'data/public_collection/market.sqlite3'


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def readonly(path):
    c=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True,timeout=60);c.row_factory=sqlite3.Row;return c


class CSVStream:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.file=self.path.open('wb');self.gz=gzip.GzipFile(filename='',fileobj=self.file,mode='wb',compresslevel=3,mtime=0)
        self.text=io.TextIOWrapper(self.gz,encoding='utf-8',newline='');self.writer=csv.writer(self.text,lineterminator='\n')
        self.writer.writerow(['timestamp','open','high','low','close','volume','source_task_id','source_row_number','window_id'])
        self.count=0
    def row(self,r,window=''):
        self.writer.writerow([r['time'],*r['values'],r['task'],r['row'],window]);self.count+=1
    def close(self):self.text.close();self.file.close()
    def __del__(self):
        try:self.close()
        except Exception:pass


class JSONStream:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.file=self.path.open('wb');self.gz=gzip.GzipFile(filename='',fileobj=self.file,mode='wb',compresslevel=3,mtime=0)
        self.text=io.TextIOWrapper(self.gz,encoding='utf-8');self.count=0
    def row(self,obj):
        self.text.write(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');self.count+=1
    def close(self):self.text.close();self.file.close()
    def __del__(self):
        try:self.close()
        except Exception:pass


def valid_candle(raw,task):
    if not isinstance(raw,list) or len(raw)!=6:return None,'INVALID_SCHEMA'
    try:
        t=datetime.fromisoformat(raw[0])
        if t.utcoffset()!=timedelta(hours=5,minutes=30):return None,'INVALID_TIMEZONE'
        day=t.date().isoformat()
        if not task['start']<=day<=task['end']:return None,'OUTSIDE_REQUEST_DATES'
        if any(isinstance(x,bool) or not isinstance(x,(int,float)) for x in raw[1:]):return None,'INVALID_NUMERIC_TYPE'
        o,h,l,c,v=raw[1:]
        if not all(math.isfinite(x) for x in [o,h,l,c,v]):return None,'NONFINITE_VALUE'
        if min(o,h,l,c)<=0 or l>min(o,c) or h<max(o,c) or l>h:return None,'INVALID_OHLC'
        if v<0 or v!=int(v):return None,'INVALID_VOLUME'
        if task['interval']=='5minute' and (t.second or t.microsecond or (t.hour*60+t.minute-555)%5):return None,'MISALIGNED_FIVE_MINUTE'
        return dict(time=t.isoformat(),day=day,minute=t.hour*60+t.minute,values=raw[1:],task=task['id']),None
    except (ValueError,TypeError,IndexError,OverflowError):return None,'INVALID_TIMESTAMP_OR_VALUES'


def normalize_day(records,interval):
    """Return unique valid copies, discarded identical copies, conflict state."""
    unique={};discarded=[];conflict=False;observed=[]
    for r in sorted(records,key=lambda x:(x['time'],x['task'],x['row'])):
        key=r['day'] if interval=='day' else r['time']
        if key not in unique:unique[key]=r;observed.append(r)
        elif unique[key]['values']==r['values']:discarded.append(r)
        else:observed.append(r);conflict=True
    return observed,discarded,conflict


def assess_stock(args):
    symbol,work,snapshot,action= args
    work=Path(work);folder=work/'stocks'/symbol;folder.mkdir(parents=True,exist_ok=True)
    policy=json.loads((work/'policy.json').read_text());plan=json.loads((work/'plan.json').read_text())
    member=next(r for r in plan['constituents'] if r['Symbol']==symbol)
    c=readonly(snapshot)
    tasks=[dict(r) for r in c.execute("SELECT * FROM tasks WHERE symbol=? ORDER BY interval,start,id",(symbol,))]
    receipts={}
    for r in c.execute("SELECT task_id,url,sha,status FROM receipts WHERE task_id IN(SELECT id FROM tasks WHERE symbol=?) AND status=200",(symbol,)):
        receipts.setdefault((r['task_id'],r['sha']),[]).append(r['url'])
    known=[dict(r) for r in c.execute('SELECT session,code,detail FROM issues WHERE symbol=? AND task_id<0',(symbol,))]
    c.close()
    audit=JSONStream(folder/'audit.jsonl.gz');by_interval={k:defaultdict(list) for k in ['day','5minute']}
    bad=defaultdict(Counter);source_meta=[];counters=Counter();day_flags=defaultdict(set)
    token_set=set();bar_counts=Counter()
    for task in tasks:
        if task['status']!='COMPLETE':raise ValueError('Incomplete source task: '+symbol)
        key=(task['id'],task['sha'])
        if key not in receipts:raise ValueError('Missing native receipt: '+symbol)
        from urllib.parse import urlsplit,parse_qs
        matches=[]
        for url in receipts[key]:
            u=urlsplit(url);q=parse_qs(u.query)
            matches.append(u.netloc=='api.kite.trade' and u.path==f"/instruments/historical/{task['token']}/{task['interval']}" and q.get('from')==[task['start']+' 00:00:00'] and q.get('to')==[task['end']+' 23:59:59'])
        if not any(matches):raise ValueError('Request binding mismatch: '+symbol)
        obj=HOME/'objects'/task['sha'][:2]/(task['sha']+'.json.gz')
        body=gzip.decompress(obj.read_bytes())
        if hashlib.sha256(body).hexdigest()!=task['sha']:raise ValueError('Native hash mismatch: '+symbol)
        payload=json.loads(body)
        if payload.get('status')!='success' or not isinstance(payload['data']['candles'],list):raise ValueError('Native candle schema: '+symbol)
        rows=payload['data']['candles']
        if len(rows)!=task['rows']:raise ValueError('Native row count mismatch: '+symbol)
        interval=task['interval'];bar_counts[interval]+=len(rows);counters['source_objects_verified']+=1;token_set.add(task['token'])
        source_meta.append({k:task[k] for k in ['id','interval','start','end','token','sha','rows']})
        prior_time=None
        if not rows:
            counters['empty_requests']+=1;audit.row(dict(code='EMPTY_REQUEST_WINDOW',task_id=task['id'],interval=interval,start=task['start'],end=task['end']))
        for number,raw in enumerate(rows):
            r,err=valid_candle(raw,task)
            if err:
                # JSON textual rendering preserves even nonfinite provider tokens
                # without putting NaN into the normalized artifact schema.
                day=raw[0][:10] if isinstance(raw,list) and raw and isinstance(raw[0],str) else ''
                bad[interval][day]+=1;counters['invalid_rows']+=1
                audit.row(dict(code=err,interval=interval,session=day,task_id=task['id'],row_number=number,raw_row_json=json.dumps(raw,allow_nan=True)))
                continue
            r['row']=number
            if prior_time and r['time']<prior_time:
                counters['unordered_rows']+=1;day_flags[(interval,r['day'])].add('SOURCE_UNORDERED_TIMESTAMPS')
            prior_time=r['time']
            if r['values'][4]==0:day_flags[(interval,r['day'])].add('ZERO_VOLUME_LIQUIDITY_REVIEW');counters['zero_volume_rows']+=1
            by_interval[interval][r['day']].append(r)
    normalized={};conflicts={};duplicates=Counter()
    for interval,days in by_interval.items():
        normalized[interval]={};conflicts[interval]=set()
        for day,records in days.items():
            unique,removed,conflict=normalize_day(records,interval)
            normalized[interval][day]=unique
            for row in removed:
                duplicates[interval]+=1;audit.row(dict(code='IDENTICAL_DUPLICATE_REMOVED',interval=interval,session=day,discarded_source=row))
            if conflict:
                conflicts[interval].add(day);day_flags[(interval,day)].add('CONFLICTING_DUPLICATES')
    expected=set();reference_rows=0;reference_hash=hashlib.sha256()
    native=readonly(RAW_NSE)
    for row in native.execute('SELECT session,sha FROM observations WHERE series_id=? ORDER BY session,sha',('NSE:'+symbol,)):
        expected.add(row['session']);reference_hash.update((row['session']+'|'+row['sha']+'\n').encode());reference_rows+=1
    native.close()
    action_boundaries=sorted({e['ex_date'] for e in action.get('events',[]) if set(e['kinds'])&{'rights','merger','demerger'}})
    event_records=[{k:e[k] for k in ['ex_date','kinds','subject_as_returned','source_references'] if k in e} for e in action.get('events',[])]
    # Both datasets keep their native basis; discrepancies block mixing, not
    # independent single-timeframe analysis of otherwise valid observations.
    basis_rows=[]
    for day in sorted(set(normalized['day'])&set(normalized['5minute'])):
        ds=normalized['day'][day];mins=normalized['5minute'][day]
        if day in conflicts['day'] or not ds or not mins:continue
        dh,dl=ds[0]['values'][1:3];ih=max(r['values'][1] for r in mins);il=min(r['values'][2] for r in mins)
        if abs(dh-ih)>max(.05,.001*abs(dh)) or abs(dl-il)>max(.05,.001*abs(dl)):
            for interval in ['day','5minute']:day_flags[(interval,day)].add('MIXED_TIMEFRAME_RANGE_BASIS_REVIEW')
            basis_rows.append(dict(session=day,daily_high=dh,intraday_high=ih,daily_low=dl,intraday_low=il))
    outputs={};all_artifacts={}
    for interval in ['day','5minute']:
        observed=CSVStream(folder/(interval+'_observed.csv.gz'));usable=CSVStream(folder/(interval+'_usable.csv.gz'))
        quality=JSONStream(folder/(interval+'_sessions.jsonl.gz'));windows=[];current=None;window_id=0
        dates=set(normalized[interval])|set(bad[interval]);valid_dates=set(normalized[interval])
        lower=min(valid_dates) if valid_dates else None;upper=max(valid_dates) if valid_dates else None
        calendar=sorted(dates|{d for d in expected if lower and lower<=d<=upper})
        if interval=='5minute':calendar=sorted(set(calendar)|{d for d in normalized['day'] if lower and lower<=d<=upper})
        excluded=Counter();usable_days=[];observed_count=0;gap_days=0;last_date=None;basis_blocked=0
        for day in calendar:
            records=normalized[interval].get(day,[]);flags=set(day_flags[(interval,day)]);reasons=[]
            if bad[interval][day]:reasons.append('INVALID_SOURCE_ROWS_IN_SESSION')
            if day in conflicts[interval]:reasons.append('CONFLICTING_DUPLICATES')
            if not records:
                reasons.append('ABSENT_OR_ALL_INVALID_SESSION');gap_days+=1
            for r in records:observed.row(r);observed_count+=1
            if interval=='5minute' and records:
                starts={r['minute'] for r in records};missing=set(range(555,930,5))-starts;outside=starts-set(range(555,930,5))
                if outside:reasons.append('NONSTANDARD_SESSION_SCHEDULE_REVIEW')
                elif missing:reasons.append('INCOMPLETE_REGULAR_TEMPLATE_SESSION')
                if symbol in ['HDFCBANK','INFY'] and day in ['2019-09-18','2019-09-23']:
                    reasons.append('UNRESOLVED_PILOT_UNDERLYING_MINUTE_ABSENCE')
            else:missing=set();outside=set()
            boundary=[d for d in action_boundaries if (last_date is None or last_date<d) and d<=day]
            if reasons or boundary:
                if current:windows.append(current);current=None
            if not reasons:
                if current is None:
                    window_id+=1;current=dict(window_id=f'W{window_id:06}',start=day,end=day,sessions=0,bars=0,
                        start_reason='KNOWN_RIGHTS_MERGER_DEMERGER_BOUNDARY' if boundary else 'START_OR_AFTER_EXCLUDED_OR_ABSENT_SESSION',
                        clock='OBSERVED_WITH_RAW_NSE_REFERENCE_ABSENCE_FLAGS_NOT_CERTIFIED_EXCHANGE_CALENDAR')
                current['end']=day;current['sessions']+=1;current['bars']+=len(records);usable_days.append(day)
                for r in records:usable.row(r,current['window_id'])
            else:
                for reason in reasons:excluded[reason]+=1
                if records:audit.row(dict(code='SESSION_QUARANTINED',interval=interval,session=day,reasons=reasons,structurally_valid_rows_retained_in_observed=len(records)))
            if 'MIXED_TIMEFRAME_RANGE_BASIS_REVIEW' in flags:basis_blocked+=1
            quality.row(dict(session=day,observed_bars=len(records),invalid_source_rows=bad[interval][day],
                usable=not reasons,quarantine_reasons=reasons,review_flags=sorted(flags),
                missing_template_starts=[f'{m//60:02}:{m%60:02}' for m in sorted(missing)],outside_template_starts=sorted(outside),
                known_action_boundaries=boundary,mixed_timeframe_allowed='MIXED_TIMEFRAME_RANGE_BASIS_REVIEW' not in flags))
            last_date=day
        if current:windows.append(current)
        observed.close();usable.close();quality.close()
        (folder/(interval+'_windows.json')).write_text(json.dumps(windows,sort_keys=True,separators=(',',':'))+'\n')
        outputs[interval]=dict(source_rows=bar_counts[interval],observed_rows=observed.count,usable_rows=usable.count,
            invalid_source_rows=sum(bad[interval].values()),identical_duplicates_removed=duplicates[interval],
            observed_first=lower,observed_last=upper,usable_first=usable_days[0] if usable_days else None,
            usable_last=usable_days[-1] if usable_days else None,usable_sessions=len(usable_days),
            windows=len(windows),longest_window_sessions=max((w['sessions'] for w in windows),default=0),
            whole_absent_or_all_invalid_sessions=gap_days,excluded_session_reasons=dict(excluded),
            mixed_timeframe_blocked_sessions=basis_blocked,
            research_role='REFERENCE_ONLY_NON_ORDINARY_SECURITY' if member['Series']=='RR' else 'CONDITIONAL_SINGLE_TIMEFRAME_ANALYTICAL',
            intraday_eligibility='REVIEW_NOT_ESTABLISHED',execution_ready=False)
    audit.close()
    (folder/'basis_differences.json').write_text(json.dumps(basis_rows,separators=(',',':'),sort_keys=True)+'\n')
    for p in folder.iterdir():
        if p.is_file() and p.name!='assessment.json':all_artifacts[p.name]=sha(p)
    assessment=dict(schema='KITE_STOCK_QUALITY_V1',symbol=symbol,member=member,intervals=outputs,
        source_objects_verified=counters['source_objects_verified'],source_tasks=source_meta,
        native_tokens=sorted(token_set),counters=dict(counters),known_collection_flags=known,
        raw_nse_reference=dict(rows=reference_rows,session_source_digest=reference_hash.hexdigest()),
        event_boundaries=action_boundaries,event_evidence=event_records,artifact_sha256=all_artifacts,
        price_basis='KITE_PROVIDER_ADJUSTED_UNRECONCILED',execution_ready=False,
        historical_certification='REVIEW',mixed_timeframe_basis_certified=False,
        global_flags=['RETROSPECTIVE_CURRENT_MEMBERSHIP','PROVIDER_ADJUSTMENT_HISTORY_REVIEW','HISTORICAL_INFORMATION_AVAILABILITY_REVIEW','HISTORICAL_IDENTITY_REVIEW','OBSERVED_CALENDAR_REVIEW','CASH_DISTRIBUTION_ACCOUNTING_NOT_IMPLEMENTED','HISTORICAL_LIQUIDITY_AND_INTRADAY_SHORT_ELIGIBILITY_NOT_CERTIFIED'])
    atomic(folder/'assessment.json',assessment)
    return dict(symbol=symbol,intervals=outputs,assessment_sha256=sha(folder/'assessment.json'),source_objects_verified=counters['source_objects_verified'])


def publish(work,results,pins):
    work=Path(work);assessed=work/'stocks'
    if len(results)!=500 or len({r['symbol'] for r in results})!=500:raise ValueError('Need all 500 assessment results')
    if sum(r['source_objects_verified'] for r in results)!=24500:raise ValueError('Not all source objects assessed')
    for path,h in pins.items():
        if sha(path)!=h:raise ValueError('Pinned input/code changed during assessment: '+path)
    for r in results:
        folder=assessed/r['symbol'];assessment_path=folder/'assessment.json'
        if sha(assessment_path)!=r['assessment_sha256']:raise ValueError('Assessment checksum changed')
        assessment=json.loads(assessment_path.read_text())
        for filename,h in assessment['artifact_sha256'].items():
            if sha(folder/filename)!=h:raise ValueError('Assessment artifact checksum changed: '+r['symbol'])
    inventory={r['symbol']:r['assessment_sha256'] for r in sorted(results,key=lambda r:r['symbol'])}
    version=digest(dict(policy=pins[str(POLICY)],inputs=pins,stock_inventory=inventory))
    target=ROOT/'data/kite_datasets/versions'/version;target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():raise ValueError('Publication already exists; do not overwrite')
    target.mkdir()
    os.rename(assessed,target/'stocks')
    totals={}
    for interval in ['day','5minute']:
        summaries=[r['intervals'][interval] for r in results]
        totals[interval]=dict(source_rows=sum(x['source_rows'] for x in summaries),observed_rows=sum(x['observed_rows'] for x in summaries),
            usable_rows=sum(x['usable_rows'] for x in summaries),invalid_source_rows=sum(x['invalid_source_rows'] for x in summaries),
            identical_duplicates_removed=sum(x['identical_duplicates_removed'] for x in summaries),
            symbols_with_usable_data=sum(x['usable_rows']>0 for x in summaries),
            ordinary_symbols_with_usable_data=sum(x['usable_rows']>0 and x['research_role']!='REFERENCE_ONLY_NON_ORDINARY_SECURITY' for x in summaries),
            usable_sessions=sum(x['usable_sessions'] for x in summaries),windows=sum(x['windows'] for x in summaries),
            mixed_timeframe_blocked_sessions=sum(x['mixed_timeframe_blocked_sessions'] for x in summaries))
        profile=dict(schema='KITE_ANALYTICAL_DATASET_V1',dataset_id='KITE_'+interval.upper()+'_'+version,
            version=version,interval=interval,source_root=str(HOME),price_basis='KITE_PROVIDER_ADJUSTED_UNRECONCILED',
            execution_ready=False,strict_historical_certification=False,
            usable_definition='CONDITIONAL_SINGLE_TIMEFRAME_ANALYTICAL; see frozen policy and per-session flags',
            totals=totals[interval],symbols={s:dict(assessment='stocks/'+s+'/assessment.json',assessment_sha256=h,
                usable='stocks/'+s+'/'+interval+'_usable.csv.gz',observed='stocks/'+s+'/'+interval+'_observed.csv.gz',
                windows='stocks/'+s+'/'+interval+'_windows.json',sessions='stocks/'+s+'/'+interval+'_sessions.jsonl.gz') for s,h in inventory.items()})
        atomic(target/(interval+'_profile.json'),profile)
    manifest=dict(schema='KITE_QUALITY_PUBLICATION_V1',version=version,source_and_code_pins=pins,stock_inventory=inventory,
        stocks_assessed=500,source_requests_verified=24500,totals=totals,execution_ready=False,
        original_backtest_active_pointer_changed=False,policy=json.loads(POLICY.read_text()))
    atomic(target/'manifest.json',manifest)
    atomic(target/'READY.json',dict(version=version,manifest_sha256=sha(target/'manifest.json'),
        profiles={i:sha(target/(i+'_profile.json')) for i in ['day','5minute']}))
    atomic(ROOT/'data/kite_datasets/latest.json',dict(version=version,path=str(target.relative_to(ROOT)),
        ready_sha256=sha(target/'READY.json'),scope='ANALYTICAL_DATASETS_ONLY_NOT_BACKTEST_ENGINE_ACTIVATION'))
    return target,manifest


class AnalyticalDataset:
    """Verified reader for published analytical streams; not an execution adapter."""
    def __init__(self,version_root,interval):
        self.root=Path(version_root);ready=json.loads((self.root/'READY.json').read_text())
        if sha(self.root/'manifest.json')!=ready['manifest_sha256']:raise ValueError('Manifest checksum mismatch')
        if interval not in ['day','5minute']:raise ValueError('Unsupported timeframe')
        path=self.root/(interval+'_profile.json')
        if sha(path)!=ready['profiles'][interval]:raise ValueError('Profile checksum mismatch')
        self.profile=json.loads(path.read_text());self.interval=interval
        if self.profile['schema']!='KITE_ANALYTICAL_DATASET_V1' or self.profile['execution_ready'] is not False:
            raise ValueError('Wrong dataset contract')
    def assessment(self,symbol):
        entry=self.profile['symbols'][symbol];path=self.root/entry['assessment']
        if sha(path)!=entry['assessment_sha256']:raise ValueError('Stock assessment checksum mismatch')
        return json.loads(path.read_text())
    def rows(self,symbol,role='usable'):
        if role not in ['usable','observed']:raise ValueError('Unsupported stream role')
        assessment=self.assessment(symbol);entry=self.profile['symbols'][symbol];path=self.root/entry[role]
        if sha(path)!=assessment['artifact_sha256'][path.name]:raise ValueError('Candle artifact checksum mismatch')
        with gzip.open(path,'rt',newline='') as handle:
            for row in csv.DictReader(handle):yield row


def run_assessment(work,workers=6):
    work=Path(work).resolve();work.mkdir(parents=True,exist_ok=True)
    snapshot=work/'collection_snapshot.sqlite3'
    if not snapshot.exists():
        src=readonly(HOME/'collection.sqlite3');dst=sqlite3.connect(snapshot);src.backup(dst);dst.close();src.close()
    c=readonly(snapshot)
    states={r[0]:r[1] for r in c.execute('SELECT status,COUNT(*) FROM tasks GROUP BY status')};c.close()
    if states!={'COMPLETE':24500}:raise ValueError('Full collection snapshot required')
    plan=json.loads((HOME/'plan.json').read_text());actions=json.loads(ACTION_SOURCE.read_text())
    atomic(work/'plan.json',plan);atomic(work/'policy.json',json.loads(POLICY.read_text()))
    pins={str(p):sha(p) for p in [POLICY,ACTION_SOURCE,HOME/'plan.json',snapshot,Path(__file__)]}
    atomic(work/'input_pins.json',pins)
    results=[];errors=[]
    atomic(work/'progress.json',dict(status='ASSESSING',completed=0,total=500,workers=workers))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(assess_stock,(r['Symbol'],str(work),str(snapshot),actions.get(r['Symbol'],{}))):r['Symbol'] for r in plan['constituents']}
        for future in as_completed(futures):
            symbol=futures[future]
            try:results.append(future.result())
            except Exception as exc:errors.append(dict(symbol=symbol,error_type=type(exc).__name__,error=str(exc)))
            atomic(work/'progress.json',dict(status='ASSESSING',completed=len(results)+len(errors),successful=len(results),errors=errors,total=500,workers=workers,last_symbol=symbol))
            if (len(results)+len(errors))%25==0:print(json.dumps(dict(completed=len(results)+len(errors),successful=len(results),errors=len(errors))),flush=True)
    if errors:
        atomic(work/'errors.json',errors);raise ValueError('Assessment errors; no dataset publication')
    target,manifest=publish(work,results,pins)
    atomic(work/'publication.json',dict(path=str(target),version=manifest['version'],totals=manifest['totals']))
    atomic(work/'progress.json',dict(status='PUBLISHED',completed=500,total=500,workers=workers,version=manifest['version']))
    return target,manifest
