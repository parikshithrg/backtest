"""Versioned conditional SMA bracket experiment, distinct from v1 admission."""
from pathlib import Path
from decimal import Decimal as D,localcontext,ROUND_CEILING,ROUND_FLOOR,ROUND_HALF_UP
from fractions import Fraction
import hashlib,json
from .data_store import encoded
from .baseline_admission import resolve_release,crossover
from .execution_scenarios import SCENARIOS,modeled_price,capacity_proxy,credit_record,ObservedSessions
from .execution_terms import context
from .historical_execution_terms import lookup_reference_term

SPEC=dict(schema='SMA20_50_ALLOCATION_BRACKETS_V2',trial_id='RELIANCE_SMA20_50_25K_SL5_TP10_V2',initial_cash='100000',allocation_notional='25000',fast=20,slow=50,warmup=51,
 stop_fraction='.05',target_fraction='.10',sellability='IMMEDIATE_ECONOMIC_UNITS_HYPOTHESIS_USER_CONFIRMED',quantity='PRIOR_CLOSE_ADVERSE_QUOTE_BONUS_BASIS',fees_outside_allocation=True,
 opening_gap_over_budget='REJECT_NO_RESIZE',intraday_exits=True,bonus_levels_adjusted=True,slippage_and_cash_delays='UNCHANGED_THREE_SCENARIOS',
 fee_model='DELIVERY_REFERENCE_TAX_EQUIVALENT_RESERVE_PLUS_RESIDUAL_NOT_ACTUAL_INTRADAY_FEES',primary_path='CENTRAL_STOP_FIRST_NATIVE',all_12_paths_required=True,optimization=False,cash_dividends=False,force_end_liquidation=False)
LOW_CASES={'NATIVE':'1412.00','ALTERNATE':'1489.10'}
BRANCHES=('STOP_FIRST','TARGET_FIRST')

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def serial(v):
 if isinstance(v,D):return str(v)
 if isinstance(v,dict):return {k:serial(x) for k,x in v.items()}
 if isinstance(v,(tuple,list)):return [serial(x) for x in v]
 return v

def levels(entry):
 with localcontext(context()):
  entry=D(entry);tick=D('.05')
  stop=(entry*(1-D(SPEC['stop_fraction']))/tick).to_integral_value(rounding=ROUND_CEILING)*tick
  target=(entry*(1+D(SPEC['target_fraction']))/tick).to_integral_value(rounding=ROUND_CEILING)*tick
  if not 0<stop<entry<target:raise ValueError('Tick-valid bracket required')
  return stop,target

def stress_cost(terms,session,quantity,price,s):
 with localcontext(context()):
  if type(quantity) is not int or quantity<=0 or D(price)<=0:raise ValueError('Positive whole fill required')
  ref=lookup_reference_term(terms,kind='COST_COMPONENT',on=session,scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY',component='STT')
  if ref['term'] is None:raise ValueError('Tax-equivalent reference anchor missing')
  notional=D(price)*quantity
  tax=(notional*D(ref['term']['rate_fraction'])).quantize(D('.01'),rounding=ROUND_HALF_UP)
  reserve=(notional*D(s['reserve'])).quantize(D('.01'),rounding=ROUND_HALF_UP)
  return dict(tax_equivalent_model_reserve=tax,residual_model_reserve=reserve,total=tax+reserve,reference_term_id=ref['term']['id'],actual_intraday_or_delivery_costs_certified=False,zero_brokerage_assumed=False)

def requested_quantity(previous_close,today_bonus_factor,s):
 with localcontext(context()):
  reference=D(previous_close)/D(today_bonus_factor)
  return int((D(SPEC['allocation_notional'])/modeled_price(reference,'buy',s)).to_integral_value(rounding=ROUND_FLOOR))

def _simulate(bundle,native,s,branch,low_case,*,override_session='2017-07-10',override_low=None):
 if branch not in BRANCHES or low_case not in LOW_CASES:raise ValueError('Complete declared path required')
 if any(D(row['native_values']['volume'])<=0 for row in native):raise ValueError('Zero-volume execution dataset not admitted; no bar deletion')
 with localcontext(context()):return _simulate_impl(bundle,native,s,branch,low_case,override_session,override_low)

def _simulate_impl(bundle,native,s,branch,low_case,override_session,override_low):
 dates=ObservedSessions([b.session for b in bundle.market]);cash=spendable=D(SPEC['initial_cash']);position=None;cash_claims=[];fills=[];trades=[];marks=[];decisions=[];event_log=[];ambiguous=[];exit_intent=False;pending_stop=False
 def reject(i,reason,**extra):decisions.append(dict(session=dates[i],reason=reason,**extra))
 def sell(i,quote,price,reason):
  nonlocal cash,spendable,position,exit_intent,pending_stop
  q=position['quantity'];entry=position['entry']
  cap=capacity_proxy(D(native[i-1]['native_values']['volume'])*today_factor) if i else 0
  if q>cap:
   reject(i,'EXIT_PRIOR_VOLUME_PROXY_CAP',requested=q,cap=cap)
   if 'stop' in reason.lower():pending_stop=True
   return False
  fees=stress_cost(bundle.terms,dates[i],q,price,s);gross_proceeds=q*price;proceeds=gross_proceeds-fees['total']
  if proceeds<0:raise ValueError('Negative modeled sale proceeds')
  cash+=proceeds;due=credit_record(dates,i,s);cash_claims.append(dict(amount=proceeds,due_index=due['due_source_observed_index'],due_session=due['due_session'],released=False))
  fill=dict(session=dates[i],index=i,side='sell',quantity=q,raw_quote=quote,price=price,costs=fees,reason=reason,signal_source_session=dates[i-1] if i else None,branch=branch,low_case=low_case,credit=due,data_origin=bundle.dataset_origin)
  fills.append(fill);gross=gross_proceeds-position['entry_notional'];net=gross-entry['costs']['total']-fees['total']
  trades.append(dict(entry=entry,exit=fill,gross_pnl=gross,net_pnl=net,model_costs=entry['costs']['total']+fees['total'],entry_notional=position['entry_notional'],net_return=net/(position['entry_notional']+entry['costs']['total']),holding_observations=i-entry['index'],holding_calendar_days=(__import__('datetime').date.fromisoformat(dates[i])-__import__('datetime').date.fromisoformat(entry['session'])).days,same_day_exit=i==entry['index'],bonus_events=position['bonuses']))
  position=None;exit_intent=False;pending_stop=False;return True
 for i,bar in enumerate(bundle.market):
  for claim in cash_claims:
   if not claim['released'] and claim['due_index']<=i:spendable+=claim['amount'];claim['released']=True
  today_factor=1
  for event in bundle.events:
   if event['effective_on']==bar.session:
    today_factor*=2
    if position:
     position['quantity']*=2;position['entry_basis']/=2;position['stop'],position['target']=levels(position['entry_basis']);position['bonuses'].append(event['event_id'])
    event_log.append(dict(session=bar.session,event_id=event['event_id'],factor=2,position_units_after=position['quantity'] if position else 0,immediate_bonus_sellability_hypothesis=True))
  vals=native[i]['native_values'];op,hi,lo,cl=[D(vals[k]) for k in ['open','high','low','close']]
  if bar.session==override_session:lo=D(override_low if override_low is not None else LOW_CASES[low_case])
  if not 0<lo<=min(op,cl)<=max(op,cl)<=hi:raise ValueError('Invalid OHLC scenario')
  if op!=bar.open or cl!=bar.close:raise ValueError('Native execution source mismatch')
  allowed=bundle.decision_allowed[i];action=crossover(bundle.features[:i]) if allowed else None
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
    fees=stress_cost(bundle.terms,bar.session,q,price,s);outlay=notional+fees['total'];stop,target=levels(price)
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
  marks.append(dict(session=bar.session,cash=cash,spendable=spendable,units=units,raw_close=cl,equity=cash+units*cl,pending_cash=cash-spendable))
 return dict(scenario=dict(s),branch=branch,low_case=low_case,fills=fills,trades=trades,marks=marks,decisions=decisions,events=event_log,ambiguous_sessions=ambiguous,ending_position=position,pending_cash_claims=[c for c in cash_claims if not c['released']],cash_release_history=cash_claims,forced_liquidation=False,strict_historical_costs_and_execution_certified=False)

def run_baseline_v2(receipt_path,*,root):
 root=Path(root).resolve();load=lambda p:json.loads(p.read_text());receipt_path=(root/receipt_path).resolve() if not Path(receipt_path).is_absolute() else Path(receipt_path).resolve()
 if not receipt_path.is_relative_to(root):raise ValueError('Receipt outside project')
 receipt=load(receipt_path)
 if receipt['state']!='CONDITIONALLY_ADMITTED_BRACKET_BASELINE_V2' or receipt['spec']!=SPEC or receipt.get('live_orders_admitted') is not False:raise ValueError('New bracket scope admission required')
 roles=['source_v1_release','native_ohlc','known_issue','policy','guard_report','oracle_report','test_report','preregistration']
 if any(receipt.get(role) not in receipt['pins'] for role in roles):raise ValueError('Complete V2 data/audit/preregistration pins required')
 if 'src/backtests/baseline_brackets_v2.py' not in receipt['pins']:raise ValueError('V2 code pin required')
 for path,h in receipt['pins'].items():
  p=(root/path).resolve()
  if not p.is_relative_to(root) or sha(p)!=h:raise ValueError('V2 code/data/audit pin changed')
 if sha(Path(__file__))!=receipt['implementation_sha256']:raise ValueError('V2 active implementation changed')
 if len({(root/receipt[role]).resolve() for role in ['guard_report','oracle_report','test_report']})!=3:raise ValueError('Distinct independent guard/oracle/test reports required')
 prereg=load(root/receipt['preregistration'])
 if prereg.get('state')!='PREREGISTERED_NOT_RUN' or prereg.get('trial_id')!=SPEC['trial_id'] or prereg.get('spec')!=SPEC or prereg.get('actual_runs_before_registration')!=0:raise ValueError('Exact pre-outcome V2 trial registration required')
 expected_paths={f'{s["id"]}_{branch}_{low}' for s in SCENARIOS for branch in BRANCHES for low in LOW_CASES}
 if set(prereg.get('frozen_paths',[]))!=expected_paths:raise ValueError('All12paths must be preregistered')
 for role in ['guard_report','oracle_report','test_report']:
  if load(root/receipt[role])['state']!='PASS':raise ValueError('V2 checks incomplete')
 for role in roles:
  if not (root/receipt[role]).resolve().is_relative_to(root):raise ValueError('V2 role outside project')
 issues=load(root/receipt['known_issue'])['issues']
 issue=next(x for x in issues if x['symbol']=='RELIANCE' and x['session']=='2017-07-10' and x['status']=='unresolved')
 if D(issue['observations']['legacy_bhavcopy'])!=D(LOW_CASES['NATIVE']) or D(issue['observations']['history_and_press'])!=D(LOW_CASES['ALTERNATE']):raise ValueError('LOW sensitivity inputs changed')
 bundle=resolve_release(root/receipt['source_v1_release'],root=root)
 source_release=load(root/receipt['source_v1_release'])
 source_capsule_path=(root/source_release['capsule_path']).resolve()
 if not source_capsule_path.is_relative_to(root) or sha(source_capsule_path)!=bundle.capsule_sha256:raise ValueError('Source capsule binding mismatch')
 source_capsule=load(source_capsule_path)
 if sha(root/receipt['native_ohlc'])!=source_capsule['files']['native']['sha256']:raise ValueError('OHLC must be exact previously audited native packet')
 native=load(root/receipt['native_ohlc'])['rows']
 if len(native)!=len(bundle.market) or any(n['session']!=b.session or n['source_sha256']!=b.source_sha256 for n,b in zip(native,bundle.market)):raise ValueError('OHLC source binding mismatch')
 results={}
 for s in SCENARIOS:
  for branch in BRANCHES:
   for low_case in LOW_CASES:
    key=f"{s['id']}_{branch}_{low_case}";results[key]=_simulate(bundle,native,s,branch,low_case)
 return dict(schema='baseline-bracket-experiment-v2',spec=SPEC,receipt_sha256=sha(receipt_path),results=results,all_12_paths_reported=True,parameter_search_performed=False,strict_historical_reconstruction_certified=False)
