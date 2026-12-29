"""Freeze and combine universe-level evidence overlays in bounded parallel workers."""
import json,sys,csv,sqlite3,multiprocessing,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.readiness_runner import file_hash,copy_verified
from backtests.bulk_evidence import combine_stock_evidence,evidence_dependency_key
B=ROOT/'outputs/bulk-evidence-20261215';BASE=ROOT/'outputs/universe-readiness-20261215';C=B/'coordinator_v2';load=lambda p:json.loads(p.read_text())


def job(args):
 symbol,baseline,identity,calendar,actions,stock,db,code_hash=args
 baseline=dict(baseline);baseline['frozen_observation_manifest_sha256']=stock['observation_manifest_sha256']
 identity=dict(identity);identity['normalized_segments']=[{**s,'native_label_verified':s['native_label_state']=='PASS'} for s in identity['segments']]
 calendar=dict(calendar);calendar['excluded_observed_dates']=calendar['calendar_conflict_dates'];calendar['barrier_dates']=sorted(set(calendar['barrier_dates'])|set(calendar['missing_reference_dates']))
 actions=dict(actions);actions['unit_event_dates']=actions['unit_change_event_dates']
 key=evidence_dependency_key(baseline,identity,calendar,actions,code_hash);cache=ROOT/'data/bulk_evidence_cache'/(key+'.json')
 if cache.exists():
  saved=load(cache)
  if saved['dependency_key']!=key or saved['result_hash']!=digest(encoded(saved['result'])):raise ValueError('Changed bulk evidence cache')
  return dict(symbol=symbol,dependency_key=key,cache_hit=True,result=saved['result'])
 c=sqlite3.connect(Path(db).as_uri()+'?mode=ro&immutable=1',uri=True)
 try:dates=[d for d, in c.execute('select distinct session from observations where series_id=? and session>=? order by session',('NSE:'+symbol,'2000-01-01'))]
 finally:c.close()
 result=combine_stock_evidence(symbol,baseline,identity,calendar,actions,dates)
 changes=[]
 for old,new in zip(identity['segments'],identity['segments'][1:]):
  if old['raw_isin'] and new['raw_isin'] and old['raw_isin']!=new['raw_isin']:
   candidates=[d for d in actions['unit_event_dates'] if old['observed_to']<d<=new['observed_from']]
   changes.append(dict(previous_native_date=old['observed_to'],new_native_date=new['observed_from'],old_isin=old['raw_isin'],new_isin=new['raw_isin'],unit_event_candidate_dates=candidates,reconciliation_state='CANDIDATE_EVENTS_NEED_TERMS_RECONCILIATION' if candidates else 'NO_KNOWN_UNIT_EVENT_IN_NATIVE_BOUNDARY_GAP'))
 result.update(isin_change_reconciliation=changes,latest_native_matches_member=identity['last_native_isin_matches_current_member'],valid_native_label_rows=identity['valid_native_label_observations'],blank_native_isin_rows=identity['missing_isin_observations'],reference_coverage_state='PASS' if not calendar['missing_reference_dates'] and not calendar['calendar_conflict_dates'] else 'REVIEW',known_event_variants=actions['event_count'],same_date_variant_groups=actions.get('multiple_variant_groups'),same_date_variant_records=actions.get('multiple_variant_records'),unknown_event_subject_dates=actions['unknown_subject_event_dates'])
 saved=dict(dependency_key=key,result_hash=digest(encoded(result)),result=result);immutable_write(cache,encoded(saved));return dict(symbol=symbol,dependency_key=key,cache_hit=False,result=result)


def main():
 replay='--replay' in sys.argv
 manifest=load(BASE/'snapshot/manifest.json');db=manifest['database_path']
 if file_hash(db)!=manifest['database_sha256']:raise ValueError('Base frozen prices changed')
 paths=dict(identity=B/'identity/per_stock.json',calendar=B/'calendar/per_stock.json',actions=B/'actions/per_stock_v3.json')
 roles={}
 for role,p in paths.items():
  body=p.read_bytes();roles[role]=json.loads(body);immutable_write(C/'inputs'/role/p.name,body)
  for name in ['summary.json','validation.json']:
   immutable_write(C/'inputs'/role/name,(B/role/((name[:-5]+'_v3.json') if role=='actions' else name)).read_bytes())
 stocks=load(BASE/'snapshot/stocks.json');symbols={s['symbol'] for s in stocks}
 baseline={r['symbol']:r['result'] for r in load(BASE/'audit/results.json')}
 if any(set(role)!=symbols for role in roles.values()) or set(baseline)!=symbols:raise ValueError('500-stock evidence keysets differ')
 native=load(B/'coordinator/native_proof.json');immutable_write(C/'native_proof.json',encoded(native));extra=[]
 for s in load(B/'actions/summary_v3.json')['sources']:
  if 'capture' not in s:continue
  cap=s['capture'];assert cap['status']==200;p=Path(s.get('native_path') or s['path']);target=C/'native'/cap['sha256'][:2]/cap['sha256']
  if digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))!=cap['capture_id']:raise ValueError('Action capture metadata changed')
  copy_verified(p,target,cap['sha256'],cap['bytes']);extra.append(dict(capture=cap,frozen_path=str(target)))
 for sha,r in native['sources'].items():
  if file_hash(r['frozen_path'])!=sha:raise ValueError('Supplemental frozen source changed')
 immutable_write(C/'action_native_sources.json',encoded(extra))
 # Pin independent index-source bytes that anchor reference dates.
 cal=load(B/'calendar/summary.json');reference=(B/'calendar/reference_calendar.json').read_bytes();immutable_write(B/'coordinator/inputs/calendar/reference_calendar.json',reference)
 index_proof=load(B/'calendar/index_native_source_proof.json')
 for sha,record in index_proof.items():
  path=B/'calendar/native_index_sources'/sha[:2]/sha
  if file_hash(path)!=sha:raise ValueError('Index native source changed')
 immutable_write(B/'coordinator/inputs/calendar/index_native_source_proof.json',encoded(index_proof))
 code_files=[ROOT/'src/backtests'/name for name in ['bulk_evidence.py','bulk_identity_evidence.py','bulk_calendar_evidence.py','bulk_action_evidence.py','data_store.py','readiness_runner.py']]+[Path(__file__)]
 for p in code_files:immutable_write(C/'code'/p.relative_to(ROOT),p.read_bytes())
 code_hash=digest(encoded({str(p.relative_to(ROOT)):file_hash(p) for p in code_files}))
 frozen=dict(schema='bulk-evidence-overlay-manifest-v1',base_snapshot_id=manifest['snapshot_id'],base_database_sha256=manifest['database_sha256'],baseline_result_sha256=file_hash(BASE/'audit/results.json'),per_stock_input_hashes={k:file_hash(v) for k,v in paths.items()},index_native_proof_sha256=digest(encoded(index_proof)),shared_reference_calendar_sha256=digest(reference),native_evidence_proof_sha256=file_hash(C/'native_proof.json'),action_native_manifest_sha256=file_hash(C/'action_native_sources.json'),code_hash=code_hash,stock_count=500,backtesting_admitted=False)
 frozen['overlay_id']=digest(encoded(frozen));immutable_write(C/'manifest.json',encoded(frozen))
 jobs=[]
 action_coverage=digest(encoded(load(B/'actions/summary_v3.json')['response_summaries']))
 for s in stocks:
  identity=roles['identity'][s['symbol']];calendar={**roles['calendar'][s['symbol']],'shared_reference_hash':digest(reference)};actions={**roles['actions'][s['symbol']],'bulk_response_coverage_hash':action_coverage};jobs.append((s['symbol'],baseline[s['symbol']],identity,calendar,actions,s,db,code_hash))
 started=time.monotonic();results=[]
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
  for f in as_completed([pool.submit(job,args) for args in jobs]):
   results.append(f.result())
   if len(results)%100==0:print(json.dumps(dict(completed=len(results),total=500)),flush=True)
 results.sort(key=lambda x:x['symbol']);out=B/('cached_replay_v2' if replay else 'combined_v2');immutable_write(out/'results.json',encoded(results))
 rs=[x['result'] for x in results];changes=[dict(symbol=r['symbol'],**c) for r in rs for c in r['isin_change_reconciliation']]
 summary=dict(schema='parallel-bulk-evidence-summary-v1',overlay_id=frozen['overlay_id'],stocks=500,workers=4,elapsed_seconds=round(time.monotonic()-started,3),cache_hits=sum(x['cache_hit'] for x in results),qualified_native_labelled_observations=sum(r['native_labelled_observations'] for r in rs),qualified_native_labelled_windows=sum(len(r['native_labelled_windows']) for r in rs),stocks_with_native_labelled_windows=sum(bool(r['native_labelled_windows']) for r in rs),latest_native_matches_member=sum(r['latest_native_matches_member'] for r in rs),reference_coverage_pass_stocks=sum(r['reference_coverage_state']=='PASS' for r in rs),known_event_variants=sum(r['known_event_variants'] for r in rs),known_unit_event_dates=sum(len(r['known_unit_event_dates']) for r in rs),isin_changes=len(changes),isin_changes_with_candidate_unit_events=sum(bool(c['unit_event_candidate_dates']) for c in changes),isin_changes_without_candidate_unit_events=sum(not c['unit_event_candidate_dates'] for c in changes),stocks_with_unit_reconciliation_exceptions=len({c['symbol'] for c in changes if not c['unit_event_candidate_dates']}),verified_study_windows=0,backtesting_admitted=False,original_price_snapshot_mutated=False)
 immutable_write(out/'summary.json',encoded(summary));immutable_write(out/'isin_change_reconciliation.json',encoded(changes))
 from io import StringIO
 f=StringIO();fields=['symbol','state','valid_native_label_rows','blank_native_isin_rows','latest_native_matches_member','reference_coverage_state','missing_reference_dates','known_event_variants','unit_event_dates','labelled_windows','longest_labelled_observations','longest_labelled_from','longest_labelled_to','verified_study_windows'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for r in rs:
  longest=max(r['native_labelled_windows'],key=lambda x:x['observations'],default={});w.writerow(dict(symbol=r['symbol'],state=r['state'],valid_native_label_rows=r['valid_native_label_rows'],blank_native_isin_rows=r['blank_native_isin_rows'],latest_native_matches_member=r['latest_native_matches_member'],reference_coverage_state=r['reference_coverage_state'],missing_reference_dates=len(r['missing_reference_dates']),known_event_variants=r['known_event_variants'],unit_event_dates=len(r['known_unit_event_dates']),labelled_windows=len(r['native_labelled_windows']),longest_labelled_observations=longest.get('observations',0),longest_labelled_from=longest.get('observed_from'),longest_labelled_to=longest.get('observed_to'),verified_study_windows=0))
 immutable_write(out/'stocks.csv',f.getvalue().encode());print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
