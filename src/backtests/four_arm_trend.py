"""Frozen four-arm daily research; unchanged execution, causal entry gates."""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext,ROUND_CEILING
from pathlib import Path
import gzip,json,multiprocessing,time
from .backtest_runtime import RuntimeRules,prepare_episode,path_metrics
from .product_independent import simulate
from .execution_scenarios import SCENARIOS
from .execution_terms import context
from .baseline_brackets_v2 import serial
from .individual_pf import trade_stats
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,code_pins,verify_pins
from .versioned_benchmark import load_benchmark
from .exploratory_runner import audit_path

ARMS=('BASELINE','MARKET','SECTOR','BOTH')
PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
FLAGS=['CURRENT_INDUSTRY_LABELS_RETROSPECTIVE_NOT_HISTORICAL_SECTOR_MEMBERSHIP',
       'SECTOR_IS_LEAVE_ONE_OUT_PEER_PROXY_NOT_OFFICIAL_SECTOR_INDEX',
       'CURRENT_CONSTITUENT_SURVIVORSHIP_BIAS','ALREADY_VIEWED_HISTORICAL_DATA_NOT_FRESH_OOS',
       'INDEPENDENT_EPISODES_NOT_ONE_CAPITAL_ACCOUNT','TWENTY_TRADE_SCREEN_NOT_STATISTICAL_VALIDATION']
_CTX=None

def peer_returns(packet,benchmark_dates,lookback=20):
    """Exact benchmark-session endpoints, never crossing an episode boundary."""
    positions={d:i for i,d in enumerate(benchmark_dates)};result={}
    with localcontext() as c:
        c.prec=48
        for ep in packet.get('episodes',[]):
            rows={r['session']:r for r in ep['rows']}
            for day,r in rows.items():
                j=positions.get(day,-1)
                if j<lookback:continue
                earlier=benchmark_dates[j-lookback]
                if earlier not in rows:continue
                a=rows[earlier]['research_price'];b=r['research_price']
                if a['session']!=earlier or b['session']!=day:raise ValueError('Research endpoint mismatch')
                start,end=D(a['close']),D(b['close'])
                if not start.is_finite() or not end.is_finite() or min(start,end)<=0:raise ValueError('Invalid peer price')
                if day in result:raise ValueError('Overlapping episodes')
                result[day]=dict(value=str(end/start-1),start=earlier,episode_id=ep['episode_id'])
    return result

def sector_gate(total,count,own,universe_size,benchmark_return,minimum=3,fraction='0.25'):
    """Subtract the tested stock before testing coverage and leadership."""
    with localcontext() as c:
        c.prec=48
        peers=count-(own is not None);needed=max(minimum,int((D(max(0,universe_size-1))*D(fraction)).to_integral_value(rounding=ROUND_CEILING)))
        result=dict(state='UNKNOWN',peers=peers,required_peers=needed,available_current_peers=max(0,universe_size-1),return_mean=None,benchmark_return=str(benchmark_return) if benchmark_return is not None else None,own_excluded=own is not None)
        if peers<needed or benchmark_return is None:return result
        avg=(D(total)-(D(own) if own is not None else 0))/peers
        result.update(state='LEADING' if avg>0 and avg>D(benchmark_return) else 'NOT_LEADING',return_mean=str(avg))
        return result

def allowed(arm,gate):
    if arm not in ARMS:raise ValueError('Unknown arm')
    common=gate['market_state']!='UNKNOWN' and gate['sector']['state']!='UNKNOWN'
    return common and (arm not in ('MARKET','BOTH') or gate['market_state']=='BULLISH') and (arm not in ('SECTOR','BOTH') or gate['sector']['state']=='LEADING')

def filter_actions(actions,dates,gates,arm,selection=None):
    return tuple(None if a=='BUY' and (not allowed(arm,gates[day]) or selection is not None and not selection.get(day[:4],False)) else a for a,day in zip(actions,dates))

def annual_selection(trades,claims,policy):
    rows=[]
    for year in range(policy['first_year'],policy['last_year']+1):
        cutoff=f'{year}-01-01';earlier=[t for t in trades if t['entry']['session']<cutoff and t['exit']['session']<cutoff]
        stats=trade_stats(earlier);known=[c for c in claims if c['known_on']<cutoff]
        pf=stats['individual_stock_profit_factor'];selected=not known and stats['closed_trades']>=policy['minimum_closed_trades'] and bool(pf) and (pf=='INF' or D(pf)>1)
        rows.append(dict(year=year,cutoff=cutoff,selected=selected,known_prior_unresolved=len(known),reason='UNRESOLVED_PRIOR_EPISODE_POSITION' if known else 'INSUFFICIENT_CLOSED_TRADES' if stats['closed_trades']<policy['minimum_closed_trades'] else 'PF_NOT_ABOVE_ONE' if not selected else 'EARLIER_PF_AND_SAMPLE_PASS',training_last_exit=max((t['exit']['session'] for t in earlier),default=None),**{'training_'+k:v for k,v in stats.items()}))
    return rows

def feature_worker(root,out,symbol,entry,dates):
    path=Path(root)/entry['path']
    if sha(path)!=entry['sha256']:raise ValueError('Packet changed')
    packet=json.loads(gzip.decompress(path.read_bytes()));returns=peer_returns(packet,dates)
    gzip_write(Path(out)/'features'/f'{symbol}.json.gz',dict(symbol=symbol,returns=returns,input_sha256=entry['sha256']))
    return symbol,len(returns)

def initialize(out):
    global _CTX
    out=Path(out);derived=json.loads((out/'derived_manifest.json').read_text())
    if sha(out/'context.json.gz')!=derived['context_sha256']:raise ValueError('Derived peer context changed')
    _CTX=json.loads(gzip.decompress((out/'context.json.gz').read_bytes()));_CTX['_feature_pins']=derived['features']

def boundary_claims(episodes,packet,path,through):
    claims=[]
    for i,ep in enumerate(episodes):
        result=ep['paths'].get(path)
        if not result or not result['ending_position']:continue
        end=ep['window'][1];candidates=[]
        if i+1<len(episodes):candidates.append(episodes[i+1]['window'][0])
        candidates.extend(b.get('effective_observed_session',b['session']) for b in packet.get('barriers',[]) if b.get('effective_observed_session',b['session'])>end)
        candidates=[day for day in candidates if end<day<=through]
        if candidates:
            claims.append(dict(episode_id=ep['episode_id'],last_mark_session=end,known_on=min(candidates),reason='UNRESOLVED_HELD_POSITION_AT_INDEPENDENT_EPISODE_BOUNDARY',entry=result['ending_position']['entry'],units=result['ending_position']['quantity']))
    return claims

def all_trades(episodes,path):return [t for ep in episodes for t in ep['paths'].get(path,{}).get('trades',[])]

def calculate_book(symbol,prepared,packet,arm,config,selections=None):
    rules=RuntimeRules(config);scenario=next(s for s in SCENARIOS if s['id']=='CENTRAL');episodes=[]
    for ep,bundle,actions,gates in prepared:
        dates=[b.session for b in bundle.market];filtered=filter_actions(actions,dates,gates,arm,selections);paths={};metrics=[];audits={}
        with localcontext(context()):
            for low,overrides in sorted(ep['low_variants'].items()):
                key='CENTRAL_STOP_FIRST_'+low
                r=simulate(bundle,bundle.native,scenario,'STOP_FIRST',low,overrides,filtered,rules=rules)
                audits[key]=audit_path(r)
                for fill in r['fills']:
                    if fill['side']=='buy':
                        day=fill['session'];g=gates[day]
                        if not allowed(arm,g) or g['source_session']>=day:raise ValueError('Noncausal/unpermitted gate entry')
                        if selections is not None and not selections.get(day[:4],False):raise ValueError('Unselected policy entry')
                r['marks']=r['marks'][bundle.evaluation_start_index:]
                metrics.append(serial(path_metrics(symbol,ep['episode_id'],key,r,config['initial_cash'])))
                # Full primary marks retained; alternatives retain marks hash and ledger.
                r=serial(r);r['daily_marks_sha256']=digest(r['marks'])
                if key!=PRIMARY:r['marks']=[]
                paths[key]=r
        episodes.append(dict(episode_id=ep['episode_id'],window=[bundle.native[bundle.evaluation_start_index]['session'],bundle.native[-1]['session']],paths=paths,metrics=metrics,audits=audits))
    return episodes

def summarize_book(symbol,industry,packet,episodes,arm,kind,config):
    paths=sorted({p for e in episodes for p in e['paths']}) or [PRIMARY];rows=[]
    for path in paths:
        trades=all_trades(episodes,path);stats=trade_stats(trades);claims=boundary_claims(episodes,packet,path,config['end'])
        metrics=[m for ep in episodes for m in ep['metrics'] if m['path']==path]
        costs=sum((D(f['costs']['total']) for ep in episodes for f in ep['paths'].get(path,{}).get('fills',[])),D(0))
        rows.append(dict(symbol=symbol,industry=industry,arm=arm,book=kind,path=path,status='UNRESOLVED_BOUNDARY_ACCOUNT' if claims else 'COMPLETE_CONDITIONAL' if episodes else packet.get('status','EXCLUDED'),**stats,episodes=len(metrics),evaluation_from='2016-01-01' if kind=='SELECTED' else config['start'],observed_start=min((m['start'] for m in metrics),default=None),observed_end=max((m['end'] for m in metrics),default=None),model_costs=str(costs),unresolved_boundary_claims=len(claims),pf_screen_eligible=bool(episodes) and not claims,ending_open_episodes=sum(bool(ep['paths'].get(path,{}).get('ending_position')) for ep in episodes),worst_episode_drawdown_pct=str(max((D(m['max_drawdown_pct']) for m in metrics),default=D(0))),data_flags=sorted(set(packet.get('flags',[])+FLAGS)),account_scope='INDEPENDENT_EPISODES_CLOSED_TRADES_NOT_SHARED_PORTFOLIO'))
    return rows

def worker(root,out,symbol,entry,manifest_hash):
    root=Path(root);out=Path(out);receipt=out/'receipts'/f'{symbol}.json'
    if receipt.exists():
        r=json.loads(receipt.read_text())
        if r['manifest_sha256']!=manifest_hash or sha(out/'stocks'/f'{symbol}.json.gz')!=r['result_sha256']:raise ValueError('Changed cached research task')
        return r
    ctx=_CTX;policy=ctx['policy'];config=policy['config'];industry=ctx['industries'].get(symbol);packet_path=root/entry['path']
    if sha(packet_path)!=entry['sha256']:raise ValueError('Packet changed')
    feature_path=out/'features'/f'{symbol}.json.gz'
    if sha(feature_path)!=ctx['_feature_pins'][symbol]:raise ValueError('Derived stock return feature changed')
    packet=json.loads(gzip.decompress(packet_path.read_bytes()));own=json.loads(gzip.decompress(feature_path.read_bytes()))['returns'];prepared=[];gate_rows=[]
    for ep in packet.get('episodes',[]):
        bundle,actions=prepare_episode(ep,config)
        if bundle is None:continue
        gates={}
        for i,(b,action) in enumerate(zip(bundle.market,actions)):
            if action!='BUY':continue
            previous=bundle.market[i-1].session if i else None;market=ctx['market'].get(previous,dict(state='UNKNOWN'));sector=ctx['sectors'].get(industry,{}).get(previous,dict(total='0',count=0));own_return=own.get(previous)
            sg=sector_gate(sector['total'],sector['count'],own_return['value'] if own_return else None,ctx['industry_counts'].get(industry,1),ctx['benchmark_returns'].get(previous),policy['sector_proxy']['minimum_peers'],policy['sector_proxy']['minimum_fraction_of_current_mapped_peers'])
            g=dict(session=b.session,source_session=previous,market_state=market['state'],sector=sg,industry=industry)
            if previous is not None and previous>=b.session:raise ValueError('Gate source is not prior')
            gates[b.session]=g;gate_rows.append(dict(episode_id=ep['episode_id'],**g))
        prepared.append((ep,bundle,actions,gates))
    output={};rows=[];selection_rows=[];allclaims=[]
    for arm in ARMS:
        shadow=calculate_book(symbol,prepared,packet,arm,config);claims=boundary_claims(shadow,packet,PRIMARY,config['end'])
        selections=annual_selection(all_trades(shadow,PRIMARY),claims,policy['selection']);mapping={str(r['year']):r['selected'] for r in selections}
        selected=calculate_book(symbol,prepared,packet,arm,config,mapping)
        output[arm]=dict(shadow=shadow,selected=selected,selection=selections,shadow_claims=claims,selected_claims=boundary_claims(selected,packet,PRIMARY,config['end']))
        for kind,episodes in [('SHADOW',shadow),('SELECTED',selected)]:rows.extend(summarize_book(symbol,industry,packet,episodes,arm,kind,config))
        st=all_trades(selected,PRIMARY);shadow_trades=all_trades(shadow,PRIMARY)
        for row in selections:
            year=row['year'];later=[t for t in st if t['exit']['session'][:4]==str(year)];cohort=[t for t in shadow_trades if t['entry']['session'][:4]==str(year) and t['exit']['session'][:4]==str(year)]
            selection_rows.append(dict(symbol=symbol,industry=industry,arm=arm,**row,**{'actual_policy_'+k:v for k,v in trade_stats(later).items()},**{'shadow_same_year_entry_exit_'+k:v for k,v in trade_stats(cohort).items()},actual_policy_carried_in_trades=sum(t['entry']['session'][:4]!=str(year) for t in later),later_result_scope='EXIT_YEAR_SELECTED_POLICY_INCLUDES_PRIOR_YEAR_ENTRIES_SEPARATELY_COUNTED'))
        allclaims.extend(dict(symbol=symbol,arm=arm,book=kind,**c) for kind,cs in [('SHADOW',claims),('SELECTED',output[arm]['selected_claims'])] for c in cs)
    result=dict(symbol=symbol,manifest_sha256=manifest_hash,input_sha256=entry['sha256'],industry=industry,flags=sorted(set(packet.get('flags',[])+FLAGS)),gate_crosses=gate_rows,arms=output,stock_rows=rows,selection_rows=selection_rows,claims=allclaims)
    dest=out/'stocks'/f'{symbol}.json.gz';gzip_write(dest,result)
    r=dict(symbol=symbol,state='COMPLETE' if prepared else packet.get('status','EXCLUDED'),manifest_sha256=manifest_hash,result_sha256=sha(dest),gate_crosses=len(gate_rows));atomic_json(receipt,r);return r

def run(root,out,workers=4):
    root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    if not 1<=workers<=4:raise ValueError('Use one to four workers')
    policy_path=root/'config/research/four_arm_trend_v1.json';policy=json.loads(policy_path.read_text());selector=root/policy['dataset_selector'];profile_path=root/json.loads(selector.read_text())['profile_path'];profile=json.loads(profile_path.read_text());symbols=sorted(profile['symbols'])
    benchmark_path=root/profile['benchmark_profile'];bmprofile=json.loads(benchmark_path.read_text());benchmark=load_benchmark(root,benchmark_path);dates=sorted(benchmark['by_session'])
    snapshot=root/policy['industry_snapshot'];members=json.loads(snapshot.read_text());industries={r['metadata']['symbol']:r['metadata'].get('industry') for r in members if r['metadata']['symbol'] in symbols};counts=Counter(industries.values())
    pins=code_pins();pins.update({str(p):sha(p) for p in [policy_path,selector,profile_path,benchmark_path,root/bmprofile['candidate_path'],snapshot,root/'src/backtests/four_arm_trend.py',root/'scripts/run_four_arm_trend.py',root/'src/backtests/exploratory_runner.py']});pins.update({str(root/e['path']):e['sha256'] for e in profile['symbols'].values()})
    manifest=dict(schema='FOUR_ARM_FROZEN_RUN_V1',policy=policy,symbols=symbols,profile=str(profile_path.relative_to(root)),dataset_id=profile['dataset_id'],pins=pins,workers=workers)
    manifest_path=out/'manifest.json'
    if manifest_path.exists() and json.loads(manifest_path.read_text())!=manifest:raise ValueError('Manifest changed; retain old attempt and use a new output folder')
    verify_pins(pins);atomic_json(manifest_path,manifest);h=digest(manifest);start=time.monotonic();print('Frozen '+h+'; '+str(len(symbols))+' stocks; four arms and actual earlier-selected books',flush=True)
    if not (out/'context.json.gz').exists():
        with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
            futures=[pool.submit(feature_worker,str(root),str(out),s,profile['symbols'][s],dates) for s in symbols]
            for i,f in enumerate(as_completed(futures),1):f.result();atomic_json(out/'progress.json',dict(phase='PEER_FEATURES',completed=i,total=len(symbols)))
        sectors=defaultdict(dict)
        with localcontext() as c:
            c.prec=48
            for s in symbols:
                industry=industries.get(s)
                if not industry:continue
                for day,r in json.loads(gzip.decompress((out/'features'/f'{s}.json.gz').read_bytes()))['returns'].items():
                    entry=sectors[industry].setdefault(day,dict(total='0',count=0));entry['total']=str(D(entry['total'])+D(r['value']));entry['count']+=1
            closes={d:benchmark['by_session'][d]['close'] for d in dates};returns={d:str(D(closes[d])/D(closes[dates[i-20]])-1) for i,d in enumerate(dates) if i>=20 and closes[d] is not None and closes[dates[i-20]] is not None}
        ctx=dict(policy=policy,industries=industries,industry_counts=dict(counts),market=benchmark['by_session'],benchmark_returns=returns,sectors=dict(sectors));gzip_write(out/'context.json.gz',ctx)
        atomic_json(out/'derived_manifest.json',dict(source_manifest_sha256=h,context_sha256=sha(out/'context.json.gz'),features={s:sha(out/'features'/f'{s}.json.gz') for s in symbols}))
    derived=json.loads((out/'derived_manifest.json').read_text())
    if derived['source_manifest_sha256']!=h or sha(out/'context.json.gz')!=derived['context_sha256']:raise ValueError('Derived manifest mismatch')
    context_hash=sha(out/'context.json.gz');receipts=[]
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork'),initializer=initialize,initargs=(str(out),)) as pool:
        futures=[pool.submit(worker,str(root),str(out),s,profile['symbols'][s],h) for s in symbols]
        for f in as_completed(futures):
            receipts.append(f.result());i=len(receipts)
            if i%25==0 or i==len(symbols):
                progress=dict(phase='FOUR_ARMS_AND_EARLIER_SELECTION',completed=i,total=len(symbols),elapsed_seconds=round(time.monotonic()-start,1));atomic_json(out/'progress.json',progress);print(json.dumps(progress),flush=True)
    verify_pins(pins)
    if sha(out/'context.json.gz')!=context_hash:raise ValueError('Prepared peer context changed during run')
    for s,hsh in derived['features'].items():
        if sha(out/'features'/f'{s}.json.gz')!=hsh:raise ValueError('Prepared peer feature changed during run')
    stock_rows=[];selections=[];claims=[];gate_counts=Counter();coverage=[]
    for s in symbols:
        result=json.loads(gzip.decompress((out/'stocks'/f'{s}.json.gz').read_bytes()));stock_rows.extend(result['stock_rows']);selections.extend(result['selection_rows']);claims.extend(result['claims']);coverage.append(dict(symbol=s,industry=result['industry'],gate_crosses=len(result['gate_crosses']),flags=result['flags']))
        gate_counts.update('MARKET_'+g['market_state']+'__SECTOR_'+g['sector']['state'] for g in result['gate_crosses'])
    csv_write(out/'stock_wise_results.csv',stock_rows);csv_write(out/'annual_earlier_selection.csv',selections);csv_write(out/'unresolved_boundary_claims.csv',claims);csv_write(out/'stock_coverage.csv',coverage)
    primary=[r for r in stock_rows if r['path']==PRIMARY];csv_write(out/'primary_stock_results.csv',primary)
    latest=[r for r in selections if r['year']==policy['selection']['last_year']];csv_write(out/'selection_2026_followthrough.csv',latest)
    summary=dict(status='COMPLETE_CONDITIONAL_RESEARCH',manifest_sha256=h,stocks=len(symbols),primary_rows=len(primary),all_path_rows=len(stock_rows),annual_selection_rows=len(selections),elapsed_seconds=round(time.monotonic()-start,1),gate_counts=dict(gate_counts),unresolved_boundary_claim_rows=len(claims),context_sha256=context_hash,worker_states=dict(Counter(r['state'] for r in receipts)),fresh_oos=False,live_orders=False)
    atomic_json(out/'execution_summary.json',summary);print(json.dumps(summary),flush=True);return summary
