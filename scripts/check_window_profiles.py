"""Offline study-specific readiness over existing frozen window structures."""
import sys,json,csv,io,multiprocessing
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.window_profile_readiness import profile_window,select_profile_windows,PROFILE_REQUIREMENTS
O=R/'outputs/accounting-window-20261216/windows';P=R/'outputs/compound-accounting-20261216/combined_v2/results.json';load=lambda p:json.loads(p.read_text())


def job(args):
    stock,codehash=args
    key=digest(encoded(dict(stock=stock,code_hash=codehash)));cache=R/'data/window_profile_cache'/(key+'.json')
    if cache.exists():
        d=load(cache)
        if d['dependency_key']!=key or digest(encoded(d['result']))!=d['result_hash']:raise ValueError('Changed profile cache')
        return dict(symbol=stock['symbol'],cache_hit=True,dependency_key=key,result=d['result'])
    if stock.get('backtesting_admitted') is not False:raise ValueError('Non-admitted source stock required')
    windows=[profile_window(w) for w in stock['windows']]
    if any(w['symbol']!=stock['symbol'] for w in windows):raise ValueError('Stock/window symbol mismatch')
    r=dict(schema='stock-window-input-profiles-v1',symbol=stock['symbol'],windows=windows,
        profiles={name:dict(state_counts=dict(Counter(w['profiles'][name]['state'] for w in windows)),ready_windows=sum(w['profiles'][name]['state']=='PASS' for w in windows),ready_rows=sum(w['observations'] for w in windows if w['profiles'][name]['state']=='PASS'),ready_recorded_pairs=sum(w['recorded_observation_pairs'] for w in windows if w['profiles'][name]['state']=='PASS'),missing_capability_window_counts=dict(Counter(c for w in windows for c in w['profiles'][name]['missing_capabilities']))) for name in PROFILE_REQUIREMENTS},
        raw_structures_preserved=True,strategies_run=0,backtesting_admitted=False,execution_admitted=False)
    immutable_write(cache,encoded(dict(dependency_key=key,result_hash=digest(encoded(r)),result=r)))
    return dict(symbol=stock['symbol'],cache_hit=False,dependency_key=key,result=r)


def main():
    replay='--replay' in sys.argv
    paths=dict(parent_results=P,parent_manifest=R/'outputs/compound-accounting-20261216/coordinator_v2/manifest.json',parent_verification=R/'outputs/compound-accounting-20261216/independent_verification.json')
    hashes={}
    for role,p in paths.items():
        b=p.read_bytes();hashes[role]=digest(b);immutable_write(O/'inputs'/role/p.name,b)
    assert load(paths['parent_verification'])['passed']
    stocks=load(P);assert len(stocks)==500 and len({s['symbol'] for s in stocks})==500
    code=[R/'src/backtests/window_profile_readiness.py',Path(__file__)];ch=digest(encoded({str(p.relative_to(R)):digest(p.read_bytes()) for p in code}))
    for p in code:immutable_write(O/'code'/p.relative_to(R),p.read_bytes())
    manifest=dict(schema='window-input-profile-manifest-v1',input_hashes=hashes,code_hash=ch,workers=4,stock_count=500,parent_windows=17021,prices_changed=False,backtesting_admitted=False);manifest['run_id']=digest(encoded(manifest));immutable_write(O/'manifest.json',encoded(manifest))
    with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:results=list(pool.map(job,[(s,ch) for s in stocks],chunksize=8))
    results.sort(key=lambda x:x['symbol']);rs=[r['result'] for r in results];windows=[w for r in rs for w in r['windows']]
    selections={name:select_profile_windows(rs,name,min_observations=1 if name=='raw_description' else 2) for name in PROFILE_REQUIREMENTS}
    summary=dict(schema='universe-window-input-profile-summary-v1',stocks=500,windows=len(windows),raw_rows=sum(w['observations'] for w in windows),recorded_pairs=sum(w['recorded_observation_pairs'] for w in windows),cache_hits=sum(r['cache_hit'] for r in results),workers=4,
        profiles={name:dict(ready_windows=len(selections[name]),ready_stocks=len({w['symbol'] for w in selections[name]}),ready_rows=sum(w['observations'] for w in windows if w['profiles'][name]['state']=='PASS'),ready_recorded_pairs=sum(w['recorded_observation_pairs'] for w in windows if w['profiles'][name]['state']=='PASS'),state_counts=dict(Counter(w['profiles'][name]['state'] for w in windows)),missing_capability_window_counts=dict(Counter(c for w in windows for c in w['profiles'][name]['missing_capabilities']))) for name in PROFILE_REQUIREMENTS},
        no_return_calculations_or_strategy_runs=True,economic_windows_admitted=0,backtesting_admitted=False,execution_admitted=False,
        limitations=['PASS applies only to the named input contract; raw recorded-pair inputs are not certified economic returns.','Retrospective segmentation is not a causal sample-selection rule.','Unknown action coverage, unit continuity, economic identity and exhaustive calendar stay REVIEW.','Private actual-holder records are not a prerequisite for mechanical/synthetic research; public accounting rules and predeclared model scope remain required.'])
    out=O/('cached_replay' if replay else 'combined');immutable_write(out/'results.json',encoded(results));immutable_write(out/'summary.json',encoded(summary));immutable_write(out/'selections.json',encoded(selections))
    f=io.StringIO();fields=['symbol','window_id','observed_from','observed_to','observations','recorded_observation_pairs',*PROFILE_REQUIREMENTS,'backtesting_admitted'];writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
    for w in windows:writer.writerow({**{k:w[k] for k in fields if k in w},**{p:w['profiles'][p]['state'] for p in PROFILE_REQUIREMENTS}})
    immutable_write(out/'windows.csv',f.getvalue().encode())
    validation=dict(passed=len(windows)==17021 and summary['raw_rows']==1995170,stock_count=len(rs),whole_window_selector_only=True,no_implicit_economic_admission=True,source_hashes=hashes,backtesting_admitted=False);assert validation['passed'];immutable_write(out/'validation.json',encoded(validation));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
