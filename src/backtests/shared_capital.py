"""True shared-cash fixed-rule replay, with conservative unresolved-claim locks.

Standalone historical selection is frozen before 2016. Unknown economic episode
boundaries never produce fictional sales or free cash. A carried claim is locked
at its last validated mark; this is an operational stress convention, NOT an
upper/lower bound on its actual economic value or certified portfolio returns.
"""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D, localcontext
import csv,gzip,json
from .baseline_brackets_v2 import SPEC,levels,requested_quantity,serial
from .execution_scenarios import SCENARIOS,modeled_price,capacity_proxy,credit_record,ObservedSessions
from .execution_terms import context
from .exploratory_costs import stress_cost
from .exploratory_runner import prepare_episode
from .individual_pf import trade_stats
from .regime_filter import load_benchmark,eligibility

START='2016-01-01'
END='2026-11-30'
MAX_POSITIONS=4
PRIORITIES=('DEVELOPMENT_PF_DESC','ALPHABETICAL','REVERSE_ALPHABETICAL')

def load_selected(root,arm):
    root=Path(root)
    if arm not in ('control','filtered'):raise ValueError('Unsupported arm')
    name='BASELINE' if arm=='control' else 'REGIME'
    rows=list(csv.DictReader((root/'outputs/regime-comparison-20261222/historical_selection_followthrough.csv').open()))
    selected={r['symbol']:r for r in rows if r['strategy']==name and r['selected_using_development_only']=='True'}
    summary=json.loads((root/'outputs/regime-comparison-20261222/individual_pf_summary.json').read_text())
    if sorted(selected)!=sorted(summary['development_selection'][name]['symbols']):raise ValueError('Frozen selected identity mismatch')
    return selected

def load_inputs(root,arm):
    root=Path(root);selected=load_selected(root,arm);benchmark=load_benchmark(root);instruments={}
    for symbol,row in selected.items():
        data=json.loads(gzip.decompress((root/'outputs/exploratory-universe-20261222-v3/inputs'/f'{symbol}.json.gz').read_bytes()))
        observations={};boundaries=set()
        for ep in data['episodes']:
            bundle,actions=prepare_episode(ep);gates=eligibility([r.session for r in bundle.market],benchmark)
            days=ObservedSessions([r.session for r in bundle.market]);events=defaultdict(list)
            for event in ep['events']:events[event['effective_on']].append(event)
            for i,raw in enumerate(ep['rows']):
                observations[raw['session']]=dict(session=raw['session'],episode_id=ep['episode_id'],index=i,dates=days,values=raw['native_values'],action=actions[i] if bundle.decision_allowed[i] else None,
                    gate=gates[raw['session']],events=events[raw['session']],prior_values=ep['rows'][i-1]['native_values'] if i else None,source_sha256=raw['source_sha256'])
        for barrier in data.get('barriers',[]):
            day=barrier.get('effective_observed_session') or barrier['session']
            if START<=day<=END:boundaries.add(day)
        credit_days=ObservedSessions(sorted(observations))
        for credit_i,credit_day in enumerate(credit_days):observations[credit_day].update(credit_dates=credit_days,credit_index=credit_i)
        instruments[symbol]=dict(observations=observations,boundaries=boundaries,training_pf=row['development_individual_stock_profit_factor'],metadata={k:v for k,v in data.items() if k!='episodes'})
    return instruments

def _priority(symbols,instruments,priority):
    if priority not in PRIORITIES:raise ValueError('Unsupported frozen priority')
    if priority=='ALPHABETICAL':return sorted(symbols)
    if priority=='REVERSE_ALPHABETICAL':return sorted(symbols,reverse=True)
    def key(symbol):
        v=instruments[symbol]['training_pf'];return (-D('Infinity') if v=='INF' else -D(v),symbol)
    return sorted(symbols,key=key)

def simulate_instruments(instruments,arm,scenario,branch,priority,*,start=START,end=END):
    """Shared execution core; accepts explicit synthetic inputs for fixtures."""
    if arm not in ('control','filtered') or branch not in ('STOP_FIRST','TARGET_FIRST'):raise ValueError('Supported comparison arm and branch required')
    s=next((x for x in SCENARIOS if x['id']==scenario),None) if isinstance(scenario,str) else scenario
    if s not in SCENARIOS:raise ValueError('Frozen cost scenario required')
    ordered=_priority(instruments,instruments,priority)
    days=sorted({day for v in instruments.values() for day in set(v['observations'])|set(v.get('boundaries',())) if start<=day<=end})
    if not days:raise ValueError('No evaluation dates')
    with localcontext(context()):
        cash=spendable=D(SPEC['initial_cash']);positions={};claims=[];fills=[];trades=[];marks=[];rejections=[];locks=[];events=[];ambiguous=[]
        last_marks={};last_dates={};states={symbol:dict(exit_intent=False,pending_stop=False) for symbol in instruments}
        def reject(symbol,day,reason,**extra):rejections.append(dict(symbol=symbol,session=day,reason=reason,**extra))
        def freeze(symbol,day,reason):
            p=positions.get(symbol)
            if p and not p.get('frozen'):
                p['frozen']=True;p['freeze_session']=day;p['freeze_reason']=reason;p['frozen_close']=last_marks[symbol]
                locks.append(dict(symbol=symbol,session=day,reason=reason,entry_session=p['entry']['session'],quantity=p['quantity'],last_mark_session=last_dates[symbol],last_validated_close=last_marks[symbol],carried_mark=p['quantity']*last_marks[symbol],cash_released=D(0),not_an_economic_value_bound=True))
        def sell(symbol,row,quote,price,reason,factor):
            nonlocal cash,spendable
            p=positions[symbol];q=p['quantity'];entry=p['entry'];prior=row['prior_values']
            cap=capacity_proxy(D(prior['volume'])*factor) if prior else 0
            if q>cap:
                reject(symbol,row['session'],'EXIT_PRIOR_VOLUME_PROXY_CAP',requested=q,cap=cap)
                if 'stop' in reason.lower():states[symbol]['pending_stop']=True
                return False
            fee=stress_cost((),row['session'],q,price,s);gross=q*price;proceeds=gross-fee['total']
            if proceeds<0:raise ValueError('Negative sale proceeds')
            cash+=proceeds;due=credit_record(row.get('credit_dates',row['dates']),row.get('credit_index',row['index']),s)
            claims.append(dict(symbol=symbol,amount=proceeds,due_session=due['due_session'],released=False,origin_session=row['session'],episode_id=row['episode_id']))
            fill=dict(symbol=symbol,session=row['session'],index=row['index'],episode_id=row['episode_id'],side='sell',quantity=q,raw_quote=quote,price=price,costs=fee,reason=reason,credit=due,branch=branch)
            fills.append(fill);pnl=gross-p['entry_notional']-entry['costs']['total']-fee['total']
            trades.append(dict(symbol=symbol,entry=entry,exit=fill,entry_notional=p['entry_notional'],gross_pnl=gross-p['entry_notional'],net_pnl=pnl,net_return=pnl/(p['entry_notional']+entry['costs']['total']),model_costs=entry['costs']['total']+fee['total'],holding_observations=row['index']-entry['index'],holding_calendar_days=(date.fromisoformat(row['session'])-date.fromisoformat(entry['session'])).days,same_day_exit=row['index']==entry['index'],bonus_events=p['bonuses']))
            del positions[symbol];states[symbol]=dict(exit_intent=False,pending_stop=False);return True
        for day in days:
            for claim in claims:
                if not claim['released'] and claim['due_session'] is not None and claim['due_session']<=day:spendable+=claim['amount'];claim['released']=True
            available={symbol:v['observations'][day] for symbol,v in instruments.items() if day in v['observations']};factors={};exited=set()
            # Boundary information is used on its date only. No future-date
            # liquidation, cash reset, or price carry across an unresolved claim.
            for symbol,v in instruments.items():
                if day in v.get('boundaries',()):freeze(symbol,day,'UNSUPPORTED_SOURCE_BOUNDARY')
                row=available.get(symbol)
                if row and symbol in positions and positions[symbol]['episode_id']!=row['episode_id']:freeze(symbol,day,'EPISODE_TRANSITION')
            # Apply same explicit integer unit actions before opening fills.
            for symbol,row in available.items():
                factor=1
                for event in row.get('events',()):
                    factor*=event['multiplier'];p=positions.get(symbol)
                    if p and not p.get('frozen'):
                        p['quantity']*=event['multiplier'];p['entry_basis']/=event['multiplier'];p['stop'],p['target']=levels(p['entry_basis']);p['bonuses'].append(event['event_id'])
                    events.append(dict(symbol=symbol,session=day,event_id=event['event_id'],factor=event['multiplier'],applied_to_active_position=bool(p and not p.get('frozen'))))
                factors[symbol]=factor
                if row['action']=='EXIT' and symbol in positions and not positions[symbol].get('frozen'):states[symbol]['exit_intent']=True
            # All opening exits occur before new openings. Proceeds remain
            # unavailable until the declared delayed cash-credit date.
            for symbol in ordered:
                row=available.get(symbol);p=positions.get(symbol)
                if not row or not p or p.get('frozen'):continue
                op=D(row['values']['open']);state=states[symbol]
                if state['pending_stop']:ok=sell(symbol,row,op,modeled_price(op,'sell',s),'pending_stop_market',factors[symbol])
                elif op<=p['stop']:ok=sell(symbol,row,op,modeled_price(op,'sell',s),'opening_gap_stop',factors[symbol])
                elif op>=p['target']:ok=sell(symbol,row,op,p['target'],'opening_gap_target_limit',factors[symbol])
                elif state['exit_intent']:ok=sell(symbol,row,op,modeled_price(op,'sell',s),'SMA_sticky_exit',factors[symbol])
                else:ok=False
                if ok:exited.add(symbol)
            # Simultaneous candidates use frozen PRIOR training PF; no current
            # or future result determines priority.
            for symbol in ordered:
                row=available.get(symbol)
                if not row or row['action']!='BUY' or symbol in positions or symbol in exited:continue
                gate=row['gate'];allowed=gate['state']!='UNKNOWN' if arm=='control' else gate['state']=='BULLISH'
                if not allowed:reject(symbol,day,'REGIME_UNKNOWN' if gate['state']=='UNKNOWN' else 'REGIME_NOT_BULLISH');continue
                if not gate.get('source_session') or gate['source_session']>=day:raise ValueError('Noncausal regime input')
                prior=row['prior_values']
                if not prior:raise ValueError('BUY without prior quote')
                q=requested_quantity(D(prior['close']),factors[symbol],s);op=D(row['values']['open']);price=modeled_price(op,'buy',s);notional=q*price;cap=capacity_proxy(D(prior['volume'])*factors[symbol])
                if q<=0:reject(symbol,day,'ALLOCATION_BELOW_ONE_SHARE');continue
                if q>cap:reject(symbol,day,'ENTRY_PRIOR_VOLUME_PROXY_CAP',requested=q,cap=cap);continue
                if notional>D(SPEC['allocation_notional']):reject(symbol,day,'OPENING_GAP_ALLOCATION_CAP',requested=q,fill_notional=notional);continue
                fee=stress_cost((),day,q,price,s);outlay=notional+fee['total'];stop,target=levels(price)
                if len(positions)>=MAX_POSITIONS:reject(symbol,day,'MAX_SHARED_POSITIONS');continue
                if outlay>spendable:reject(symbol,day,'INSUFFICIENT_SHARED_SPENDABLE_CASH',required=outlay,spendable=spendable);continue
                if not stop<op<target:reject(symbol,day,'OPEN_QUOTE_OUTSIDE_POSTFILL_BRACKET');continue
                cash-=outlay;spendable-=outlay
                entry=dict(symbol=symbol,session=day,index=row['index'],episode_id=row['episode_id'],side='buy',quantity=q,raw_quote=op,price=price,costs=fee,signal_source_session=row['dates'][row['index']-1],sizing_reference_close=D(prior['close']),today_bonus_factor=factors[symbol],stop=stop,target=target,regime_source_session=gate.get('source_session'),regime_state=gate['state'],immediate_sellability_hypothesis=True)
                fills.append(entry);positions[symbol]=dict(quantity=q,entry=entry,entry_notional=notional,entry_basis=price,stop=stop,target=target,bonuses=[],episode_id=row['episode_id'],frozen=False)
            # Intraday fills occur after every opening decision: no use of a
            # later intraday target to finance another symbol's earlier open.
            for symbol in ordered:
                row=available.get(symbol);p=positions.get(symbol)
                if not row or not p or p.get('frozen') or states[symbol]['pending_stop']:continue
                lo=D(row['values']['low']);hi=D(row['values']['high']);hit_stop=lo<=p['stop'];hit_target=hi>=p['target']
                if hit_stop and hit_target:ambiguous.append(dict(symbol=symbol,session=day))
                if hit_stop and (not hit_target or branch=='STOP_FIRST'):sell(symbol,row,p['stop'],modeled_price(p['stop'],'sell',s),'intraday_stop',factors[symbol])
                elif hit_target:
                    ok=sell(symbol,row,p['target'],p['target'],'intraday_target_limit',factors[symbol])
                    if not ok and hit_stop:states[symbol]['pending_stop']=True
            for symbol,row in available.items():
                if symbol not in positions or not positions[symbol].get('frozen'):last_marks[symbol]=D(row['values']['close']);last_dates[symbol]=day
            if not D(0)<=spendable<=cash:raise ValueError('Shared cash invariant failed')
            if len(positions)>MAX_POSITIONS:raise ValueError('Slot invariant failed')
            active_value=frozen_value=D(0);stale=[]
            for symbol,p in positions.items():
                if p.get('frozen'):frozen_value+=p['quantity']*p['frozen_close']
                else:
                    active_value+=p['quantity']*last_marks[symbol]
                    if last_dates[symbol]!=day:stale.append(symbol)
            marks.append(dict(session=day,cash=cash,spendable=spendable,pending_cash=cash-spendable,active_mark=active_value,locked_claim_mark=frozen_value,liquid_equity_mark=cash+active_value,equity=cash+active_value+frozen_value,active_positions=sum(not p.get('frozen') for p in positions.values()),locked_claims=sum(bool(p.get('frozen')) for p in positions.values()),occupied_slots=len(positions),stale_active_mark_symbols=stale,position_marks={symbol:dict(quantity=p['quantity'],frozen=bool(p.get('frozen')),close=p['frozen_close'] if p.get('frozen') else last_marks[symbol],mark_session=last_dates[symbol]) for symbol,p in positions.items()}))
        per_stock=[]
        for symbol in ordered:
            own=[t for t in trades if t['symbol']==symbol];stats=trade_stats(own);p=positions.get(symbol);ownfees=sum((f['costs']['total'] for f in fills if f['symbol']==symbol),D(0))
            per_stock.append(dict(symbol=symbol,arm=arm,scenario=s['id'],branch=branch,priority=priority,training_pf=instruments[symbol]['training_pf'],**stats,model_costs=str(ownfees),rejections=dict(Counter(r['reason'] for r in rejections if r['symbol']==symbol)),ending_units=p['quantity'] if p else 0,ending_claim_locked=bool(p and p.get('frozen')),ending_position_mark=str(p['quantity']*(p['frozen_close'] if p.get('frozen') else last_marks[symbol])) if p else '0'))
        peak=D(SPEC['initial_cash']);mdd=D(0)
        for mark in marks:peak=max(peak,mark['equity']);mdd=max(mdd,(peak-mark['equity'])/peak)
        output=dict(schema='SHARED_CAPITAL_OPERATIONAL_STRESS_V1',arm=arm,scenario=s,branch=branch,priority=priority,selection_frozen_before=start,selected_symbols=sorted(instruments),initial_cash=SPEC['initial_cash'],allocation_notional=SPEC['allocation_notional'],max_positions=MAX_POSITIONS,evaluation=[start,end],fills=fills,trades=trades,marks=marks,rejections=rejections,events=events,ambiguous_sessions=ambiguous,locked_claims=locks,ending_positions=positions,pending_cash_claims=[c for c in claims if not c['released']],cash_release_history=claims,stock_metrics=per_stock,ending_equity=marks[-1]['equity'],ending_liquid_equity_mark=marks[-1]['liquid_equity_mark'],ending_locked_claim_mark=marks[-1]['locked_claim_mark'],account_change=marks[-1]['equity']-D(SPEC['initial_cash']),max_drawdown_pct=mdd*100,closed_trades=len(trades),forced_liquidation=False,capital_reset=False,cash_credit_clock='CONCATENATED_RETAINED_STOCK_OBSERVATIONS_ACROSS_EPISODES_MODEL_ASSUMPTION',conservative_boundary_lock_is_not_economic_value_bound=True,statistical_edge_established=False,strict_historical_execution_certified=False)
        # Independent replay of every shared cash movement.
        replay=D(SPEC['initial_cash'])
        for f in fills:replay+=f['quantity']*f['price']-f['costs']['total'] if f['side']=='sell' else -f['quantity']*f['price']-f['costs']['total']
        if replay!=cash:raise ValueError('Independent shared cash replay failed')
        for t in trades:
            if t['exit']['quantity']*t['exit']['price']-t['entry_notional']-t['model_costs']!=t['net_pnl']:raise ValueError('Independent shared trade replay failed')
        output['accounting_check']='PASS'
        return serial(output)

def simulate_portfolio(root,arm,scenario,branch,priority):
    return simulate_instruments(load_inputs(root,arm),arm,scenario,branch,priority)
