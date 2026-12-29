"""Immutable incremental refresh publication; original research snapshots unchanged."""
from pathlib import Path
from collections import defaultdict,Counter
from bisect import bisect_left
from decimal import Decimal
import gzip,hashlib,json,sqlite3
from .exploratory_data import POLICY as BASE_POLICY, TRUSTS, event_plan, valid_native

def encoded(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(v):return hashlib.sha256(encoded(v)).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def immutable(p,v,compressed=False):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);b=gzip.compress(encoded(v),mtime=0) if compressed else encoded(v)
 if p.exists():
  if p.read_bytes()!=b:raise ValueError('Immutable publication collision')
 else:p.write_bytes(b)
def load(p):return json.loads(gzip.decompress(Path(p).read_bytes())) if str(p).endswith('.gz') else json.loads(Path(p).read_text())

def build_refreshed_rows(symbol, records, events=(), canonical=(), metadata=None, *, through, extra_barriers=()):
    POLICY = {**BASE_POLICY, "end": through}
    """Pure adapter used by both the SQL entry point and known-answer tests.

    records are (session, source_sha256, native_payload) tuples.
    """
    grouped = defaultdict(list)
    for day, sha, payload in records:
        if POLICY['start'] <= day <= POLICY['end']:
            grouped[day].append((sha, payload))
    dates = sorted(grouped)
    base = {'symbol': symbol, 'policy': POLICY, 'status': 'RESEARCH', 'source_rows': len(dates),
            'source_versions': sum(map(len, grouped.values())), 'episodes': [], 'barriers': [],
            'flags': ['CURRENT_CONSTITUENT_SURVIVORSHIP_BIAS', 'CORPORATE_ACTION_COMPLETENESS_REVIEW',
                      'IDENTITY_CONTINUITY_REVIEW', 'HISTORICAL_PUBLICATION_REVIEW',
                      'OBSERVED_CLOCK_NOT_COMPLETE_EXCHANGE_CALENDAR', 'CASH_DIVIDENDS_EXCLUDED'],
            'source_start': dates[0] if dates else None, 'source_end': dates[-1] if dates else None,
            'blank_isin_rows': 0, 'retained_rows': 0, 'excluded_rows': 0,
            'short_episode_rows': 0, 'invalid_or_conflicting_rows': 0}
    if symbol in TRUSTS or metadata and metadata.get('series') == 'RR':
        return {**base, 'status': 'UNSUPPORTED_ASSET_SCOPE', 'excluded_rows': len(dates),
                'flags': base['flags'] + ['RR_TRUST_UNITS_OUTSIDE_ORDINARY_EQUITY_BASELINE']}
    if not dates:
        return {**base, 'status': 'NO_DATA'}
    actions, barriers = event_plan(symbol, events, canonical)
    barriers.extend(extra_barriers)
    action_map = defaultdict(list)
    boundaries = defaultdict(list)
    for item in barriers:
        i = bisect_left(dates, item['session'])
        if 0 < i < len(dates):
            boundaries[dates[i]].append(item)
            base['barriers'].append({**item, 'effective_observed_session': dates[i]})
    for action in actions:
        i = bisect_left(dates, action['source_ex_date'])
        if i < len(dates) and action['source_ex_date'] >= dates[0]:
            action_map[dates[i]].append({**action, 'effective_on': dates[i]})
    if any(action_map.values()):
        base['flags'].append('DECLARED_INTEGER_UNIT_ACTION_EXDATE_TIMING_ASSUMPTION')
    chunks = []
    chunk = []
    for day in dates:
        if day in boundaries and chunk:
            chunks.append(chunk)
            chunk = []
        versions = sorted(grouped[day], key=lambda x: x[0])
        identities = {tuple(str(p.get(k)) for k in ('open', 'high', 'low', 'close', 'volume')) for _, p in versions}
        sha, payload = versions[0]
        if len(identities) != 1 or not all(valid_native(p) for _, p in versions):
            if chunk:
                chunks.append(chunk)
                chunk = []
            base['invalid_or_conflicting_rows'] += 1
            base['barriers'].append({'session': day, 'reason': 'INVALID_OR_CONFLICTING_NATIVE_BAR'})
            continue
        if not payload.get('raw_isin'):
            base['blank_isin_rows'] += 1
        chunk.append({'session': day, 'source_sha256': sha,
                      'native_values': {k: str(payload[k]) for k in ('open', 'high', 'low', 'close', 'volume')}})
    if chunk:
        chunks.append(chunk)
    for chunk in chunks:
        if len(chunk) < POLICY['minimum_observations']:
            base['short_episode_rows'] += len(chunk)
            continue
        window = [chunk[0]['session'], chunk[-1]['session']]
        # An action on the first observation changes no carried position and
        # is irrelevant to the reset forward-unit basis.
        episode_actions = [a for day in sorted(action_map) if window[0] < day <= window[1] for a in action_map[day]]
        low_variants = {'NATIVE': {}}
        if symbol == 'RELIANCE' and window[0] <= '2017-07-10' <= window[1]:
            low_variants['ALTERNATE_LOW'] = {'2017-07-10': '1489.10'}
        base['episodes'].append({'episode_id': f'{symbol}_{window[0].replace("-", "")}_{window[1].replace("-", "")}',
                                 'window': window, 'rows': chunk, 'events': episode_actions,
                                 'low_variants': low_variants})
        base['retained_rows'] += len(chunk)
    base['excluded_rows'] = base['source_rows'] - base['retained_rows']
    base['status'] = 'RESEARCH' if base['episodes'] else 'INSUFFICIENT_VALID_EPISODE'
    if base['blank_isin_rows']:
        base['flags'].append('BLANK_NATIVE_ISIN_RETAINED')
    base['barrier_counts'] = dict(Counter(x['reason'] for x in base['barriers']))
    base['episode_resets'] = max(0, len(base['episodes']) - 1)
    base['strict_execution_admitted'] = False
    return base


def _receipt_ok(receipts, component):
 matches=[r for r in receipts if r.get('component','').lower() in component]
 return bool(matches) and all(str(r.get('status','')).upper() in ('SUCCESS','COMPLETE','OK','CACHED','FETCHED') for r in matches)

def _normal_payload(row):
 p=dict(row.get('raw_payload') or row.get('native_values') or row.get('payload') or {})
 if 'native_values' in row:p.update(row['native_values'])
 p.setdefault('price_basis','exchange_reported_unadjusted');p.setdefault('trading_series','EQ')
 for k in ('open','high','low','close','volume'):
  if k in p:
   try:p[k]=format(Decimal(str(p[k])).normalize(),'f')
   except Exception:pass
 return p

def publish_refresh(root,base_profile_path,bundle,output_root=None):
 root=Path(root).resolve();base_path=Path(base_profile_path);base_path=base_path if base_path.is_absolute() else root/base_path
 base=load(base_path)
 if bundle.get('schema')!='BACKTEST_REFRESH_BUNDLE_V1':raise ValueError('Refresh bundle schema required')
 through=bundle['requested_through'];__import__('datetime').date.fromisoformat(through)
 if through<'2000-01-01' or through<base['observed_end']:raise ValueError('Invalid or backwards refresh date')
 outroot=Path(output_root or root/'data/backtest-refresh/snapshots').resolve()
 if not outroot.is_relative_to(root):raise ValueError('Publication must remain inside project')
 identity=digest(dict(parent=sha(base_path),bundle=bundle,policy='REFRESH_PUBLICATION_V1'));out=outroot/identity
 existing=out/'profile.json'
 if existing.exists():
  profile=load(existing)
  for relative,h in profile.get('publication_pins',{}).items():
   if sha(root/relative)!=h:raise ValueError('Published dependency changed')
  for item in profile['symbols'].values():
   if sha(root/item['path'])!=item['sha256']:raise ValueError('Published packet changed')
  return dict(profile_path=str(existing.relative_to(root)),profile=profile,dataset_id=profile['dataset_id'],summary=profile['refresh_summary'],cached=True)
 receipts=bundle.get('receipts',[]);newrows=bundle.get('stock_rows',[]);newactions=bundle.get('actions',[])
 for a in newactions:
  if a.get('symbol') not in base['symbols'] or not '2000-01-01'<=a.get('ex_date','')<=through:raise ValueError('Refresh action outside identity/date scope')
 for b in bundle.get('benchmark_rows',[]):
  v=Decimal(str(b['close']))
  if not v.is_finite() or v<=0 or not '2000-01-01'<=b['session']<=through:raise ValueError('Invalid benchmark refresh row')
 for row in newrows:
  if row.get('symbol') not in base['symbols'] or not '2000-01-01'<=row['session']<=through:raise ValueError('Refresh stock identity/date outside scope')
  h=row.get('source_sha256','')
  if len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('Refresh row missing source hash')
 previous_rows=load(root/base['incremental_rows_path']) if base.get('incremental_rows_path') else []
 # Normalize numerical source formatting before duplicate/conflict comparison.
 versions={}
 for row in previous_rows+newrows:
  p=_normal_payload(row);canonical=dict(symbol=row['symbol'],session=row['session'],source_sha256=row['source_sha256'],raw_payload=p)
  versions[digest(canonical)]=canonical
 cumulative=sorted(versions.values(),key=lambda r:(r['symbol'],r['session'],r['source_sha256'],digest(r)))
 previous_barriers=load(root/base['incremental_barriers_path']) if base.get('incremental_barriers_path') else {}
 all_barriers=dict(previous_barriers)
 previous_actions=load(root/base['incremental_actions_path']) if base.get('incremental_actions_path') else []
 actions={digest(a):a for a in previous_actions+newactions};cumulative_actions=list(sorted(actions.values(),key=digest))
 by_symbol=defaultdict(list)
 for r in cumulative:by_symbol[r['symbol']].append(r)
 changed={r['symbol'] for r in newrows}|{a['symbol'] for a in newactions if a.get('symbol') in base['symbols']}
 metadata_path=root/'outputs/universe-readiness-20261215/snapshot/stocks.json';metadata={r['metadata']['symbol']:r['metadata'] for r in load(metadata_path)} if metadata_path.exists() else {}
 original_actions_path=root/'outputs/bulk-evidence-20261215/actions/per_stock_v3.json';original_actions=load(original_actions_path) if original_actions_path.exists() else {}
 canonical_path=root/'outputs/priority-window-qualification-20261221/events/canonical_unit_events.json';canonical=load(canonical_path)['events'] if canonical_path.exists() else []
 database=root/'outputs/universe-readiness-20261215/snapshot/market.sqlite3';connection=sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True) if database.exists() else None
 profile={k:v for k,v in base.items() if k not in ('symbols','refresh_summary')};entries={};added=duplicates=conflicts=0;action_ok=_receipt_ok(receipts,{'actions','corporate_actions'})
 try:
  for symbol,entry in sorted(base['symbols'].items()):
   entry=dict(entry);packet=load(root/entry['path']);old_end=entry.get('source_end') or packet.get('source_end');fresh_rows=[r for r in newrows if r['symbol']==symbol]
   if symbol in changed:
    if connection:
     records=[(d,h,json.loads(p)) for d,h,p in connection.execute('SELECT session,sha,payload FROM observations WHERE series_id=? AND session>=? ORDER BY session,sha',('NSE:'+symbol,'2000-01-01'))]
    else:
     # Test/custom dataset fallback preserves all published valid rows; production
     # uses frozen native SQL so quarantined and short historical ranges survive.
     records=[(r['session'],r['source_sha256'],dict(r['native_values'],price_basis='exchange_reported_unadjusted')) for ep in packet['episodes'] for r in ep['rows']]
    olddates={d for d,_,_ in records};oldvalues=defaultdict(set)
    for d,_,p in records:oldvalues[d].add(tuple(_normal_payload(dict(raw_payload=p)).get(k) for k in ('open','high','low','close','volume')))
    for row in by_symbol[symbol]:
     p=row['raw_payload'];values=tuple(p.get(k) for k in ('open','high','low','close','volume'))
     if values in oldvalues[row['session']]:duplicates+=1;continue
     if oldvalues[row['session']]:conflicts+=1
     else:added+=1
     records.append((row['session'],row['source_sha256'],p));oldvalues[row['session']].add(values)
    records=[(d,h,_normal_payload(dict(raw_payload=p))) for d,h,p in records]
    events=list(original_actions.get(symbol,{}).get('events',[]))+[a for a in cumulative_actions if a.get('symbol')==symbol]
    events=list({digest(a):a for a in events}.values());barriers=list(previous_barriers.get(symbol,[]))
    after=[r['session'] for r in fresh_rows if old_end and r['session']>old_end]
    if after and not action_ok:barriers.append(dict(session=min(after),reason='UNKNOWN_ACTION_COVERAGE',event_ids=[]))
    all_barriers[symbol]=list({digest(b):b for b in barriers}.values())
    packet=build_refreshed_rows(symbol,records,events,[e for e in canonical if e['symbol']==symbol],metadata.get(symbol),through=through,extra_barriers=barriers)
    if barriers:packet['flags'].append('REFRESH_ACTION_COVERAGE_UNAVAILABLE_NEW_SEGMENT')
    path=out/'packets'/f'{symbol}.json.gz';immutable(path,packet,True);entry.update(path=str(path.relative_to(root)),sha256=sha(path),source_start=packet['source_start'],source_end=packet['source_end'],source_rows=packet['source_rows'],retained_rows=packet['retained_rows'],status=packet['status'],flags=packet['flags'])
   latest_usable=max((ep['window'][-1] for ep in packet.get('episodes',[])),default=None)
   entry['source_usable_end']=latest_usable
   entry['freshness']=dict(requested_through=through,latest_observed=entry.get('source_end'),latest_usable=latest_usable,state='OBSERVED_THROUGH_REQUEST' if entry.get('source_end')==through else 'LATEST_AVAILABLE_BEFORE_REQUEST',new_source_rows=len(fresh_rows),corporate_actions='OBSERVED_NOT_COMPLETE' if action_ok else 'UNAVAILABLE_OR_INCOMPLETE',failures=[r for r in receipts if str(r.get('status','')).upper() not in ('SUCCESS','COMPLETE','OK','CACHED','FETCHED') and (not r.get('symbol') or r.get('symbol')==symbol)])
   entries[symbol]=entry
 finally:
  if connection:connection.close()
 immutable(out/'incremental_barriers.json',all_barriers);immutable(out/'incremental_rows.json.gz',cumulative,True);immutable(out/'incremental_actions.json',cumulative_actions);immutable(out/'refresh_bundle.json',bundle)
 # Preserve all benchmark source variants; conflicted days and their following
 # 199 observed dates are UNKNOWN rather than silently shortening SMA history.
 prior_bench_path=root/base.get('benchmark_profile','config/research/benchmark_nifty50_v1.json');bp=load(prior_bench_path);candidate=load(root/bp['candidate_path']);prior_versions=load(root/base['benchmark_versions_path']) if base.get('benchmark_versions_path') else candidate['rows'];allbench={digest(r):r for r in prior_versions+bundle.get('benchmark_rows',[])};grouped=defaultdict(list)
 for r in allbench.values():
  if r['session']<=through:grouped[r['session']].append(r)
 valid=[];conflict_days=[];blocked=set();days=sorted(grouped)
 for i,day in enumerate(days):
  rows=grouped[day];values={Decimal(str(r['close'])) for r in rows}
  if len(values)>1 or any(r.get('all_version_closes_agree') is False for r in rows):conflict_days.append(day);blocked.update(days[i:i+200]);continue
  refs=[]
  for r in rows:
   for ref in r.get('source_refs',[]):
    if ref not in refs:refs.append(ref)
  valid.append(dict(session=day,close=format(next(iter(values)),'f'),source_refs=refs,all_version_closes_agree=True,version_count=len(rows)))
 immutable(out/'benchmark_versions.json',list(allbench.values()));candidate_new=dict(schema='SOURCE_BOUND_NIFTY50_CLOSE_CANDIDATES_V1',rows=valid,summary=dict(conflict_dates=conflict_days,blocked_regime_dates=sorted(blocked)))
 immutable(out/'benchmark_candidates.json',candidate_new);bp.update(candidate_path=str((out/'benchmark_candidates.json').relative_to(root)),candidate_sha256=sha(out/'benchmark_candidates.json'),distinct_dates=len(valid),observed_from=valid[0]['session'] if valid else None,observed_to=valid[-1]['session'] if valid else None,close_conflicts=len(conflict_days),blocked_regime_dates=sorted(blocked),conflict_dates=conflict_days,historical_publication_certified=False);immutable(out/'benchmark_profile.json',bp)
 prior_row_ids={digest(dict(symbol=r['symbol'],session=r['session'],source_sha256=r['source_sha256'],raw_payload=_normal_payload(r))) for r in previous_rows}
 new_version_count=sum(k not in prior_row_ids for k in versions)
 prior_benchmark_ids={digest(r) for r in prior_versions}
 benchmark_added=sum(k not in prior_benchmark_ids for k in allbench)
 action_added=sum(digest(a) not in {digest(x) for x in previous_actions} for a in newactions)
 summary=dict(has_changes=bool(new_version_count or benchmark_added or action_added),changed_symbols=sorted(changed),added_rows=new_version_count,benchmark_added_versions=benchmark_added,added_action_versions=action_added,symbols=len(entries),rebuilt_symbols=len(changed),new_unique_price_versions=added,duplicate_price_versions=duplicates,conflicting_price_versions=conflicts,requested_through=through,benchmark_observed_through=bp['observed_to'],benchmark_conflict_dates=conflict_days,receipt_failures=sum(str(r.get('status','')).upper() not in ('SUCCESS','COMPLETE','OK','CACHED','FETCHED') for r in receipts))
 ends=[e.get('source_end') for e in entries.values() if e.get('source_end')];starts=[e.get('source_start') for e in entries.values() if e.get('source_start')]
 profile.update(dataset_id='NSE_REFRESH_'+identity,name='Incremental NSE available-data refresh',parent_profile=str(base_path.relative_to(root)),parent_version=sha(base_path),requested_through=through,observed_start=min(starts) if starts else base['observed_start'],observed_end=max(ends) if ends else base['observed_end'],symbols=entries,incremental_barriers_path=str((out/'incremental_barriers.json').relative_to(root)),incremental_rows_path=str((out/'incremental_rows.json.gz').relative_to(root)),incremental_actions_path=str((out/'incremental_actions.json').relative_to(root)),benchmark_profile=str((out/'benchmark_profile.json').relative_to(root)),benchmark_versions_path=str((out/'benchmark_versions.json').relative_to(root)),refresh_bundle_path=str((out/'refresh_bundle.json').relative_to(root)),refresh_summary=summary)
 profile['publication_pins']={str(f.relative_to(root)):sha(f) for f in out.rglob('*') if f.is_file()}
 immutable(existing,profile)
 return dict(profile_path=str(existing.relative_to(root)),profile=profile,dataset_id=profile['dataset_id'],summary=summary,cached=False)
