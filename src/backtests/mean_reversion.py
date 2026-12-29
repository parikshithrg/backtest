"""One frozen RSI2 pullback hypothesis over the unchanged delivery execution core."""
from collections import Counter,deque
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
from pathlib import Path
import gzip,json,multiprocessing,time
from .backtest_runtime import RuntimeRules,prepare_episode,path_metrics
from .product_independent import simulate
from .execution_scenarios import SCENARIOS
from .execution_terms import context
from .baseline_brackets_v2 import serial
from .individual_pf import trade_stats
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,code_pins,verify_pins
from .four_arm_trend import annual_selection,boundary_claims,all_trades
from .exploratory_runner import audit_path

PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
FLAGS=['ONE_PREREGISTERED_RSI2_PULLBACK_HYPOTHESIS_NOT_PARAMETER_SEARCH',
       'CURRENT_CONSTITUENT_SURVIVORSHIP_BIAS','ALREADY_VIEWED_HISTORY_NOT_FRESH_OOS',
       'INDEPENDENT_EPISODES_NOT_SHARED_CAPITAL','CLOSED_TRADE_PF_EXCLUDES_OPEN_POSITIONS',
       'MIN20_TRADE_PF_SCREEN_NOT_STATISTICAL_VALIDATION']

def rsi_values(closes,period=2):
    if period!=2:raise ValueError('Only the frozen RSI2 definition is supported')
    values=[];gain=loss=None;initial_gains=[];initial_losses=[]
    with localcontext(context()):
        for i,price in enumerate(closes):
            price=D(price)
            if not price.is_finite() or price<=0:raise ValueError('Positive finite signal closes required')
            if i==0:values.append(None);previous=price;continue
            change=price-previous;previous=price;up=max(change,D(0));down=max(-change,D(0))
            if gain is None:
                initial_gains.append(up);initial_losses.append(down)
                if len(initial_gains)<period:values.append(None);continue
                gain=sum(initial_gains,D(0))/period;loss=sum(initial_losses,D(0))/period
            else:gain=(gain*(period-1)+up)/period;loss=(loss*(period-1)+down)/period
            values.append(D(50) if gain==loss==0 else D(100) if loss==0 else 100*gain/(gain+loss))
    return tuple(values)

def signal_actions(features,strategy):
    closes=[]
    with localcontext(context()):
        for b in features:closes.append(D(b.forward_close.numerator)/D(b.forward_close.denominator))
        rsi=rsi_values(closes,strategy['rsi_period']);fast=deque();slow=deque();fast_sum=slow_sum=D(0);actions=[None]*len(closes);signals=[]
        for i,(b,price) in enumerate(zip(features,closes)):
            fast.append(price);fast_sum+=price;slow.append(price);slow_sum+=price
            if len(fast)>strategy['reversion_period']:fast_sum-=fast.popleft()
            if len(slow)>strategy['trend_period']:slow_sum-=slow.popleft()
            if i+1<strategy['warmup_completed_closes'] or i+1==len(closes):continue
            mean=fast_sum/strategy['reversion_period'];trend=slow_sum/strategy['trend_period'];threshold=D(strategy['rsi_threshold'])
            buy=rsi[i-1] is not None and rsi[i-1]>=threshold and rsi[i]<threshold and price>trend
            exit=price>mean
            action='EXIT' if exit else 'BUY' if buy else None
            if action:
                actions[i+1]=action
                signals.append(dict(source_session=b.session,order_session=features[i+1].session,action=action,signal_close=str(price),rsi=str(rsi[i]),previous_rsi=str(rsi[i-1]),sma200=str(trend),sma5=str(mean),completed_closes=i+1,buy_condition=buy,exit_condition=exit))
    return tuple(actions),signals

def adapter_config(policy):
    # Used for validated source bars, brackets and the 201-close warmup only.
    # The adapter's unused SMA crossing actions are always discarded.
    return policy['config']|dict(fast=policy['adapter']['prepare_episode_fast'],slow=policy['adapter']['prepare_episode_slow'])

def prepared_episodes(packet,policy):
    prepared=[];signals=[];config=adapter_config(policy)
    for ep in packet.get('episodes',[]):
        bundle,_unused=prepare_episode(ep,config)
        if bundle is None:continue
        if bundle.source_indices and bundle.source_indices[0]!=0:raise ValueError('Fixed experiment requires complete retained indicator prefix')
        actions,records=signal_actions(bundle.features,policy['strategy'])
        prepared.append((ep,bundle,actions));signals.extend(dict(episode_id=ep['episode_id'],**r) for r in records)
    return prepared,signals

def calculate_book(symbol,prepared,policy,selections=None):
    config=adapter_config(policy);rules=RuntimeRules(config);scenario=next(s for s in SCENARIOS if s['id']=='CENTRAL');episodes=[]
    for ep,bundle,actions in prepared:
        dates=[b.session for b in bundle.market]
        filtered=tuple(None if a=='BUY' and selections is not None and not selections.get(d[:4],False) else a for a,d in zip(actions,dates));paths={};metrics=[];audits={}
        with localcontext(context()):
            for low,overrides in sorted(ep['low_variants'].items()):
                key='CENTRAL_STOP_FIRST_'+low;r=simulate(bundle,bundle.native,scenario,'STOP_FIRST',low,overrides,filtered,rules=rules)
                audits[key]=audit_path(r)
                for fill in r['fills']:
                    i=fill['index']
                    if fill['side']=='buy':
                        if filtered[i]!='BUY' or fill['signal_source_session']>=fill['session']:raise ValueError('Invalid RSI2 entry clock')
                        if selections is not None and not selections.get(fill['session'][:4],False):raise ValueError('Unselected policy entry')
                    fill['signal_strategy']='RSI2_PULLBACK'
                    if fill.get('reason')=='SMA_sticky_exit':
                        fill['execution_adapter_reason']=fill['reason'];fill['reason']='MEAN_REVERSION_STICKY_EXIT'
                r['marks']=r['marks'][bundle.evaluation_start_index:]
                metrics.append(serial(path_metrics(symbol,ep['episode_id'],key,r,config['initial_cash'])))
                r=serial(r);r['daily_marks_sha256']=digest(r['marks'])
                if key!=PRIMARY:r['marks']=[]
                paths[key]=r
        episodes.append(dict(episode_id=ep['episode_id'],window=[bundle.native[bundle.evaluation_start_index]['session'],bundle.native[-1]['session']],paths=paths,metrics=metrics,audits=audits))
    return episodes

def expectancy(trades):
    with localcontext(context()):
        values=[]
        for t in trades:
            entry=t['entry'];risk=entry['quantity']*(D(entry['price'])-D(entry['stop']))
            if risk<=0:raise ValueError('Initial positive risk required')
            values.append(D(t['net_pnl'])/risk)
        return dict(net_expectancy_R=str(sum(values,D(0))/len(values)) if values else '',mean_holding_observations=str(sum((D(t['holding_observations']) for t in trades),D(0))/len(trades)) if trades else '')

def summarize(symbol,packet,episodes,kind,config):
    rows=[]
    for path in sorted({p for ep in episodes for p in ep['paths']}) or [PRIMARY]:
        ts=all_trades(episodes,path);locks=boundary_claims(episodes,packet,path,config['end']);ms=[m for ep in episodes for m in ep['metrics'] if m['path']==path]
        costs=sum((D(f['costs']['total']) for ep in episodes for f in ep['paths'].get(path,{}).get('fills',[])),D(0))
        row=dict(symbol=symbol,strategy='RSI2_PULLBACK',book=kind,path=path,status='UNRESOLVED_BOUNDARY_ACCOUNT' if locks else 'COMPLETE_CONDITIONAL' if episodes else packet.get('status','EXCLUDED'),**trade_stats(ts),**expectancy(ts),episodes=len(ms),evaluation_from='2016-01-01' if kind=='SELECTED' else config['start'],observed_start=min((m['start'] for m in ms),default=None),observed_end=max((m['end'] for m in ms),default=None),model_costs=str(costs),unresolved_boundary_claims=len(locks),pf_screen_eligible=bool(episodes) and not locks,ending_open_episodes=sum(bool(ep['paths'].get(path,{}).get('ending_position')) for ep in episodes),worst_episode_drawdown_pct=str(max((D(m['max_drawdown_pct']) for m in ms),default=D(0))),data_flags=sorted(set(packet.get('flags',[])+FLAGS)),account_scope='INDEPENDENT_EPISODE_CLOSED_TRADES_NOT_SHARED_PORTFOLIO')
        rows.append(row)
    return rows

def worker(root,out,symbol,entry,policy,manifest_hash):
    root=Path(root);out=Path(out);receipt=out/'receipts'/f'{symbol}.json';dest=out/'stocks'/f'{symbol}.json.gz'
    if receipt.exists():
        saved=json.loads(receipt.read_text())
        if saved['manifest_sha256']!=manifest_hash or sha(dest)!=saved['result_sha256']:raise ValueError('Changed cached mean-reversion task')
        return saved
    path=root/entry['path']
    if sha(path)!=entry['sha256']:raise ValueError('Frozen input packet changed')
    packet=json.loads(gzip.decompress(path.read_bytes()));prepared,signals=prepared_episodes(packet,policy);shadow=calculate_book(symbol,prepared,policy)
    locks=boundary_claims(shadow,packet,PRIMARY,policy['config']['end']);training=annual_selection(all_trades(shadow,PRIMARY),locks,policy['selection']);mapping={str(r['year']):r['selected'] for r in training};selected=calculate_book(symbol,prepared,policy,mapping)
    selection_rows=[];shadow_ts=all_trades(shadow,PRIMARY);selected_ts=all_trades(selected,PRIMARY)
    for r in training:
        y=str(r['year']);later=[t for t in selected_ts if t['exit']['session'][:4]==y];cohort=[t for t in shadow_ts if t['entry']['session'][:4]==t['exit']['session'][:4]==y]
        selection_rows.append(dict(symbol=symbol,**r,**{'actual_policy_'+k:v for k,v in (trade_stats(later)|expectancy(later)).items()},**{'shadow_same_year_entry_exit_'+k:v for k,v in trade_stats(cohort).items()},actual_policy_carried_in_trades=sum(t['entry']['session'][:4]!=y for t in later)))
    claims=[dict(symbol=symbol,book=kind,**c) for kind,eps in [('SHADOW',shadow),('SELECTED',selected)] for c in boundary_claims(eps,packet,PRIMARY,policy['config']['end'])]
    result=dict(symbol=symbol,manifest_sha256=manifest_hash,input_sha256=entry['sha256'],strategy=policy['strategy'],flags=sorted(set(packet.get('flags',[])+FLAGS)),signals=signals,shadow=shadow,selected=selected,selection_rows=selection_rows,stock_rows=summarize(symbol,packet,shadow,'SHADOW',policy['config'])+summarize(symbol,packet,selected,'SELECTED',policy['config']),claims=claims)
    gzip_write(dest,result);record=dict(symbol=symbol,state='COMPLETE' if prepared else packet.get('status','EXCLUDED'),manifest_sha256=manifest_hash,result_sha256=sha(dest),signals=len(signals),buy_signals=sum(s['action']=='BUY' for s in signals));atomic_json(receipt,record);return record

def run(root,out,workers=4):
    root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    if not 1<=workers<=4:raise ValueError('One to four stock workers required')
    policy_path=root/'config/research/mean_reversion_rsi2_v1.json';policy=json.loads(policy_path.read_text());selector=root/policy['dataset_selector'];profile_path=root/json.loads(selector.read_text())['profile_path'];profile=json.loads(profile_path.read_text());symbols=sorted(profile['symbols'])
    pins=code_pins();pins.update({str(p):sha(p) for p in [policy_path,selector,profile_path,root/'src/backtests/mean_reversion.py',root/'src/backtests/four_arm_trend.py',root/'src/backtests/exploratory_runner.py',root/'scripts/run_mean_reversion.py']});pins.update({str(root/e['path']):e['sha256'] for e in profile['symbols'].values()})
    manifest=dict(schema='MEAN_REVERSION_FROZEN_RUN_V1',policy=policy,symbols=symbols,profile=str(profile_path.relative_to(root)),dataset_id=profile['dataset_id'],pins=pins,workers=workers)
    target=out/'manifest.json'
    if target.exists() and json.loads(target.read_text())!=manifest:raise ValueError('Manifest changed; retain prior attempt and use a new output folder')
    verify_pins(pins);atomic_json(target,manifest);h=digest(manifest);start=time.monotonic();records=[];print('Frozen '+h+'; '+str(len(symbols))+' stocks; one RSI2 rule, shadow and earlier-selected books',flush=True)
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
        jobs=[pool.submit(worker,str(root),str(out),s,profile['symbols'][s],policy,h) for s in symbols]
        for f in as_completed(jobs):
            records.append(f.result());i=len(records)
            if i%25==0 or i==len(symbols):
                progress=dict(completed=i,total=len(symbols),elapsed_seconds=round(time.monotonic()-start,1));atomic_json(out/'progress.json',progress);print(json.dumps(progress),flush=True)
    verify_pins(pins);rows=[];selection=[];claims=[]
    for s in symbols:
        r=json.loads(gzip.decompress((out/'stocks'/f'{s}.json.gz').read_bytes()));rows.extend(r['stock_rows']);selection.extend(r['selection_rows']);claims.extend(r['claims'])
    primary=[r for r in rows if r['path']==PRIMARY]
    csv_write(out/'stock_wise_results.csv',rows);csv_write(out/'primary_stock_results.csv',primary);csv_write(out/'annual_earlier_selection.csv',selection);csv_write(out/'selection_2026_followthrough.csv',[r for r in selection if r['year']==2026]);csv_write(out/'unresolved_boundary_claims.csv',claims)
    summary=dict(status='COMPLETE_CONDITIONAL_RESEARCH',manifest_sha256=h,stocks=len(symbols),primary_rows=len(primary),all_path_rows=len(rows),annual_selection_rows=len(selection),unresolved_claim_rows=len(claims),unresolved_stocks=len({c['symbol'] for c in claims}),buy_signals=sum(r['buy_signals'] for r in records),worker_states=dict(Counter(r['state'] for r in records)),elapsed_seconds=round(time.monotonic()-start,1),parameter_search=False,pristine_oos=False,live_orders=False)
    atomic_json(out/'execution_summary.json',summary);print(json.dumps(summary),flush=True);return summary
