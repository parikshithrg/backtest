#!/usr/bin/env python3
"""Independent original-source and ledger audit; no calls to sale_credit policy."""
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D,localcontext,ROUND_FLOOR
from datetime import date,timedelta
import json,gzip,csv,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts'))
from backtests.backtest_service import atomic_json,verify_pins
from backtests.execution_terms import context
from backtests.zerodha_delivery_costs import fill_fee
from backtests.execution_scenarios import modeled_price
from run_nonpositive_shared import decision
OUT=ROOT/'outputs/zerodha-cash-availability-v1';SOURCE=ROOT/'outputs/sector-nonpositive-rs-backtest-v1'
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def main():
 manifest=load(OUT/'manifest.json');verify_pins(manifest['pins']);source_manifest=load(SOURCE/'manifest.json');profile=load(ROOT/source_manifest['profile']);calendar=load(OUT/'settlement_calendar.json');closed=set(calendar['settlement_holidays'])|set(calendar['trading_closures']);counts=Counter();classes=Counter();raw={};gates={};source_metadata={}
 def settle(day):
  return date.fromisoformat(day).weekday()<5 and day not in closed
 def nextday(day):
  d=date.fromisoformat(day)+timedelta(days=1)
  while not settle(d.isoformat()):d+=timedelta(days=1)
  assert calendar['valid_from']<=d.isoformat()<=calendar['valid_through'];return d.isoformat()
 def expected_credit(t):
  f=t['exit'];entry=t['entry'];sale=f['session'];purchase=entry['session'];gross=D(f['quantity'])*D(f['price']);fee=D(f['costs']['total']);net=gross-fee;duepurchase=nextday(purchase)
  if not settle(sale):immediate=D(0);kind='SETTLEMENT_HOLIDAY_DEFERRED'
  elif purchase==sale:immediate=min(net,D(t['entry_notional'])+D(entry['costs']['total']));kind='INTRADAY_PRINCIPAL_NET_AVAILABLE_PROFIT_DEFERRED'
  elif sale<=duepurchase:immediate=D(0);kind='T1_UNSETTLED_HOLDINGS_DEFERRED'
  elif sale<'2024-10-07':immediate=max(D(0),gross*D('.8')-fee);kind='SETTLED_HOLDINGS_80_PERCENT'
  else:immediate=net;kind='SETTLED_HOLDINGS_100_PERCENT'
  deferred=net-immediate;due=nextday(sale) if deferred else None
  return immediate,deferred,due,kind,duepurchase
 for symbol in manifest['symbols']:
  p=load(ROOT/profile['symbols'][symbol]['path']);raw[symbol]={(ep['episode_id'],r['session']):r for ep in p['episodes'] for r in ep['rows']};s=load(SOURCE/'stocks'/f'{symbol}.json.gz');gates[symbol]={(g['episode_id'],g['order_session']):g for g in s['signals']};source_metadata[symbol]=s;counts['original_source_stocks']+=1
 for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
  aa=read(OUT/f'{book}_admissions.csv');parent=read(ROOT/'outputs/nonpositive-rs-shared-2024-v1'/f'{book}_admissions.csv');assert aa==parent
  for a in aa:
   g=gates[a['symbol']][a['episode_id'],a['order_session']];assert (a['allowed']=='True')==g['setup' if book=='NONPOSITIVE_RS' else 'reference'];assert g['source_session']==a['source_session']<a['order_session'];counts['exact_parent_admissions']+=1
 cases=read(OUT/'portfolio_cases.csv');stocks=read(OUT/'stock_results.csv');years=read(OUT/'stock_year_results.csv');assert len(cases)==16 and len(stocks)==8000 and len(years)==24000
 with localcontext(context()):
  for case in cases:
   r=load(OUT/'cases'/f"{case['case']}.json.gz");assert r['initial_cash']=='100000' and r['allocation_notional']=='25000' and r['max_positions']==4;assert r['evaluation']==['2024-01-01','2026-12-24'];assert not r['capital_reset'] and not r['forced_liquidation'];assert r['cash_credit_clock']=='ZERODHA_GUIDED_EFFECTIVE_DATED_REUSE_SAME_BOTH_COSTS';assert r['allocation_mode']==case['allocation_mode'];counts['explicit_capital_cases']+=1
   byday=defaultdict(list);events=defaultdict(list);trades={(t['symbol'],t['entry']['session']):t for t in r['trades']};exittrades={(t['symbol'],t['exit']['session']):t for t in r['trades']};claims=[];seen_claims=[]
   for f in r['fills']:
    day=f['session'];symbol=f['symbol'];assert (f['episode_id'],day) in raw[symbol];q=int(f['quantity']);price=D(f['price']);byday[day].append(f)
    if f['side']=='buy':
     g=gates[symbol][f['episode_id'],day];assert g['setup' if case['book']=='NONPOSITIVE_RS' else 'reference'];assert f['signal_source_session']==g['source_session']<day
     t=trades.get((symbol,day));same=bool(t and t['same_day_exit']);fees=fill_fee('buy',q,price,intraday=same);assert f['costs']=={k:str(v) if isinstance(v,D) else v for k,v in fees.items()};assert q*price<=25000
     # Causal prior-close upper bound remains identical; optional fee cap
     # is maximal within that original whole-share quantity bound.
     requested=int((D(25000)/modeled_price(D(f['sizing_reference_close'])/D(f['today_bonus_factor']),'buy',r['scenario'])).to_integral_value(rounding=ROUND_FLOOR));assert q<=requested
     if case['allocation_mode']=='NOTIONAL_25K':assert q==requested
     else:
      provisional=fill_fee('buy',q,price)['total'];assert q*price+provisional<=25000
      assert q==requested or (q+1)*price+fill_fee('buy',q+1,price)['total']>25000
     counts['causal_entries_sizing_fee_caps']+=1
    else:
     t=exittrades[symbol,day];fee=fill_fee('sell',q,price,intraday=t['same_day_exit']);assert f['costs']=={k:str(v) if isinstance(v,D) else v for k,v in fee.items()};imm,defer,due,kind,purchasedue=expected_credit(t);credit=f['credit'];assert D(credit['immediate_reuse'])==imm and D(credit['deferred_reuse'])==defer and credit['due_session']==due;assert credit['category']==kind and credit['purchase_settlement_session']==purchasedue;classes[kind]+=1
     if defer:seen_claims.append((symbol,day,defer,due))
     counts['independent_broker_credit_checks']+=1
    counts['verified_fee_fills']+=1
   actual_claims=[(c['symbol'],c['origin_session'],D(c['amount']),c['due_session']) for c in r['cash_release_history']];assert actual_claims==seen_claims
   for e in r['events']:events[e['session']].append(e)
   cash=spend=D(100000);units={};peak=D(100000);dd=D(0);open_net=D(0)
   for mark in r['marks']:
    day=mark['session'];assert day>='2024-01-01'
    for c in claims:
     if not c['released'] and c['due']<=day:spend+=c['amount'];c['released']=True
    for e in events[day]:
     if e['applied_to_active_position']:units[e['symbol']]*=int(e['factor'])
    for f in byday[day]:
     q=int(f['quantity']);notional=q*D(f['price']);symbol=f['symbol']
     if f['side']=='buy':
      reserve=D(f.get('provisional_delivery_costs',f['costs'])['total']);outlay=notional+reserve;assert outlay<=spend;assert len(units)<4 and symbol not in units;cash-=outlay;spend-=outlay;units[symbol]=q;counts['entry_phase_no_borrowing']+=1
     else:
      t=exittrades[symbol,day];entry=t['entry'];adjust=D(entry.get('same_day_fee_cash_adjustment','0'));cash+=adjust;spend+=adjust;assert units[symbol]==q;del units[symbol];cash+=notional-D(f['costs']['total']);imm,defer,due,_,_=expected_credit(t);spend+=imm
      if defer:claims.append(dict(amount=defer,due=due,released=False))
     assert D(0)<=spend<=cash
    assert cash==D(mark['cash']) and spend==D(mark['spendable']);assert cash-spend==D(mark['pending_cash']);assert units=={s:int(v['quantity']) for s,v in mark['position_marks'].items()};active=locked=D(0)
    for symbol,p in mark['position_marks'].items():
     assert p['mark_session']<=day;matching=[v for (ep,ds),v in raw[symbol].items() if ds==p['mark_session']];assert any(D(v['native_values']['close'])==D(p['close']) for v in matching);value=D(p['quantity'])*D(p['close'])
     if p['frozen']:locked+=value
     else:active+=value
    assert active==D(mark['active_mark']) and locked==D(mark['locked_claim_mark']);assert cash+active+locked==D(mark['equity']);assert len(units)==mark['occupied_slots']<=4;peak=max(peak,D(mark['equity']));dd=max(dd,(peak-D(mark['equity']))/peak);counts['daily_cash_units_marks']+=1
   assert dd*100==D(case['max_drawdown_pct_reference']);assert D(r['ending_equity'])==D(case['ending_reference_equity']);assert not r['locked_claims'] and not r['marks'][-1]['stale_active_mark_symbols']
   for t in r['trades']:
    assert D(t['exit']['quantity'])*D(t['exit']['price'])-D(t['entry_notional'])-D(t['entry']['costs']['total'])-D(t['exit']['costs']['total'])==D(t['net_pnl']);counts['closed_trade_reconciliations']+=1
   for symbol,p in r['ending_positions'].items():
    m=r['marks'][-1]['position_marks'][symbol];open_net+=D(m['quantity'])*D(m['close'])-D(p['entry_notional'])-D(p['entry']['costs']['total']);counts['ordinary_open_marks']+=1
   net=sum((D(t['net_pnl']) for t in r['trades']),D(0));assert net==D(case['closed_net_profit_INR']);assert net+open_net==D(r['ending_equity'])-100000
   for row in [x for x in stocks if x['case']==case['case']]:
    own=[t for t in r['trades'] if t['symbol']==row['symbol']];gain=sum((max(D(t['net_pnl']),D(0)) for t in own),D(0));loss=sum((max(-D(t['net_pnl']),D(0)) for t in own),D(0));assert int(row['closed_trades'])==len(own);assert D(row['closed_net_pnl'])==gain-loss;assert row['individual_stock_profit_factor']==(str(gain/loss) if loss else 'INF' if gain else '');assert (row['small_sample']=='True')==(len(own)<20);assert set(json.loads(row['source_flags']))==set(source_metadata[row['symbol']]['source_flags']);counts['individual_stock_pf_count_net_flags']+=1
   for row in [x for x in years if x['case']==case['case']]:
    tt=[t for t in r['trades'] if t['symbol']==row['symbol'] and t['exit']['session'][:4]==row['year']];assert int(row['closed_trades'])==len(tt);assert D(row['closed_net_pnl'])==sum((D(t['net_pnl']) for t in tt),D(0));counts['stock_year_rows']+=1
  pairs=read(OUT/'paired_comparisons.csv');summary=load(OUT/'summary.json')
  for allocation in ['NOTIONAL_25K','ALL_IN_25K']:
   cc=[c for c in cases if c['allocation_mode']==allocation];pp=[p for p in pairs if p['allocation_mode']==allocation];assert summary['decisions'][allocation]==decision(cc,pp)
   for p in pp:
    c=next(c for c in cc if c['case']==p['candidate_case']);b=next(c for c in cc if c['case']==p['comparator_case']);assert D(p['recent_incremental_reference_change'])==D(c['full_reference_account_change'])-D(b['full_reference_account_change']);counts['paired_comparisons']+=1
 verify_pins(manifest['pins']);audit=dict(status='PASS',counts=dict(counts),credit_categories=dict(classes),preserved_pins=len(manifest['pins']),independent_cash_formula_and_phase_replay=True,independent_second_execution_simulator=False,economic_history_certified=False);atomic_json(OUT/'independent_verification.json',audit);print(json.dumps(audit))
if __name__=='__main__':
 with localcontext(context()):main()
