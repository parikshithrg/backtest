#!/usr/bin/env python3
"""Independent all-stock replay of published research/execution intersections."""
import csv,gzip,hashlib,json,multiprocessing,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def packet(entry):
 p=ROOT/entry['path'];assert sha(p)==entry['sha256'];return json.loads(gzip.decompress(p.read_bytes()))
def check(args):
 symbol,entry,raw_entry,research_entry,version=args
 got=packet(entry);raw=packet(raw_entry);folder=ROOT/version
 assessment_path=folder/research_entry['assessment'];assert sha(assessment_path)==research_entry['assessment_sha256'];a=json.loads(assessment_path.read_text())
 path=folder/research_entry['usable'];assert sha(path)==a['artifact_sha256'][path.name]
 with gzip.open(path,'rt') as f:research=list(csv.DictReader(f))
 byday={r['timestamp'][:10]:(i,r) for i,r in enumerate(research)};assert len(byday)==len(research)
 sources={str(t['id']):t for t in a['source_tasks']};expected=[];count=0
 for original in raw['episodes']:
  group=[];previous=None
  for i,row in enumerate(original['rows']):
   hit=byday.get(row['session'])
   if hit is None:
    if group:expected.append((original,group));group=[]
    previous=None;continue
   j,r=hit
   if previous and (i!=previous[0]+1 or j!=previous[1]+1 or r['window_id']!=previous[2]):
    if group:expected.append((original,group));group=[]
   group.append((row,r));previous=(i,j,r['window_id'])
  if group:expected.append((original,group))
 assert len(expected)==len(got['episodes']),(symbol,'windows')
 for ep,(original,group) in zip(got['episodes'],expected):
  assert ep['feature_price_mode']=='KITE_ADJUSTED_CLOSE_RESEARCH_V1'
  assert len(ep['rows'])==len(group)
  dates={r['session'] for r,k in group}
  assert ep['events']==[e for e in original['events'] if e['effective_on'] in dates]
  assert ep['low_variants']=={k:{d:v for d,v in vs.items() if d in dates} for k,vs in original['low_variants'].items()}
  for actual,(native,research) in zip(ep['rows'],group):
   assert {k:v for k,v in actual.items() if k!='research_price'}==native,(symbol,'raw price changed')
   attached=actual['research_price'];source=sources[str(research['source_task_id'])]
   assert attached==dict(session=native['session'],close=research['close'],source_task_id=str(research['source_task_id']),source_row_number=int(research['source_row_number']),source_sha256=source['sha'],window_id=research['window_id'])
   count+=1
 assert count==entry['retained_rows']==got['daily_research_join']['matched_rows']
 assert set(raw.get('flags',[])).issubset(got['flags'])
 assert set(a['global_flags']).issubset(got['flags'])
 assert {f['code'] for f in a['known_collection_flags']}.issubset(got['flags'])
 if not raw['episodes']:assert not got['episodes'] and got['status']==raw['status']
 return dict(symbol=symbol,matched_rows=count,windows=len(expected),status='PASS')
def main():
 selection=json.loads((ROOT/'data/daily_delivery/latest.json').read_text());p=ROOT/selection['profile_path'];assert sha(p)==selection['sha256'];profile=json.loads(p.read_text());identity=profile['source_inputs'];raw=json.loads((ROOT/identity['raw_profile']).read_text());assert sha(ROOT/identity['raw_profile'])==identity['raw_sha256']
 version='data/kite_datasets/versions/'+identity['research_version'];research=json.loads((ROOT/version/'day_profile.json').read_text())
 ready=json.loads((p.parent/'READY.json').read_text());assert sha(ROOT/'data/backtest_refresh/active.json')==ready['active_raw_pointer_preserved_sha256']
 for relative,h in profile['publication_pins'].items():assert sha(ROOT/relative)==h,relative
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
  results=list(pool.map(check,[(s,e,raw['symbols'][s],research['symbols'][s],version) for s,e in sorted(profile['symbols'].items())],chunksize=1))
 report=dict(status='PASS',profile_sha256=sha(p),symbols=len(results),matched_rows_checked=sum(r['matched_rows'] for r in results),windows_checked=sum(r['windows'] for r in results),all_raw_prices_events_sensitivity_overlays_preserved=True,all_research_rows_and_provenance_replayed=True,active_raw_pointer_unchanged=True,stocks=results)
 out=ROOT/'outputs/daily-delivery-20261227';out.mkdir(parents=True,exist_ok=True);(out/'independent_verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='stocks'},indent=2))
if __name__=='__main__':main()
