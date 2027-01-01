#!/usr/bin/env python3
"""Original-source admissions, fee, cash, inventory, credit and mark checks."""
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D,localcontext
import sys,json,gzip,bisect,csv,ast
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts'))
from backtests.backtest_service import verify_pins,atomic_json
from backtests.execution_terms import context
from backtests.zerodha_delivery_costs import fill_fee
from run_nonpositive_shared import decision
OUT=ROOT/'outputs/nonpositive-rs-shared-2024-v1';SOURCE=ROOT/'outputs/sector-nonpositive-rs-backtest-v1'
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def main():
 manifest=load(OUT/'manifest.json');verify_pins(manifest['pins']);profile=load(ROOT/manifest['source_profile']);source={};dates={};raw={};counts=Counter();saved_status={};saved_flags={};barriers={}
 for symbol in manifest['symbols']:
  d=load(SOURCE/'stocks'/f'{symbol}.json.gz');source[symbol]={(g['episode_id'],g['order_session']):g for g in d['signals']};saved_status[symbol]=d['stock_rows'];saved_flags[symbol]=d['source_flags'];p=load(ROOT/profile['symbols'][symbol]['path']);raw[symbol]={r['session']:r for ep in p['episodes'] for r in ep['rows']};dates[symbol]=sorted(raw[symbol]);barriers[symbol]=p.get('barriers',[]);counts['source_symbols']+=1
 for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
  for r in read(OUT/f'{book}_admissions.csv'):
   g=source[r['symbol']][r['episode_id'],r['order_session']];expected=g['setup'] if book=='NONPOSITIVE_RS' else g['reference'];assert (r['allowed']=='True')==expected;assert r['source_session']==g['source_session']<r['order_session'];assert g['engine_decision_allowed'];counts['source_admission_flags']+=1
 for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
  admission_rows=read(OUT/f'{book}_admissions.csv');actual={(x['symbol'],x['episode_id'],x['order_session']) for x in admission_rows};expected={(symbol,g['episode_id'],g['order_session']) for symbol,gs in source.items() for g in gs.values() if g['engine_decision_allowed'] and '2024-01-01'<=g['order_session']<='2026-12-24'};assert actual==expected;assert all(x['order_session']>='2024-01-01' for x in admission_rows);counts['exact_post2024_source_opportunity_sets']+=1
 cases=read(OUT/'portfolio_cases.csv');assert len(cases)==8;stockrows=read(OUT/'stock_results.csv');assert len(stockrows)==4000;yearrows=read(OUT/'stock_year_results.csv');assert len(yearrows)==12000
 with localcontext(context()):
  for case in cases:
   r=load(OUT/'cases'/f"{case['case']}.json.gz");assert r['evaluation']==['2024-01-01','2026-12-24'];assert r['initial_cash']=='100000';assert not r['capital_reset'];assert not r['forced_liquidation'];assert all(m['session']>='2024-01-01' for m in r['marks']);assert all(f['session']>='2024-01-01' for f in r['fills']);assert all(c['origin_session']>='2024-01-01' for c in r['cash_release_history']);assert all(c['session']>='2024-01-01' for c in r['locked_claims']);counts['flat_start_and_no_earlier_positions_cash_claims']+=1;cost=case['cost'];delay=5 if cost=='CENTRAL' else 10;book=case['book'];fills_byday=defaultdict(list);events_byday=defaultdict(list);credits=[];closed_byentry={(t['symbol'],t['entry']['session']):t for t in r['trades']};assert len(closed_byentry)==len(r['trades'])
   for f in r['fills']:
    symbol=f['symbol'];day=f['session'];assert day in raw[symbol];fills_byday[day].append(f);q=int(f['quantity']);price=D(f['price'])
    if f['side']=='buy':
     g=source[symbol][f['episode_id'],day];assert (g['setup'] if book=='NONPOSITIVE_RS' else g['reference']);assert f['signal_source_session']==g['source_session']<day;assert q*price<=D('25000')
     trade=closed_byentry.get((symbol,day));intraday=bool(trade and trade['same_day_exit']);expected=fill_fee('buy',q,price,intraday=intraday);assert f['costs']=={k:str(v) if isinstance(v,D) else v for k,v in expected.items()};counts['actual_entry_permissions']+=1
    else:
     trade=next(t for t in r['trades'] if t['symbol']==symbol and t['exit']['session']==day);expected=fill_fee('sell',q,price,intraday=trade['same_day_exit']);assert f['costs']=={k:str(v) if isinstance(v,D) else v for k,v in expected.items()};i=bisect.bisect_left(dates[symbol],day);due=dates[symbol][i+delay] if i+delay<len(dates[symbol]) else None;assert f['credit']['due_session']==due;credits.append(dict(amount=q*price-D(f['costs']['total']),origin=day,due=due));counts['credit_clock_checks']+=1
    counts['verified_fee_fills']+=1
   for t in r['trades']:
    assert D(t['exit']['quantity'])*D(t['exit']['price'])-D(t['entry_notional'])==D(t['gross_pnl']);assert D(t['entry']['costs']['total'])+D(t['exit']['costs']['total'])==D(t['model_costs']);assert D(t['gross_pnl'])-D(t['model_costs'])==D(t['net_pnl']);counts['closed_trade_accounts']+=1
   for e in r['events']:events_byday[e['session']].append(e)
   cash=D('100000');units={};peak=D('100000');dd=D(0);locked_seen=set()
   for m in r['marks']:
    day=m['session']
    for event in events_byday[day]:
     if event['applied_to_active_position']:units[event['symbol']]*=int(event['factor'])
    for f in fills_byday[day]:
     notional=D(f['quantity'])*D(f['price']);fee=D(f['costs']['total']);symbol=f['symbol']
     if f['side']=='buy':assert symbol not in units;units[symbol]=int(f['quantity']);cash-=notional+fee
     else:assert units[symbol]==int(f['quantity']);del units[symbol];cash+=notional-fee
    assert cash==D(m['cash']);pending=sum((x['amount'] for x in credits if x['origin']<=day and (x['due'] is None or x['due']>day)),D(0));assert cash-pending==D(m['spendable']);assert D(0)<=D(m['spendable'])<=cash;assert pending==D(m['pending_cash'])
    assert units=={s:int(p['quantity']) for s,p in m['position_marks'].items()};active=locked=D(0)
    for symbol,p in m['position_marks'].items():
     markday=p['mark_session'];assert markday<=day;assert D(p['close'])==D(raw[symbol][markday]['native_values']['close']);value=D(p['quantity'])*D(p['close'])
     if p['frozen']:locked+=value;locked_seen.add(symbol)
     else:active+=value
    assert active==D(m['active_mark']) and locked==D(m['locked_claim_mark']);assert cash+active+locked==D(m['equity']);assert int(m['occupied_slots'])==len(units)<=4;assert int(m['active_positions'])+int(m['locked_claims'])==len(units);peak=max(peak,D(m['equity']));dd=max(dd,(peak-D(m['equity']))/peak);counts['shared_daily_cash_inventory_marks']+=1
   assert dd*100==D(r['max_drawdown_pct']);assert locked_seen=={c['symbol'] for c in r['locked_claims']};assert all(D(c['cash_released'])==0 for c in r['locked_claims']);counts['case_endings']+=1
   closed=sum((D(t['net_pnl']) for t in r['trades']),D(0));assert closed==D(case['closed_net_profit_INR']);assert D(r['ending_equity'])-D('100000')==D(case['full_reference_account_change']);pre=[m for m in r['marks'] if m['session']<='2023-12-31'];start=D(pre[-1]['equity']) if pre else D('100000');assert D(r['ending_equity'])-start==D(case['recent_reference_account_change'])
   for row in [x for x in stockrows if x['case']==case['case']]:
    own=[t for t in r['trades'] if t['symbol']==row['symbol']];g=sum((max(D(t['net_pnl']),D(0)) for t in own),D(0));l=sum((max(-D(t['net_pnl']),D(0)) for t in own),D(0));assert int(row['closed_trades'])==len(own);assert D(row['closed_net_pnl'])==g-l;assert row['individual_stock_profit_factor']==(str(g/l) if l else 'INF' if g else '');p=r['ending_positions'].get(row['symbol']);assert (row['ending_locked_claim']=='True')==bool(p and p.get('frozen'));old=next(x for x in saved_status[row['symbol']] if x['book']==('SETUP' if book=='NONPOSITIVE_RS' else 'REFERENCE') and x['path']==cost+'_STOP_FIRST_NATIVE');assert row['source_status']==old['status'];assert set(json.loads(row['source_flags']))==set(saved_flags[row['symbol']]);counts['stock_results']+=1
   grouped=defaultdict(list)
   for t in r['trades']:grouped[t['symbol'],t['exit']['session'][:4]].append(t)
   for row in [x for x in yearrows if x['case']==case['case']]:
    own=grouped[row['symbol'],row['year']];assert int(row['closed_trades'])==len(own);assert D(row['closed_net_pnl'])==sum((D(t['net_pnl']) for t in own),D(0));counts['stock_year_rows']+=1
 if (OUT/'portfolio_years.csv').exists():
  annual=read(OUT/'portfolio_years.csv');assert len(annual)==24
  for case in cases:
   rr=load(OUT/'cases'/f"{case['case']}.json.gz");yy=[r for r in annual if r['case']==case['case']];previous=D('100000')
   assert sum(int(r['year_exit_closed_trades']) for r in yy)==len(rr['trades']);assert sum((D(r['year_exit_closed_net_profit']) for r in yy),D(0))==D(case['closed_net_profit_INR']);assert sum((D(r['reference_equity_change']) for r in yy),D(0))==D(case['full_reference_account_change'])
   for row in yy:
    end=next(m for m in reversed(rr['marks']) if m['session'][:4]==row['year']);assert D(row['starting_reference_equity'])==previous;assert row['ending_reference_equity']==end['equity'];assert row['ending_locked_claims']==str(end['locked_claims']);assert row['value_certified']=='False';previous=D(end['equity']);counts['annual_portfolio_carry_checks']+=1
  lockrows=read(OUT/'locked_positions.csv');assert len(lockrows)==sum(int(c['locked_claims']) for c in cases)
  for row in lockrows:
   expected=sorted({b['reason'] for b in barriers[row['symbol']] if (b.get('effective_observed_session') or b.get('session'))==row['session']});assert json.loads(row['source_barrier_reasons'])==expected;assert row['model_data_lock_not_observed_real_world_sale_prohibition']=='True';counts['boundary_reason_checks']+=1
  periodrows=read(OUT/'stock_period_results.csv');assert len(periodrows)==12000
  for case in cases:
   rr=load(OUT/'cases'/f"{case['case']}.json.gz");groups=defaultdict(list)
   for t in rr['trades']:groups[t['symbol'],t['exit']['session'][:4]].append(t)
   for row in [x for x in periodrows if x['case']==case['case']]:
    ts=groups[row['symbol'],row['period']];gain=sum((max(D(t['net_pnl']),D(0)) for t in ts),D(0));loss=sum((max(-D(t['net_pnl']),D(0)) for t in ts),D(0));assert int(row['closed_trades'])==len(ts);assert D(row['closed_net_profit_INR'])==gain-loss;assert row['individual_stock_profit_factor']==(str(gain/loss) if loss else 'INF' if gain else '');counts['stock_period_checks']+=1
 if (OUT/'gross_fee_decomposition.csv').exists():
  decomposition=read(OUT/'gross_fee_decomposition.csv');assert len(decomposition)==8
  pp=read(OUT/'ending_positions.csv');assert len(pp)==14
  for case in cases:
   result=load(OUT/'cases'/f"{case['case']}.json.gz");gross=sum((D(t['gross_pnl']) for t in result['trades']),D(0));fees=sum((D(t['model_costs']) for t in result['trades']),D(0));row=next(r for r in decomposition if r['case']==case['case']);assert D(row['closed_gross_after_modeled_slippage'])==gross;assert D(row['closed_roundtrip_fees'])==fees;assert D(row['closed_net_pnl'])==gross-fees
   open_net=D(0)
   for symbol,pos in result['ending_positions'].items():
    mark=result['marks'][-1]['position_marks'][symbol];value=D(mark['quantity'])*D(mark['close'])-D(pos['entry_notional'])-D(pos['entry']['costs']['total']);stored=next(r for r in pp if r['case']==case['case'] and r['symbol']==symbol);assert D(stored['open_marked_pnl_after_entry_cost'])==value;assert stored['frozen']=='False';assert stored['future_exit_fee_not_charged']=='True';open_net+=value;counts['ending_open_position_marks']+=1
   assert D(row['open_marked_pnl_after_entry_fees'])==open_net;assert gross-fees+open_net==D(case['full_reference_account_change']);counts['gross_fee_open_account_reconciliations']+=1
  stock_rows=read(OUT/'stock_results.csv');assert all(int(r['closed_trades'])<=4 for r in stock_rows);assert all(r['small_sample']=='True' for r in stock_rows);counts['individual_stock_small_sample_flags']=len(stock_rows)
  assert all(r['starting_reference_equity']=='100000' for r in read(OUT/'portfolio_years.csv') if r['year']=='2024')
 pairs=read(OUT/'paired_comparisons.csv')
 for p in pairs:
  c=next(x for x in cases if x['case']==p['candidate_case']);b=next(x for x in cases if x['case']==p['comparator_case']);assert D(p['recent_incremental_reference_change'])==D(c['recent_reference_account_change'])-D(b['recent_reference_account_change']);counts['paired_case_comparisons']+=1
 summary=load(OUT/'summary.json');assert summary['decision']==decision(cases,pairs);verify_pins(manifest['pins']);audit=dict(status='PASS',counts=dict(counts),source_pins_preserved=len(manifest['pins']),economic_values_certified=False,independent_second_execution_engine=False);atomic_json(OUT/'independent_verification.json',audit);print(json.dumps(audit))
if __name__=='__main__':
 with localcontext(context()):main()
