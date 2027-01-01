"""One frozen top-down delivery setup over the existing execution engine."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
from pathlib import Path
import gzip,json,multiprocessing,time
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,code_pins,verify_pins
from .backtest_runtime import prepare_episode,RuntimeRules,path_metrics
from .product_independent import simulate
from .four_arm_trend import allowed,all_trades,boundary_claims
from .execution_scenarios import SCENARIOS
from .execution_terms import context
from .baseline_brackets_v2 import serial
from .individual_pf import trade_stats
from .mean_reversion import expectancy
from .exploratory_runner import audit_path
PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
FLAGS=['FROZEN_ONE_DELIVERY_LEADERSHIP_HYPOTHESIS','SECTOR_CURRENT_INDUSTRY_PROXY_NOT_DATED_SECTOR_INDEX','ALREADY_VIEWED_HISTORY_NOT_FRESH_OOS','INDEPENDENT_EPISODE_ACCOUNTS_NOT_SHARED_CASH','DESCRIPTIVE_TARGET_FREQUENCY_NOT_CALIBRATED_PREDICTION','OPEN_UNRESOLVED_ENTRIES_NOT_DROPPED_FROM_DENOMINATOR']
def load(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def admission(gate,own,episode_id,previous):
    if gate['source_session']!=previous:raise ValueError('Gate must use exactly previous completed stock close')
    if not own or own.get('episode_id')!=episode_id:return dict(reference=False,setup=False,state='UNKNOWN_STOCK_RETURN')
    if own['start']>=previous:raise ValueError('Noncausal stock return endpoints')
    if gate['market_state']=='UNKNOWN' or gate['sector']['state']=='UNKNOWN':return dict(reference=False,setup=False,state='UNKNOWN_MARKET_OR_SECTOR')
    if not allowed('BOTH',gate):return dict(reference=False,setup=False,state='MARKET_OR_SECTOR_NOT_QUALIFIED')
    stock,peer=D(own['value']),D(gate['sector']['return_mean'])
    if not stock.is_finite() or not peer.is_finite():raise ValueError('Finite returns required')
    leading=stock>peer
    return dict(reference=True,setup=leading,state='LEADER' if leading else 'NOT_LEADER',stock_return=str(stock),peer_return=str(peer),return_start=own['start'])
def gate_actions(actions,dates,records,book):
    if book not in ('REFERENCE','SETUP'):raise ValueError('Unknown book')
    key=book.lower()
    return tuple(None if a=='BUY' and not records[d][key] else a for a,d in zip(actions,dates))
def outcome(trade):
    reason=trade['exit']['reason']
    if 'target' in reason:return 'TARGET'
    if 'stop' in reason:return 'STOP'
    if reason=='SMA_sticky_exit':return 'TREND_EXIT'
    raise ValueError('Unexpected existing-engine exit '+reason)
def outcome_stats(trades,ending_positions):
    c=Counter(outcome(t) for t in trades);filled=len(trades)+ending_positions
    with localcontext(context()):
        return dict(target_exits=c['TARGET'],stop_exits=c['STOP'],trend_exits=c['TREND_EXIT'],ending_unclosed_entries=ending_positions,filled_entries=filled,target_pct_all_entries=str(D(c['TARGET'])*100/filled) if filled else '',target_pct_closed_entries=str(D(c['TARGET'])*100/len(trades)) if trades else '',**expectancy(trades))
def evaluate(symbol,packet,prepared,config,book,scenario):
    s=next(s for s in SCENARIOS if s['id']==scenario);episodes=[];decisions=[]
    with localcontext(context()):
        for ep,bundle,actions,admissions in prepared:
            filtered=gate_actions(actions,[b.session for b in bundle.market],admissions,book);paths={};metrics=[]
            for low,overrides in sorted(ep['low_variants'].items()):
                key=scenario+'_STOP_FIRST_'+low;r=simulate(bundle,bundle.native,s,'STOP_FIRST',low,overrides,filtered,rules=RuntimeRules(config));audit_path(r)
                for f in r['fills']:
                    if f['side']=='buy':
                        i=f['index'];g=admissions[f['session']]
                        if not g[book.lower()] or f['signal_source_session']>=f['session']:raise ValueError('Invalid leadership entry')
                        f['setup_source_session']=f['signal_source_session'];f['setup_admission']=g
                decisions.extend(serial(dict(episode_id=ep['episode_id'],book=book,path=key,**x)) for x in r['decisions'])
                r['marks']=r['marks'][bundle.evaluation_start_index:];metrics.append(serial(path_metrics(symbol,ep['episode_id'],key,r,config['initial_cash'])));r=serial(r);r['daily_marks_sha256']=digest(r['marks']);r['marks']=[];paths[key]=r
            episodes.append(dict(episode_id=ep['episode_id'],window=[bundle.native[bundle.evaluation_start_index]['session'],bundle.native[-1]['session']],paths=paths,metrics=metrics))
    rows=[];claims=[];outcomes=[];periods=[]
    for path in sorted({p for ep in episodes for p in ep['paths']}) or [scenario+'_STOP_FIRST_NATIVE']:
        ts=all_trades(episodes,path);cs=boundary_claims(episodes,packet,path,config['end']);unresolved={c['episode_id'] for c in cs};ending=0
        for ep in episodes:
            rr=ep['paths'].get(path)
            if rr is None:continue
            for t in rr['trades']:
                outcomes.append(dict(symbol=symbol,book=book,path=path,episode_id=ep['episode_id'],entry=t['entry']['session'],exit=t['exit']['session'],outcome=outcome(t),exit_reason=t['exit']['reason'],net_pnl=t['net_pnl'],initial_quantity=t['entry']['quantity'],initial_price=t['entry']['price'],initial_stop=t['entry']['stop']))
            if rr['ending_position']:
                ending+=1;outcomes.append(dict(symbol=symbol,book=book,path=path,episode_id=ep['episode_id'],entry=rr['ending_position']['entry']['session'],exit='',outcome='UNRESOLVED_BOUNDARY' if ep['episode_id'] in unresolved else 'OPEN_AT_RETAINED_END',net_pnl='',initial_quantity=rr['ending_position']['entry']['quantity'],initial_price=rr['ending_position']['entry']['price'],initial_stop=rr['ending_position']['entry']['stop']))
        row=dict(symbol=symbol,book=book,scenario=scenario,path=path,status='UNRESOLVED_BOUNDARY_ACCOUNT' if cs else 'COMPLETE_CONDITIONAL' if episodes else packet.get('status','EXCLUDED'),**trade_stats(ts),**outcome_stats(ts,ending),unresolved_boundary_claims=len(cs),terminal_open_entries=ending-len(cs),pf_screen_eligible=bool(episodes) and not cs,episodes=len(episodes),observed_start=min((e['window'][0] for e in episodes),default=None),observed_end=max((e['window'][1] for e in episodes),default=None),data_flags=sorted(set(packet.get('flags',[])+FLAGS)))
        rows.append(row);claims.extend(dict(symbol=symbol,book=book,path=path,**c) for c in cs)
    return episodes,rows,claims,outcomes,decisions

def worker(root,out,symbol,entry,policy,h,derived):
    root=Path(root);out=Path(out);dest=out/'stocks'/f'{symbol}.json.gz';receipt=out/'receipts'/f'{symbol}.json'
    if receipt.exists():
        rr=json.loads(receipt.read_text());assert rr['manifest_sha256']==h and sha(dest)==rr['sha256'];return rr
    old=root/policy['source_release'];pp=root/entry['path'];assert sha(pp)==entry['sha256']
    fp=old/'features'/f'{symbol}.json.gz';assert sha(fp)==derived['features'][symbol]
    packet=load(pp);previous=load(old/'stocks'/f'{symbol}.json.gz');features=load(fp)['returns'];gates={(g['episode_id'],g['session']):g for g in previous['gate_crosses']};prepared=[];signals=[]
    for ep in packet.get('episodes',[]):
        bundle,actions=prepare_episode(ep,policy['config'])
        if bundle is None:continue
        ad={}
        for i,(b,a) in enumerate(zip(bundle.market,actions)):
            if a!='BUY':continue
            prev=bundle.market[i-1].session;g=gates[ep['episode_id'],b.session];decision=admission(g,features.get(prev),ep['episode_id'],prev);ad[b.session]=decision
            signals.append(dict(symbol=symbol,episode_id=ep['episode_id'],source_session=prev,order_session=b.session,engine_decision_allowed=bundle.decision_allowed[i],**decision))
        prepared.append((ep,bundle,actions,ad))
    details={};rows=[];claims=[];outcomes=[];decisions=[]
    for book in ['REFERENCE','SETUP']:
        for cost in policy['config']['costs']:
            eps,rs,cs,os,ds=evaluate(symbol,packet,prepared,policy['config'],book,cost);details[book+'_'+cost]=eps;rows+=rs;claims+=cs;outcomes+=os;decisions+=ds
    result=dict(symbol=symbol,manifest_sha256=h,signals=signals,details=details,stock_rows=rows,claims=claims,outcomes=outcomes,decisions=decisions,source_flags=packet.get('flags',[]));gzip_write(dest,result);rr=dict(symbol=symbol,manifest_sha256=h,sha256=sha(dest),signals=len(signals),setup_signals=sum(r['setup'] and r['engine_decision_allowed'] for r in signals));atomic_json(receipt,rr);return rr

def run(root,out,workers=4):
    root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True);policy_path=root/'config/research/delivery_leadership_v1.json';policy=json.loads(policy_path.read_text());old=root/policy['source_release'];oldmanifest=json.loads((old/'manifest.json').read_text());assert digest(oldmanifest)==policy['source_manifest_hash'];profile=json.loads((root/oldmanifest['profile']).read_text());derived=json.loads((old/'derived_manifest.json').read_text())
    pins=dict(oldmanifest['pins']);pins.update({str(p):sha(p) for p in [policy_path,root/'src/backtests/delivery_leadership_study.py',root/'scripts/run_delivery_leadership.py',old/'manifest.json',old/'derived_manifest.json']})
    for symbol in oldmanifest['symbols']:
        for folder in ['stocks','features']:
            p=old/folder/f'{symbol}.json.gz';pins[str(p)]=sha(p)
    manifest=dict(policy=policy,symbols=oldmanifest['symbols'],profile=oldmanifest['profile'],pins=pins,workers=workers)
    mp=out/'manifest.json'
    if mp.exists():assert json.loads(mp.read_text())==manifest
    else:atomic_json(mp,manifest)
    verify_pins(pins);h=digest(manifest);start=time.monotonic();print('Frozen single setup',h,flush=True)
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
        fs=[pool.submit(worker,str(root),str(out),s,profile['symbols'][s],policy,h,derived) for s in manifest['symbols']]
        for i,f in enumerate(as_completed(fs),1):
            f.result()
            if i%50==0 or i==len(fs):print(i,'/',len(fs),flush=True);atomic_json(out/'progress.json',dict(completed=i,total=len(fs)))
    verify_pins(pins);rows=[];claims=[];outcomes=[];signals=[];decisions=[]
    for symbol in manifest['symbols']:
        r=load(out/'stocks'/f'{symbol}.json.gz');rows+=r['stock_rows'];claims+=r['claims'];outcomes+=r['outcomes'];signals+=r['signals'];decisions+=r['decisions']
    primary=[r for r in rows if r['path'].endswith('_NATIVE')]
    for name,rs in [('stock_wise_results.csv',rows),('primary_stock_results.csv',primary),('entry_outcomes.csv',outcomes),('all_crossover_opportunities.csv',signals),('unresolved_claims.csv',claims),('execution_decisions.csv',decisions)]:csv_write(out/name,rs)
    summary=dict(status='COMPLETE_CONDITIONAL_RESEARCH',manifest_sha256=h,stocks=len(manifest['symbols']),primary_rows=len(primary),all_path_rows=len(rows),raw_crossover_opportunities=len(signals),setup_eligible_signals=sum(r['setup'] and r['engine_decision_allowed'] for r in signals),signal_states=dict(Counter(r['state'] for r in signals)),all_path_claim_rows=len(claims),elapsed_seconds=round(time.monotonic()-start,1),parameter_search=False,front_end_changes=False,fresh_oos=False,live_orders=False)
    atomic_json(out/'summary.json',summary);print(json.dumps(summary),flush=True);return summary
