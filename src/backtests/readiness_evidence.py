"""Frozen-input evidence inventory; evidence presence is never completeness or admission.

This inventory groups existing collection exceptions and references for one parallel
stock audit. It does not infer holidays, repair prices, certify security continuity,
or interpret a missing corporate-action record as absence of an action.
"""
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sqlite3


def _encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()


def _digest(body):
    return hashlib.sha256(body).hexdigest()


def _load(path):
    return json.loads(Path(path).read_bytes())


def _key(case):
    return case['symbol'],case['session']


def _validate_partition(ledger,queue,scope):
    for field in ('all_cases','active_cases','explained_cases'):
        values=ledger[field]
        if len({_key(r) for r in values})!=len(values):raise ValueError('Duplicate '+field)
        for r in values:date.fromisoformat(r['session'])
    all_cases={_key(r):r for r in ledger['all_cases']}
    active={_key(r):r for r in ledger['active_cases']}
    explained={_key(r):r for r in ledger['explained_cases']}
    if active.keys() & explained.keys() or active.keys()|explained.keys()!=all_cases.keys():
        raise ValueError('Retained case ledger partition inconsistent')
    if any(all_cases[k]!=v for k,v in {**active,**explained}.items()):
        raise ValueError('Partition changes retained case contents')
    queued={_key(r):r for r in queue['gaps']}
    if len(queued)!=len(queue['gaps']) or queued!=active:
        raise ValueError('Active queue differs from retained ledger')
    for name,actual in [('active_reference_absences',len(active)),('explained_exchange_availability_cases',len(explained)),('total_working_reference_cases_retained',len(all_cases)),('active_symbols',len({k[0] for k in active}))]:
        if scope.get(name)!=actual:raise ValueError('Collection count differs: '+name)
    return all_cases,active,explained


def _symbols_in(value,symbols):
    """Exact identifier values/keys only; no company-name substring matching."""
    found=set()
    if isinstance(value,dict):
        for k,v in value.items():
            if k in symbols:found.add(k)
            found.update(_symbols_in(v,symbols))
    elif isinstance(value,list):
        for v in value:found.update(_symbols_in(v,symbols))
    elif isinstance(value,str):
        token=value[4:] if value.startswith('NSE:') else value
        if token in symbols:found.add(token)
    return found


def _native_hashes(value):
    """References explicitly presented as source hashes or native capture records."""
    found=set()
    if isinstance(value,dict):
        for key,v in value.items():
            if key in ('source_sha256','source_sha','old_source_sha256','native_sha256') and isinstance(v,str) and re.fullmatch('[a-f0-9]{64}',v):found.add(v)
            if key=='sha256' and {'url','bytes','status'}<=value.keys() and isinstance(v,str) and re.fullmatch('[a-f0-9]{64}',v):found.add(v)
            if key in ('evidence_hashes','evidence_sha256','source_hashes','source_sha256s','native_source_sha256') and isinstance(v,list):
                found.update(x for x in v if isinstance(x,str) and re.fullmatch('[a-f0-9]{64}',x))
            found.update(_native_hashes(v))
    elif isinstance(value,list):
        for v in value:found.update(_native_hashes(v))
    return found


def _has_action_context(path,value):
    if any(word in path.name.lower() for word in ('split','capital','action','event','dividend','bonus')):return True
    if isinstance(value,dict):
        if value.get('kind') in ('split','bonus','dividend','rights','demerger','merger'):return True
        return any(_has_action_context(Path(''),v) for v in value.values())
    if isinstance(value,list):return any(_has_action_context(Path(''),v) for v in value)
    return False


def _resolve_native_locations(root,hashes):
    """Locate already collected bytes without treating catalog absence as loss."""
    catalog={};database=root/'data/public_collection/market.sqlite3'
    if database.exists():
        c=sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)
        try:
            for sha in hashes:
                row=c.execute('SELECT path FROM sources WHERE sha=?',(sha,)).fetchone()
                if row:catalog[sha]=Path(row[0])
        finally:c.close()
    stores=sorted(set((root/'data').rglob('objects'))|set((root/'outputs').rglob('objects')))
    locations={};missing=[];failures=[]
    for sha in hashes:
        candidates=([catalog[sha]] if sha in catalog else [])+[store/sha[:2]/sha for store in stores]
        existing=[]
        for path in candidates:
            if path.is_file() and path not in existing:existing.append(path)
        matched=None
        for path in existing:
            body=path.read_bytes()
            if _digest(body)==sha:
                matched=str(path.resolve());break
            failures.append(dict(sha256=sha,path=str(path.resolve()),code='NATIVE_CONTENT_HASH_MISMATCH'))
        if matched:locations[sha]=matched
        else:missing.append(sha)
    return locations,missing,failures


def build_evidence_inventory(root,symbols,progress=None):
    """Return deterministic contexts and hashes for every ordinary stock requested.

    ``root`` is the project root, not the collection directory. ``symbols`` are
    current-constituent ticker strings, without ``NSE:``. Every retained case is
    accounted for; cases outside the requested universe cause rejection. Use the
    returned file list to freeze these exact bytes before workers start. Returned
    statuses remain REVIEW even where a partial event/identity sidecar exists.
    """
    root=Path(root).resolve();symbols=list(symbols)
    if not symbols or len(set(symbols))!=len(symbols) or any(not isinstance(s,str) or not s or s.startswith('NSE:') for s in symbols):raise ValueError('Invalid ordinary stock symbols')
    symbols=sorted(symbols);symbol_set=set(symbols)
    progress_path=root/'data/public_collection/collection_progress.json'
    progress=_load(progress_path) if progress is None else progress
    scope=progress['stock_history_working_scope']
    if scope.get('stock_start')!='2000-01-01':raise ValueError('Unsupported working stock start')
    queue_path=Path(scope['active_gap_worklist']);ledger_path=Path(scope['working_case_ledger'])
    if not queue_path.is_absolute():queue_path=root/queue_path
    if not ledger_path.is_absolute():ledger_path=root/ledger_path
    queue=_load(queue_path);ledger=_load(ledger_path)
    all_cases,active,explained=_validate_partition(ledger,queue,scope)
    if {k[0] for k in all_cases}-symbol_set:raise ValueError('Retained cases outside requested stock universe')
    files=[];seen_paths={};identity=defaultdict(list);actions=defaultdict(list)
    def add_file(path,kind,related=(),native_hashes=()):
        path=Path(path).resolve();body=path.read_bytes();name=str(path)
        if name in seen_paths:
            item=seen_paths[name];item['symbols']=sorted(set(item['symbols'])|set(related));return item
        item=dict(path=name,sha256=_digest(body),bytes=len(body),kind=kind,symbols=sorted(related),declared_native_source_sha256=sorted(native_hashes))
        files.append(item);seen_paths[name]=item;return item
    # If the caller supplied an in-memory revision, hash it separately. The disk
    # progress bytes are included only when they describe that same revision.
    if progress_path.exists() and _load(progress_path)==progress:add_file(progress_path,'collection_progress')
    add_file(queue_path,'active_case_queue',symbol_set);add_file(ledger_path,'retained_case_ledger',symbol_set)
    policy_path=scope.get('availability_policy')
    if policy_path:
        path=Path(policy_path);path=path if path.is_absolute() else root/path
        add_file(path,'availability_policy',symbol_set,_native_hashes(_load(path)))
    identity_dir=root/'data/public_collection/identity_evidence'
    for path in sorted(identity_dir.glob('*.json')):
        value=_load(path);related=_symbols_in(value,symbol_set)
        # File names are explicit supporting hints, not historical identity proof.
        for s in symbols:
            if re.search(r'(^|[_\-.])'+re.escape(s.lower())+r'([_\-.]|$)',path.name.lower()):related.add(s)
        item=add_file(path,'identity_sidecar',related,_native_hashes(value))
        for symbol in related:identity[symbol].append(item)
        if _has_action_context(path,value):
            for symbol in related:actions[symbol].append(item)
    # The independently collected Reliance registry remains partial and gated.
    processed=root/'data/processed'
    for symbol in symbols:
        folder=processed/symbol
        for filename in ('event_evidence_registry.json','nse_corporate_actions.csv','company_capital_changes.csv','major_reorganisations_and_rights.csv','bonus_history.csv','company_dividends_by_financial_year.csv'):
            path=folder/filename
            if path.exists():
                value=_load(path) if path.suffix=='.json' else None
                item=add_file(path,'corporate_action_evidence',[symbol],_native_hashes(value));actions[symbol].append(item)
    calendar_events={};calendar_conflicts=[];calendar_files=[]
    calendar_dir=root/'data/public_collection/calendar_evidence'
    for path in sorted(calendar_dir.glob('nse_cm_*.json')):
        value=_load(path)
        if value.get('year',0)<2000:continue
        if value.get('exchange')!='NSE' or value.get('segment')!='CM':raise ValueError('Calendar identity differs')
        item=add_file(path,'calendar_registry',symbol_set,_native_hashes(value));calendar_files.append(item)
        for event in value.get('events',[]):
            day=event['date'];date.fromisoformat(day)
            if day<'2000-01-01':continue
            if event.get('status') not in ('CLOSED','SPECIAL_OPEN'):raise ValueError('Unrecognised calendar event')
            record=dict(status=event['status'],source_references=event.get('source_references',[]),registry_sha256=item['sha256'])
            if day in calendar_events and calendar_events[day]['status']!=record['status']:
                calendar_conflicts.append(dict(session=day,first=calendar_events[day],second=record))
            else:calendar_events[day]=record
    unresolved=sorted({r['date'] for r in scope.get('active_calendar_questions',[])})
    for day in unresolved:date.fromisoformat(day)
    by_active=defaultdict(list);by_explained=defaultdict(list)
    for r in active.values():by_active[r['symbol']].append(r)
    for r in explained.values():by_explained[r['symbol']].append(r)
    native_hashes=sorted({h for f in files for h in f['declared_native_source_sha256']})
    native_locations,native_missing,native_hash_failures=_resolve_native_locations(root,native_hashes)
    calendar_evidence_hash=_digest(_encoded(dict(events=calendar_events,files=[f['sha256'] for f in calendar_files],unresolved=unresolved,conflicts=calendar_conflicts)))
    contexts={}
    common=['Current constituent universe; historical membership and survivorship not certified.','Calendar annual notices and collected amendments are not an exhaustive expected-session calendar.','Evidence presence does not certify full dated identity or corporate-action coverage.','No price repairs, cross-exchange splices, execution admission or unknown-as-PASS.']
    for symbol in symbols:
        af=sorted(by_active[symbol],key=lambda r:r['session']);ef=sorted(by_explained[symbol],key=lambda r:r['session']);ids=identity[symbol];acts=actions[symbol]
        related=sorted({f['sha256'] for f in ids+acts+calendar_files})
        contexts[symbol]=dict(symbol=symbol,stock_start='2000-01-01',active_cases=af,explained_cases=ef,active_gap_dates=[r['session'] for r in af],explained_gap_dates=[r['session'] for r in ef],active_case_count=len(af),explained_case_count=len(ef),identity_status='REVIEW',corporate_actions_status='REVIEW',calendar_status='REVIEW',identity_evidence_files=[f['path'] for f in ids],action_evidence_files=[f['path'] for f in acts],evidence_hashes=related,native_evidence_hashes=sorted({h for f in ids+acts+calendar_files for h in f['declared_native_source_sha256']}),native_evidence_missing_sha256=sorted(set(native_missing)&{h for f in ids+acts+calendar_files for h in f['declared_native_source_sha256']}),unresolved_calendar_dates=unresolved,calendar_evidence_hash=calendar_evidence_hash,identity_completeness_certified=False,corporate_action_completeness_certified=False,adjustment_basis='exchange_reported_unadjusted; action accounting not admitted',limitations=common,backtesting_admitted=False)
    shared=dict(stock_start='2000-01-01',stock_count=len(symbols),retained_working_cases=len(all_cases),active_cases=len(active),explained_cases=len(explained),active_stocks=len({k[0] for k in active}),archived_pre2000_cases=scope.get('archived_pre2000_reference_absences'),archived_pre2000_cases_resolved=False,unresolved_calendar_dates=unresolved,calendar_evidence_hash=calendar_evidence_hash,calendar_events=calendar_events,calendar_conflicts=calendar_conflicts,calendar_registry_count=len(calendar_files),calendar_event_count=len(calendar_events),calendar_coverage_certified=False,historical_membership_certified=False,identity_full_history_passes=0,corporate_action_full_history_passes=0,progress_revision_sha256=_digest(_encoded(progress)),native_source_sha256=native_hashes,native_source_locations=native_locations,native_source_missing_sha256=native_missing,native_source_hash_failures=native_hash_failures,backtesting_admitted=False)
    result=dict(schema='universe-readiness-evidence-inventory-v1',shared=shared,contexts=contexts,files=sorted(files,key=lambda r:r['path']))
    result['inventory_id']=_digest(_encoded(result));return result
