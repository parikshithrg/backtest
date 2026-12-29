"""Offline parallel raw-description windows over the frozen 500-stock snapshot."""
import sys,json,sqlite3,multiprocessing,csv,io
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.study_window_readiness import study_windows
from backtests.data_store import digest,encoded,immutable_write
O=R/'outputs/event-window-20261216/windows';load=lambda p:json.loads(p.read_text())

def job(args):
 symbol,base,cal,actions,db,ch=args
 key=digest(encoded(dict(symbol=symbol,baseline=base,calendar=cal,actions=actions,code_hash=ch,db_hash=DBHASH)))
 cache=R/'data/study_window_cache'/(key+'.json')
 if cache.exists():
  d=load(cache);assert digest(encoded(d['result']))==d['result_hash'];return dict(symbol=symbol,cache_hit=True,dependency_key=key,result=d['result'])
 c=sqlite3.connect(Path(db).as_uri()+'?mode=ro&immutable=1',uri=True)
 rows=[]
 for day,payload in c.execute('select session,payload from observations where series_id=? and session>=? order by session,sha',('NSE:'+symbol,'2000-01-01')):
  p=json.loads(payload);rows.append(dict(session=day,**{k:p.get(k) for k in ['raw_symbol','raw_isin','trading_series','price_basis']}))
 c.close();result=study_windows(symbol,rows,base,cal,actions)
 immutable_write(cache,encoded(dict(result=result,result_hash=digest(encoded(result)))))
 return dict(symbol=symbol,cache_hit=False,dependency_key=key,result=result)

if __name__=='__main__':
 manifest=load(R/'outputs/universe-readiness-20261215/snapshot/manifest.json');DBHASH=manifest['database_sha256'];db=manifest['database_path'];assert digest(Path(db).read_bytes())==DBHASH
 paths=dict(baseline=R/'outputs/universe-readiness-20261215/audit/results.json',calendar=R/'outputs/bulk-evidence-20261215/calendar/per_stock.json',actions=R/'outputs/bulk-evidence-20261215/actions/per_stock_v3.json')
 data={}
 for role,p in paths.items():
  body=p.read_bytes();immutable_write(O/'inputs'/role/p.name,body);data[role]=json.loads(body)
 base={r['symbol']:r['result'] for r in data['baseline']};assert len(base)==500 and set(base)==set(data['calendar'])==set(data['actions'])
 code=[R/'src/backtests/study_window_readiness.py',Path(__file__)]
 codehash=digest(encoded({str(p.relative_to(R)):digest(p.read_bytes()) for p in code}))
 for p in code:immutable_write(O/'code'/p.relative_to(R),p.read_bytes())
 frozen=dict(schema='study-window-run-manifest-v1',database_sha256=DBHASH,inputs={k:digest(p.read_bytes()) for k,p in paths.items()},code_hash=codehash,workers=4,stocks=500,backtesting_admitted=False);frozen['run_id']=digest(encoded(frozen));immutable_write(O/'manifest.json',encoded(frozen))
 jobs=[(s,base[s],data['calendar'][s],data['actions'][s],db,codehash) for s in sorted(base)]
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:results=list(pool.map(job,jobs,chunksize=8))
 out=O/('cached_replay' if '--replay' in sys.argv else 'combined');immutable_write(out/'results.json',encoded(results))
 rs=[r['result'] for r in results];ws=[w for r in rs for w in r['windows']]
 summary=dict(schema='study-window-summary-v1',stocks=len(rs),cache_hits=sum(r['cache_hit'] for r in results),raw_descriptive_windows=len(ws),raw_descriptive_rows=sum(r['structurally_selected_rows'] for r in rs),blank_native_label_rows=sum(r['blank_native_label_rows'] for r in rs),native_label_rows=sum(r['native_label_rows'] for r in rs),within_window_observation_pairs=sum(w['return_observation_pairs'] for w in ws),windows_at_least_252_observations=sum(w['observations']>=252 for w in ws),stocks_with_252_observation_window=sum(any(w['observations']>=252 for w in r['windows']) for r in rs),verified_economic_study_windows=0,backtesting_admitted=False,price_factors_applied=0,workers=4)
 immutable_write(out/'summary.json',encoded(summary));immutable_write(out/'barriers.json',encoded({r['symbol']:r['barriers'] for r in rs}))
 f=io.StringIO();fields=['symbol','window_id','observed_from','observed_to','observations','raw_isin','return_observation_pairs','raw_description','native_label','observed_reference_coverage','economic_return_study','backtesting_admitted'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for q in ws:w.writerow({**{k:q[k] for k in fields if k in q},'raw_description':q['capabilities']['raw_observation_description'],'native_label':q['capabilities']['native_label'],'observed_reference_coverage':q['capabilities']['observed_reference_coverage'],'economic_return_study':'REVIEW'})
 immutable_write(out/'windows.csv',f.getvalue().encode());print(json.dumps(summary,indent=2))
