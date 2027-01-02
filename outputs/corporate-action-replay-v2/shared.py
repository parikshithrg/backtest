"""Isolated cash-policy/optional fee-inclusive-cap adapter; old core preserved."""
from zerodha_cash_policy import capped_quantity
from collections import Counter,defaultdict
from datetime import date
from decimal import Decimal as D,localcontext
from backtests.baseline_brackets_v2 import serial
from backtests.execution_scenarios import SCENARIOS,modeled_price,capacity_proxy,credit_record,ObservedSessions
from backtests.execution_terms import context
from backtests.exploratory_costs import stress_cost
from backtests.individual_pf import trade_stats
from backtests.backtest_runtime import RuntimeRules
from backtests.zerodha_delivery_costs import fill_fee

def run(instruments,arm,scenario,branch,priority,*,journal,config,cost_profile=None,funding_calendar=None,allocation_mode="NOTIONAL_25K"):
    if funding_calendar is None or cost_profile is None:raise ValueError("Explicit calendar and verified fees required")
    if allocation_mode not in ("NOTIONAL_25K","ALL_IN_25K"):raise ValueError("Explicit capital case required")
    rules=RuntimeRules(config);SPEC=rules.spec;levels=rules.levels;requested_quantity=rules.requested_quantity;MAX_POSITIONS=config["max_positions"];start=config["start"];end=config["end"]
    """Shared execution core; accepts explicit synthetic inputs for fixtures."""
    if arm not in ('control','filtered') or branch not in ('STOP_FIRST','TARGET_FIRST'):raise ValueError('Supported comparison arm and branch required')
    s=next((x for x in SCENARIOS if x['id']==scenario),None) if isinstance(scenario,str) else scenario
    if s not in SCENARIOS:raise ValueError('Frozen cost scenario required')
    ordered=sorted(instruments,reverse=priority=='SYMBOL_DESC')
    if priority not in ('SYMBOL_ASC','SYMBOL_DESC'):raise ValueError('Supported priority required')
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
            if not journal.allow_sale(positions[symbol],symbol,row['session']):
                if 'stop' in reason:states[symbol]['pending_stop']=True
                return False
            p=positions[symbol];q=p['quantity'];entry=p['entry'];prior=row['prior_values']
            cap=capacity_proxy(D(prior['volume'])*factor) if prior else 0
            if q>cap:
                reject(symbol,row['session'],'EXIT_PRIOR_VOLUME_PROXY_CAP',requested=q,cap=cap)
                if 'stop' in reason.lower():states[symbol]['pending_stop']=True
                return False
            if cost_profile is None:fee=stress_cost((),row['session'],q,price,s)
            else:
                same_day=entry['session']==row['session']
                fee=fill_fee('sell',q,price,intraday=same_day)
                if same_day:
                    actual_buy_fee=fill_fee('buy',entry['quantity'],entry['price'],intraday=True)
                    adjustment=entry['costs']['total']-actual_buy_fee['total']
                    if spendable+adjustment<0:raise ValueError('Unsupported same-day shared fee funding deficit; no borrowing')
                    cash+=adjustment;spendable+=adjustment
                    entry['provisional_delivery_costs']=entry['costs'];entry['costs']=actual_buy_fee
                    entry['same_day_fee_reclassification_on']=row['session'];entry['same_day_fee_cash_adjustment']=adjustment
            gross=q*price;proceeds=gross-fee['total']
            if proceeds<0:raise ValueError('Negative sale proceeds')
            cash+=proceeds;due=funding_calendar.sale_credit(entry['session'],row['session'],p['entry_notional'],entry['costs']['total'],gross,fee['total'])
            spendable+=due['immediate_reuse']
            if due['deferred_reuse']:
                claims.append(dict(symbol=symbol,amount=due['deferred_reuse'],due_session=due['due_session'],released=False,origin_session=row['session'],episode_id=row['episode_id'],credit_category=due['category']))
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
            for symbol,p in positions.items():
                row=available.get(symbol,{})
                journal.before(symbol,day,p,__import__('math').prod(e['multiplier'] for e in row.get('events',())))
                if p.get('blocked'):freeze(symbol,day,p['blocked'])
            released=journal.release(day);cash+=released;spendable+=released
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
            # Opening sales credit only broker-guided immediately reusable funds.
            # Deferred profits/T1/holiday claims use the common settlement calendar.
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
            # Simultaneous candidates retain the same frozen symbol ordering.
            for symbol in ordered:
                row=available.get(symbol)
                if not row or row['action']!='BUY' or symbol in positions or symbol in exited:continue
                gate=row['gate'];allowed=(config['regime']=='NONE' or (gate['state']!='UNKNOWN' if config['regime']=='MATCHED_COVERAGE' else gate['state']=='BULLISH'))
                if not allowed:reject(symbol,day,'REGIME_UNKNOWN' if gate['state']=='UNKNOWN' else 'REGIME_NOT_BULLISH');continue
                if config['regime']!='NONE' and (not gate.get('source_session') or gate['source_session']>=day):raise ValueError('Noncausal regime input')
                prior=row['prior_values']
                if not prior:raise ValueError('BUY without prior quote')
                q=requested_quantity(D(prior['close']),factors[symbol],s);op=D(row['values']['open']);price=modeled_price(op,'buy',s);notional=q*price;cap=capacity_proxy(D(prior['volume'])*factors[symbol])
                if q<=0:reject(symbol,day,'ALLOCATION_BELOW_ONE_SHARE');continue
                if q>cap:reject(symbol,day,'ENTRY_PRIOR_VOLUME_PROXY_CAP',requested=q,cap=cap);continue
                if notional>D(SPEC['allocation_notional']):reject(symbol,day,'OPENING_GAP_ALLOCATION_CAP',requested=q,fill_notional=notional);continue
                if allocation_mode=='ALL_IN_25K':
                    q=capped_quantity(q,price,SPEC['allocation_notional'],fill_fee)
                    if q<=0:reject(symbol,day,'ALLOCATION_BELOW_ONE_SHARE_INCLUDING_FEES');continue
                    notional=q*price
                fee=stress_cost((),day,q,price,s) if cost_profile is None else fill_fee('buy',q,price);outlay=notional+fee['total'];stop,target=levels(price)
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
            marks.append(dict(session=day,receivable=journal.balance,conditional_equity=cash+active_value+frozen_value+journal.balance,cash=cash,spendable=spendable,pending_cash=cash-spendable,active_mark=active_value,locked_claim_mark=frozen_value,liquid_equity_mark=cash+active_value,equity=cash+active_value+frozen_value,active_positions=sum(not p.get('frozen') for p in positions.values()),locked_claims=sum(bool(p.get('frozen')) for p in positions.values()),occupied_slots=len(positions),stale_active_mark_symbols=stale,position_marks={symbol:dict(quantity=p['quantity'],frozen=bool(p.get('frozen')),close=p['frozen_close'] if p.get('frozen') else last_marks[symbol],mark_session=last_dates[symbol]) for symbol,p in positions.items()}))
        per_stock=[]
        for symbol in ordered:
            own=[t for t in trades if t['symbol']==symbol];stats=trade_stats(own);p=positions.get(symbol);ownfees=sum((f['costs']['total'] for f in fills if f['symbol']==symbol),D(0))
            per_stock.append(dict(symbol=symbol,arm=arm,scenario=s['id'],branch=branch,priority=priority,training_pf=instruments[symbol]['training_pf'],**stats,model_costs=str(ownfees),rejections=dict(Counter(r['reason'] for r in rejections if r['symbol']==symbol)),ending_units=p['quantity'] if p else 0,ending_claim_locked=bool(p and p.get('frozen')),ending_position_mark=str(p['quantity']*(p['frozen_close'] if p.get('frozen') else last_marks[symbol])) if p else '0'))
        peak=D(SPEC['initial_cash']);mdd=D(0)
        for mark in marks:peak=max(peak,mark['equity']);mdd=max(mdd,(peak-mark['equity'])/peak)
        output=dict(schema='SHARED_CAPITAL_OPERATIONAL_STRESS_V1',arm=arm,scenario=s,branch=branch,priority=priority,selection_frozen_before=start,selected_symbols=sorted(instruments),initial_cash=SPEC['initial_cash'],allocation_notional=SPEC['allocation_notional'],max_positions=MAX_POSITIONS,evaluation=[start,end],fills=fills,trades=trades,marks=marks,rejections=rejections,events=events,ambiguous_sessions=ambiguous,locked_claims=locks,ending_positions=positions,pending_cash_claims=[c for c in claims if not c['released']],cash_release_history=claims,stock_metrics=per_stock,ending_equity=marks[-1]['equity'],ending_liquid_equity_mark=marks[-1]['liquid_equity_mark'],ending_locked_claim_mark=marks[-1]['locked_claim_mark'],account_change=marks[-1]['equity']-D(SPEC['initial_cash']),max_drawdown_pct=mdd*100,closed_trades=len(trades),forced_liquidation=False,capital_reset=False,cash_credit_clock='ZERODHA_GUIDED_EFFECTIVE_DATED_REUSE_SAME_BOTH_COSTS',allocation_mode=allocation_mode,conservative_boundary_lock_is_not_economic_value_bound=True,statistical_edge_established=False,strict_historical_execution_certified=False)
        # Independent replay of every shared cash movement.
        replay=D(SPEC['initial_cash'])+journal.paid
        for f in fills:replay+=f['quantity']*f['price']-f['costs']['total'] if f['side']=='sell' else -f['quantity']*f['price']-f['costs']['total']
        if replay!=cash:raise ValueError('Independent shared cash replay failed')
        for t in trades:
            if t['exit']['quantity']*t['exit']['price']-t['entry_notional']-t['model_costs']!=t['net_pnl']:raise ValueError('Independent shared trade replay failed')
        output['accounting_check']='PASS'
        return serial(output)
