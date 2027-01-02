"""Isolated fee-only adapter of sealed product_independent; original untouched.
Default cost_profile=None preserves the legacy function result exactly.
"""
from decimal import Decimal as D

from backtests.exploratory_costs import stress_cost
from backtests.zerodha_delivery_costs import fill_fee
from backtests.execution_scenarios import ObservedSessions,modeled_price,capacity_proxy,credit_record

def run(bundle,native,s,branch,low_case,overrides,actions,*,journal,symbol,rules,cost_profile=None):
 SPEC=rules.spec;levels=rules.levels;requested_quantity=rules.requested_quantity
 dates=ObservedSessions([b.session for b in bundle.market]);cash=spendable=D(SPEC['initial_cash']);position=None;cash_claims=[];fills=[];trades=[];marks=[];decisions=[];event_log=[];ambiguous=[];exit_intent=False;pending_stop=False
 def reject(i,reason,**extra):decisions.append(dict(session=dates[i],reason=reason,**extra))
 def sell(i,quote,price,reason):
  nonlocal cash,spendable,position,exit_intent,pending_stop
  if not journal.allow_sale(position,symbol,dates[i]):
   if 'stop' in reason:pending_stop=True
   return False
  q=position['quantity'];entry=position['entry']
  cap=capacity_proxy(D(native[i-1]['native_values']['volume'])*today_factor) if i else 0
  if q>cap:
   reject(i,'EXIT_PRIOR_VOLUME_PROXY_CAP',requested=q,cap=cap)
   if 'stop' in reason.lower():pending_stop=True
   return False
  if cost_profile is None:fees=stress_cost(bundle.terms,dates[i],q,price,s)
  else:
   same_day=entry['session']==dates[i]
   fees=fill_fee('sell',q,price,intraday=same_day)
   if same_day:
    actual_buy_fee=fill_fee('buy',entry['quantity'],entry['price'],intraday=True)
    adjustment=entry['costs']['total']-actual_buy_fee['total']
    if spendable+adjustment<0:raise ValueError('Unsupported same-day fee funding deficit; no borrowing')
    cash+=adjustment;spendable+=adjustment
    entry['provisional_delivery_costs']=entry['costs'];entry['costs']=actual_buy_fee
    entry['same_day_fee_reclassification_on']=dates[i];entry['same_day_fee_cash_adjustment']=adjustment
  gross_proceeds=q*price;proceeds=gross_proceeds-fees['total']
  if proceeds<0:raise ValueError('Negative modeled sale proceeds')
  cash+=proceeds;due=credit_record(dates,i,s);cash_claims.append(dict(amount=proceeds,due_index=due['due_source_observed_index'],due_session=due['due_session'],released=False))
  fill=dict(session=dates[i],index=i,side='sell',quantity=q,raw_quote=quote,price=price,costs=fees,reason=reason,signal_source_session=dates[i-1] if i else None,branch=branch,low_case=low_case,credit=due,data_origin=bundle.dataset_origin)
  fills.append(fill);gross=gross_proceeds-position['entry_notional'];net=gross-entry['costs']['total']-fees['total']
  trades.append(dict(entry=entry,exit=fill,gross_pnl=gross,net_pnl=net,model_costs=entry['costs']['total']+fees['total'],entry_notional=position['entry_notional'],net_return=net/(position['entry_notional']+entry['costs']['total']),holding_observations=i-entry['index'],holding_calendar_days=(__import__('datetime').date.fromisoformat(dates[i])-__import__('datetime').date.fromisoformat(entry['session'])).days,same_day_exit=i==entry['index'],bonus_events=position['bonuses']))
  position=None;exit_intent=False;pending_stop=False;return True
 for i,bar in enumerate(bundle.market):
  for claim in cash_claims:
   if not claim['released'] and claim['due_index']<=i:spendable+=claim['amount'];claim['released']=True
  journal.before(symbol,bar.session,position,__import__('math').prod(e['multiplier'] for e in bundle.events if e['effective_on']==bar.session))
  released=journal.release(bar.session);cash+=released;spendable+=released
  today_factor=1
  for event in bundle.events:
   if event['effective_on']==bar.session:
    today_factor*=event['multiplier']
    if position:
     position['quantity']*=event['multiplier'];position['entry_basis']/=event['multiplier'];position['stop'],position['target']=levels(position['entry_basis']);position['bonuses'].append(event['event_id'])
    event_log.append(dict(session=bar.session,event_id=event['event_id'],factor=event['multiplier'],position_units_after=position['quantity'] if position else 0,immediate_bonus_sellability_hypothesis=False))
  vals=native[i]['native_values'];op,hi,lo,cl=[D(vals[k]) for k in ['open','high','low','close']]
  if bar.session in overrides:lo=D(overrides[bar.session])
  if not 0<lo<=min(op,cl)<=max(op,cl)<=hi:raise ValueError('Invalid OHLC scenario')
  if op!=bar.open or cl!=bar.close:raise ValueError('Native execution source mismatch')
  allowed=bundle.decision_allowed[i];action=actions[i] if allowed else None
  if action=='EXIT' and position:exit_intent=True
  exited=False
  if position and i:
   if pending_stop:exited=sell(i,op,modeled_price(op,'sell',s),'pending_stop_market')
   elif op<=position['stop']:exited=sell(i,op,modeled_price(op,'sell',s),'opening_gap_stop')
   elif op>=position['target']:exited=sell(i,op,position['target'],'opening_gap_target_limit')
   elif exit_intent and allowed:exited=sell(i,op,modeled_price(op,'sell',s),'SMA_sticky_exit')
  if allowed and action=='BUY' and not position and not exited:
   q=requested_quantity(bundle.market[i-1].close,today_factor,s);price=modeled_price(op,'buy',s);notional=q*price
   cap=capacity_proxy(D(native[i-1]['native_values']['volume'])*today_factor)
   if q<=0:reject(i,'ALLOCATION_BELOW_ONE_SHARE')
   elif q>cap:reject(i,'ENTRY_PRIOR_VOLUME_PROXY_CAP',requested=q,cap=cap)
   elif notional>D(SPEC['allocation_notional']):reject(i,'OPENING_GAP_ALLOCATION_CAP',requested=q,fill_notional=notional)
   else:
    fees=stress_cost(bundle.terms,bar.session,q,price,s) if cost_profile is None else fill_fee('buy',q,price);outlay=notional+fees['total'];stop,target=levels(price)
    if outlay>spendable:reject(i,'INSUFFICIENT_SPENDABLE_CASH',required=outlay,spendable=spendable)
    elif not stop<op<target:reject(i,'OPEN_QUOTE_OUTSIDE_POSTFILL_BRACKET')
    else:
     cash-=outlay;spendable-=outlay
     entry=dict(session=bar.session,index=i,side='buy',quantity=q,raw_quote=op,price=price,costs=fees,signal_source_session=dates[i-1],sizing_reference_close=bundle.market[i-1].close,today_bonus_factor=today_factor,stop=stop,target=target,immediate_sellability_hypothesis=True,data_origin=bundle.dataset_origin)
     fills.append(entry);position=dict(quantity=q,entry=entry,entry_notional=notional,entry_basis=price,stop=stop,target=target,bonuses=[])
  if position and not pending_stop:
   hit_stop=lo<=position['stop'];hit_target=hi>=position['target']
   if hit_stop and hit_target:ambiguous.append(bar.session)
   if hit_stop and (not hit_target or branch=='STOP_FIRST'):exited=sell(i,position['stop'],modeled_price(position['stop'],'sell',s),'intraday_stop') or exited
   elif hit_target:
    target_filled=sell(i,position['target'],position['target'],'intraday_target_limit');exited=target_filled or exited
    if not target_filled and hit_stop:pending_stop=True
  if not D(0)<=spendable<=cash:raise ValueError('Modeled cash invariant failed')
  units=position['quantity'] if position else 0
  marks.append(dict(session=bar.session,cash=cash,spendable=spendable,units=units,receivable=journal.balance,raw_close=cl,equity=cash+units*cl,pending_cash=cash-spendable))
 result=dict(scenario=dict(s),branch=branch,low_case=low_case,fills=fills,trades=trades,marks=marks,decisions=decisions,events=event_log,ambiguous_sessions=ambiguous,ending_position=position,pending_cash_claims=[c for c in cash_claims if not c['released']],cash_release_history=cash_claims,forced_liquidation=False,strict_historical_costs_and_execution_certified=False)

 if cost_profile is not None:result.update(cost_profile='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1',legacy_reserve_ignored=True,historical_fee_reconstruction=False)
 return result
