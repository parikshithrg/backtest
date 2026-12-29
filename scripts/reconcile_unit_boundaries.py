"""Freeze and consolidate all99 unit/ISIN boundary evidence in parallel."""
import json,sys,csv,multiprocessing,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.readiness_runner import file_hash,copy_verified
from backtests.unit_boundary_reconciliation import boundary_id,resolve_boundary,resolution_key
PACKET=ROOT/'outputs/unit-boundaries-20261215';OUT=ROOT/'outputs/unit-boundaries-20261216';BULK=ROOT/'outputs/bulk-evidence-20261215';BASE=ROOT/'outputs/universe-readiness-20261215';load=lambda p:json.loads(p.read_text())


def work(args):
 case,direct,alias,source,code_hash=args;key=resolution_key(case,direct,alias,source,code_hash);p=ROOT/'data/unit_boundary_cache'/(key+'.json')
 if p.exists():
  saved=load(p)
  if saved['dependency_key']!=key or saved['result_hash']!=digest(encoded(saved['result'])):raise ValueError('Changed boundary cache')
  return dict(case_id=boundary_id(case),dependency_key=key,cache_hit=True,result=saved['result'])
 result=resolve_boundary(case,direct,alias,source);immutable_write(p,encoded(dict(dependency_key=key,result_hash=digest(encoded(result)),result=result)));return dict(case_id=boundary_id(case),dependency_key=key,cache_hit=False,result=result)


def main():
 replay='--replay' in sys.argv;queue=BULK/'next_repair_queue.json';cases=load(queue)['unit_boundaries_without_candidate_event'];keys={boundary_id(c) for c in cases}
 paths=dict(direct=PACKET/'direct/per_case_v2.json',alias=PACKET/'alias/per_case.json',source_review=PACKET/'source_review/per_case.json');roles={k:load(p) for k,p in paths.items()}
 if len(cases)!=99 or len(keys)!=99 or any(set(r)!=keys for r in roles.values()):raise ValueError('Boundary case inventory changed')
 manifest=load(BASE/'snapshot/manifest.json')
 if file_hash(manifest['database_path'])!=manifest['database_sha256']:raise ValueError('Base frozen prices changed')
 files={str(queue):queue}
 for role,p in paths.items():
  files[str(p)]=p;immutable_write(OUT/'inputs'/role/p.name,p.read_bytes())
  name='summary_v2.json' if role=='direct' else 'summary.json';q=p.parent/name;files[str(q)]=q;immutable_write(OUT/'inputs'/role/name,q.read_bytes())
 for name in ['validation.json','representative_timelines.json']:
  p=PACKET/'source_review'/name;files[str(p)]=p;immutable_write(OUT/'inputs/source_review'/name,p.read_bytes())
 native={}
 for role,name in [('direct','summary_v2.json'),('source_review','summary.json')]:
  for s in load(PACKET/role/name)['sources']:
   cap=s['capture'];p=Path(s.get('native_path') or s['path']);sha=cap['sha256'];target=OUT/'native'/sha[:2]/sha
   if cap['status']!=200 or digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))!=cap['capture_id']:raise ValueError('Changed native capture metadata')
   n=copy_verified(p,target,sha,cap['bytes']);native[sha]=dict(capture=cap,path=str(target),bytes=n)
 bridge=load(PACKET/'alias/summary.json')['official_bridge_source_sha256'];path=BULK/'coordinator/native'/bridge[:2]/bridge;target=OUT/'native'/bridge[:2]/bridge;copy_verified(path,target,bridge);native[bridge]=dict(path=str(target),sha256=bridge,role='Exact dated official ticker-change bridge')
 immutable_write(OUT/'native_proof.json',encoded(native))
 code=[ROOT/'src/backtests'/n for n in ['unit_boundary_reconciliation.py','boundary_direct_evidence.py','boundary_alias_evidence.py','bulk_action_evidence.py','data_store.py','readiness_runner.py']]+[Path(__file__)]
 for p in code:immutable_write(OUT/'code'/p.relative_to(ROOT),p.read_bytes())
 ch=digest(encoded({str(p.relative_to(ROOT)):file_hash(p) for p in code}));frozen=dict(schema='unit-boundary-reconciliation-manifest-v1',base_snapshot_id=manifest['snapshot_id'],case_queue_hash=file_hash(queue),input_hashes={k:file_hash(p) for k,p in files.items()},native_proof_hash=file_hash(OUT/'native_proof.json'),code_hash=ch,cases=99,workers=4,source_dates_shifted=False,prices_changed=False,backtesting_admitted=False);frozen['reconciliation_id']=digest(encoded(frozen));immutable_write(OUT/'manifest.json',encoded(frozen))
 jobs=[(c,roles['direct'][boundary_id(c)],roles['alias'][boundary_id(c)],roles['source_review'][boundary_id(c)],ch) for c in cases];results=[];started=time.monotonic()
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
  for f in as_completed([pool.submit(work,j) for j in jobs]):results.append(f.result())
 results.sort(key=lambda x:x['case_id']);rs=[x['result'] for x in results]
 from collections import Counter
 summary=dict(schema='unit-boundary-reconciliation-summary-v1',reconciliation_id=frozen['reconciliation_id'],cases=99,stocks=len({r['symbol'] for r in rs}),workers=4,elapsed_seconds=round(time.monotonic()-started,3),cache_hits=sum(x['cache_hit'] for x in results),states=dict(Counter(r['state'] for r in rs)),source_event_evidence_located=sum(r['source_event_evidence_located'] for r in rs),timing_review_cases=sum(r['state']=='EARLIER_OR_NEARBY_UNIT_EVENT_TIMING_REVIEW' for r in rs),compound_terms_sequence_review=sum(r['compound_terms_sequence_review'] for r in rs),full_economic_continuity_passes=0,price_factors_applied=0,prices_changed=0,backtesting_admitted=False)
 expected={'SOURCE_UNIT_EVENT_ON_LAST_OLD_LABEL_DATE':94,'PRIMARY_NON_SPLIT_IDENTIFIER_BOUNDARY_EXPLAINED':1,'EARLIER_OR_NEARBY_UNIT_EVENT_TIMING_REVIEW':4};assert summary['states']==expected and summary['source_event_evidence_located']==95
 folder=OUT/('cached_replay' if replay else 'combined');immutable_write(folder/'results.json',encoded(results));immutable_write(folder/'summary.json',encoded(summary))
 timing=[r for r in rs if r['state']=='EARLIER_OR_NEARBY_UNIT_EVENT_TIMING_REVIEW'];compound=[r for r in rs if r['compound_terms_sequence_review']];special=[r for r in rs if r['primary_identifier_evidence']]
 immutable_write(folder/'next_review_queue.json',encoded(dict(schema='post-boundary-evidence-review-queue-v1',timing_cases=timing,compound_sequence_cases=compound,reconstruction_accounting_cases=special,previously_matched_37_boundaries_require_terms_review=True,all99cases_retained=True,backtesting_admitted=False)))
 from io import StringIO
 stream=StringIO();w=csv.DictWriter(stream,fieldnames=['symbol','old_isin','new_isin','last_old_native_date','first_new_native_date','source_event_dates','state','source_event_evidence_located','compound_terms_sequence_review','backtesting_admitted']);w.writeheader()
 for r in rs:w.writerow(dict(symbol=r['symbol'],old_isin=r['original_case']['old_isin'],new_isin=r['original_case']['new_isin'],last_old_native_date=r['last_old_native_isin_date'],first_new_native_date=r['first_new_native_isin_date'],source_event_dates=';'.join(r['source_event_dates']),state=r['state'],source_event_evidence_located=r['source_event_evidence_located'],compound_terms_sequence_review=r['compound_terms_sequence_review'],backtesting_admitted=False))
 immutable_write(folder/'boundaries.csv',stream.getvalue().encode());print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
