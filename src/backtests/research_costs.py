"""Frozen full-family cost stress; CENTRAL annual permissions never reselected."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
import json,gzip,time,multiprocessing
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,verify_pins
from .backtest_runtime import RuntimeRules,prepare_episode,path_metrics
from .product_independent import simulate
from .execution_scenarios import SCENARIOS
from .execution_terms import context
from .baseline_brackets_v2 import serial
from .individual_pf import trade_stats
from .four_arm_trend import filter_actions,boundary_claims,all_trades
from .mean_reversion import prepared_episodes,adapter_config,expectancy
from .exploratory_runner import audit_path

PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
def load(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def locked_mapping(rows):return {str(r['year']):r['selected'] for r in rows}
def evaluate(symbol,packet,prepared,config,strategy,book,selection,scenario):
    episodes=[];cost=next(s for s in SCENARIOS if s['id']==scenario)
    for ep,bundle,actions,gates in prepared:
        dates=[b.session for b in bundle.market]
        if strategy!='RSI2_PULLBACK':actions=filter_actions(actions,dates,gates,strategy,selection)
        else:actions=tuple(None if a=='BUY' and selection is not None and not selection.get(day[:4],False) else a for a,day in zip(actions,dates))
        paths={};metrics=[]
        with localcontext(context()):
            for low,overrides in sorted(ep['low_variants'].items()):
                key=scenario+'_STOP_FIRST_'+low;r=simulate(bundle,bundle.native,cost,'STOP_FIRST',low,overrides,actions,rules=RuntimeRules(config));audit_path(r)
                r['marks']=r['marks'][bundle.evaluation_start_index:];metrics.append(serial(path_metrics(symbol,ep['episode_id'],key,r,config['initial_cash'])));r=serial(r);r['marks']=[];paths[key]=r
        episodes.append(dict(episode_id=ep['episode_id'],window=[dates[bundle.evaluation_start_index],dates[-1]],paths=paths,metrics=metrics))
    rows=[];claims=[]
    for path in sorted({p for e in episodes for p in e['paths']}) or [scenario+'_STOP_FIRST_NATIVE']:
        ts=all_trades(episodes,path);cs=boundary_claims(episodes,packet,path,config['end']);ms=[m for e in episodes for m in e['metrics'] if m['path']==path]
        rows.append(dict(symbol=symbol,strategy=strategy,book=book,cost=scenario,path=path,**trade_stats(ts),**expectancy(ts),unresolved_boundary_claims=len(cs),pf_screen_eligible=bool(episodes) and not cs,status='UNRESOLVED_BOUNDARY_ACCOUNT' if cs else 'COMPLETE_CONDITIONAL' if episodes else packet.get('status','EXCLUDED'),worst_episode_drawdown_pct=str(max((D(m['max_drawdown_pct']) for m in ms),default=D(0))),data_flags=packet.get('flags',[]),selection='CENTRAL_ORIGINAL_EARLIER_ONLY_LOCKED',account_scope='INDEPENDENT_RESET_EPISODES_NOT_SHARED_CAPITAL'))
        claims.extend(dict(symbol=symbol,strategy=strategy,book=book,cost=scenario,path=path,**c) for c in cs)
    return rows,claims,episodes

def worker(root,out,symbol,entry,policies,h):
    root=Path(root);out=Path(out);dest=out/'stocks'/f'{symbol}.json.gz'
    if dest.exists():
        r=load(dest)
        if r['manifest_hash']!=h:raise ValueError('Changed cached task')
        return r['rows'],r['claims']
    p=root/entry['path']
    if sha(p)!=entry['sha256']:raise ValueError('Changed packet')
    packet=load(p);trend=load(root/'outputs/four-arm-trend-20261228/stocks'/f'{symbol}.json.gz');mr=load(root/'outputs/mean-reversion-20261228/stocks'/f'{symbol}.json.gz')
    gates={r['episode_id']:{} for r in trend['gate_crosses']}
    for r in trend['gate_crosses']:gates[r['episode_id']][r['session']]=r
    prepared=[]
    for ep in packet.get('episodes',[]):
        bundle,actions=prepare_episode(ep,policies['trend']['config'])
        if bundle is not None:prepared.append((ep,bundle,actions,gates.get(ep['episode_id'],{})))
    mp,_=prepared_episodes(packet,policies['mr']);mp=[(ep,b,a,{}) for ep,b,a in mp]
    rows=[];claims=[];details={}
    for strategy in ['BASELINE','MARKET','SECTOR','BOTH','RSI2_PULLBACK']:
        ismr=strategy=='RSI2_PULLBACK';config=adapter_config(policies['mr']) if ismr else policies['trend']['config'];pr=mp if ismr else prepared
        source=mr['selection_rows'] if ismr else trend['arms'][strategy]['selection'];mapping=locked_mapping(source)
        for book,selection in [('SHADOW',None),('SELECTED',mapping)]:
            for scenario in ['CENTRAL','HEAVY']:
                rs,cs,eps=evaluate(symbol,packet,pr,config,strategy,book,selection,scenario);rows+=rs;claims+=cs
                details[strategy+'_'+book+'_'+scenario]=eps
                if scenario=='CENTRAL':
                    old=[r for r in (mr['stock_rows'] if ismr else trend['stock_rows']) if r['book']==book and (ismr or r['arm']==strategy)]
                    for r in rs:
                        match=next(x for x in old if x['path']==r['path'])
                        for k in ['closed_trades','individual_stock_profit_factor','closed_net_pnl','unresolved_boundary_claims']:
                            if r.get(k)!=match.get(k):raise ValueError(('CENTRAL reproduction mismatch',symbol,strategy,book,k,r.get(k),match.get(k)))
    gzip_write(dest,dict(symbol=symbol,manifest_hash=h,rows=rows,claims=claims,details=details));return rows,claims

def run(root,out,workers=2):
    root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    prior=root/'outputs/mean-reversion-20261228/manifest.json';old=json.loads(prior.read_text());profile=json.loads((root/old['profile']).read_text());policies={'trend':json.loads((root/'config/research/four_arm_trend_v1.json').read_text()),'mr':old['policy']}
    pins={str(p):sha(p) for p in [prior,root/'src/backtests/research_costs.py',root/'config/research/four_arm_trend_v1.json']};pins.update(old['pins'])
    for folder in ['four-arm-trend-20261228','mean-reversion-20261228']:
        pins.update({str(p):sha(p) for p in (root/'outputs'/folder/'stocks').glob('*.json.gz')})
    manifest=dict(policy='FIVE_FROZEN_HYPOTHESES_CENTRAL_AND_HEAVY_STOP_FIRST_ALL_LOW_PATHS',annual_selection='ORIGINAL_CENTRAL_LOCKED_NO_RESELECTION',scenarios=list(SCENARIOS),symbols=sorted(profile['symbols']),pins=pins,workers=workers,parameter_search=False)
    target=out/'manifest.json'
    if target.exists() and json.loads(target.read_text())!=manifest:raise ValueError('Manifest changed')
    verify_pins(pins);atomic_json(target,manifest);h=digest(manifest);rows=[];claims=[];start=time.monotonic()
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context("fork")) as pool:
        jobs=[pool.submit(worker,str(root),str(out),s,e,policies,h) for s,e in sorted(profile['symbols'].items())]
        for i,f in enumerate(as_completed(jobs),1):
            rs,cs=f.result();rows+=rs;claims+=cs
            if i%25==0:print(i,flush=True);atomic_json(out/'progress.json',dict(completed=i,total=500))
    verify_pins(pins);rows.sort(key=lambda r:(r['symbol'],r['strategy'],r['book'],r['path']));csv_write(out/'stock_wise_results.csv',rows);csv_write(out/'unresolved_claims.csv',claims)
    primary=[r for r in rows if r['path'].endswith('_NATIVE')];csv_write(out/'primary_stock_results.csv',primary)
    summary=dict(status='COMPLETE_CONDITIONAL_RESEARCH',stocks=500,rows=len(rows),primary_rows=len(primary),claim_rows=len(claims),elapsed_seconds=round(time.monotonic()-start,1),central_original_reproduction='PASS_ALL_STOCKS_BOOKS_PATHS',parameter_search=False)
    atomic_json(out/'summary.json',summary);print(summary,flush=True)
