#!/usr/bin/env python3
"""Independent ledger joins and pre-entry balances from previous close + fills."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import csv,json,gzip,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import verify_pins,atomic_json
from backtests.execution_terms import context
SRC=ROOT/'outputs/nonpositive-rs-shared-2024-v1';OUT=ROOT/'outputs/rs-priority-attribution-v1'
OP={'pending_stop_market','opening_gap_stop','opening_gap_target_limit','SMA_sticky_exit'}
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def source_entries(r):
 tt={(t['symbol'],t['entry']['session']):t for t in r['trades']};out={}
 for f in r['fills']:
  if f['side']!='buy':continue
  k=f['symbol'],f['session'];t=tt.get(k);p=r['ending_positions'].get(k[0]);open_net=D(0)
  if t is None:
   assert p['entry']['session']==k[1];m=r['marks'][-1]['position_marks'][k[0]];open_net=D(m['quantity'])*D(m['close'])-D(p['entry_notional'])-D(p['entry']['costs']['total'])
  out[k]=(t,open_net,f)
 return out
def main():
 verify_pins(load(OUT/'preservation_pins.json'));verify_pins(load(SRC/'manifest.json')['pins']);trace=read(OUT/'entry_phase_trace.csv');opening=read(OUT/'opening_account_states.csv');stocks=read(OUT/'stock_contributions.csv');trades=read(OUT/'trade_contributions.csv');summary=read(OUT/'pair_summary.csv');years=read(OUT/'priority_gap_by_exit_year.csv');days=read(OUT/'daily_account_gap.csv');first=read(OUT/'first_divergence.csv');counts=Counter()
 assert len(stocks)==2000 and len(trades)==709 and len(trace)==6272 and len(opening)==5928
 with localcontext(context()):
  for s in summary:
   pair=s['pair'];book=s['book'];ad=[a for a in read(SRC/f'{book}_admissions.csv') if a['allowed']=='True'];expected_keys={(a['symbol'],a['order_session']) for a in ad};rs={p:load(SRC/'cases'/f'{pair}_{p}.json.gz') for p in ['SYMBOL_ASC','SYMBOL_DESC']};maps={p:source_entries(r) for p,r in rs.items()};a,d=maps.values();sr=[x for x in stocks if x['pair']==pair];tr=[x for x in trades if x['pair']==pair];assert {(x['symbol'],x['entry']) for x in tr}==a.keys()|d.keys();counts['entry_union_sets']+=1
   for priority,r in rs.items():
    source_marks=r['marks'];rows=[x for x in trace if x['pair']==pair and x['priority']==priority];assert {(x['symbol'],x['session']) for x in rows}==expected_keys;os={x['session']:x for x in opening if x['pair']==pair and x['priority']==priority};assert set(os)=={m['session'] for m in source_marks};filled=defaultdict(list);rejected=defaultdict(list)
    for f in r['fills']:filled[f['session']].append(f)
    for q in r['rejections']:rejected[q['symbol'],q['session']].append(q)
    trace_byday=defaultdict(list)
    for x in rows:trace_byday[x['session']].append(x)
    previous_cash=previous_spend=D('100000');previous_held=set()
    for m in source_marks:
     day=m['session'];opening_sells=[f for f in filled[day] if f['side']=='sell' and f['reason'] in OP];exit_symbols={f['symbol'] for f in opening_sells};releases=sum((D(c['amount']) for c in r['cash_release_history'] if c['due_session']==day),D(0));opening_cash=previous_cash+sum((D(f['quantity'])*D(f['price'])-D(f['costs']['total']) for f in opening_sells),D(0));opening_spend=previous_spend+releases;opening_held=previous_held-exit_symbols;st=os[day]
     assert D(st['cash_before_entry_phase'])==opening_cash and D(st['spendable_before_entry_phase'])==opening_spend;assert json.loads(st['held_before_entry_phase'])==sorted(opening_held);assert D(st['pending_before_entry_phase'])==opening_cash-opening_spend;assert D(st['released_today'])==releases;counts['independent_opening_states']+=1
     buys=[f for f in filled[day] if f['side']=='buy'];buy_map={f['symbol']:f for f in buys}
     for x in trace_byday[day]:
      symbol=x['symbol'];prefix=[f for f in buys if (f['symbol']>symbol if priority=='SYMBOL_DESC' else f['symbol']<symbol)];used=sum((D(f['quantity'])*D(f['price'])+D(f.get('provisional_delivery_costs',f['costs'])['total']) for f in prefix),D(0));held=opening_held|{f['symbol'] for f in prefix};assert D(x['cash_before'])==opening_cash-used;assert D(x['spendable_before'])==opening_spend-used;assert int(x['slots_before'])==len(held);assert json.loads(x['held_symbols_before'])==sorted(held)
      if symbol in buy_map:
       assert x['outcome']=='ACCEPTED' and x['accepted']=='True';f=buy_map[symbol];assert D(x['required_outlay'])==D(f['quantity'])*D(f['price'])+D(f.get('provisional_delivery_costs',f['costs'])['total'])
      elif symbol in held:assert x['outcome']=='ALREADY_HELD_AT_ENTRY_PHASE'
      elif symbol in exit_symbols:assert x['outcome']=='OPENING_EXIT_NO_SAME_DAY_REENTRY'
      else:assert x['outcome'] in {q['reason'] for q in rejected[symbol,day] if not q['reason'].startswith('EXIT_')}
      counts['independent_entry_phase_decisions']+=1
     previous_cash=D(m['cash']);previous_spend=D(m['spendable']);previous_held=set(m['position_marks'])
   closed_common=identical=0
   for x in tr:
    k=x['symbol'],x['entry'];source_a=a.get(k);source_d=d.get(k);an=D(source_a[0]['net_pnl']) if source_a and source_a[0] else D(0);dn=D(source_d[0]['net_pnl']) if source_d and source_d[0] else D(0);ao=source_a[1] if source_a else D(0);do=source_d[1] if source_d else D(0);assert D(x['ascending_closed_net'])==an and D(x['descending_closed_net'])==dn;assert D(x['delta_closed_net'])==dn-an and D(x['delta_open_net'])==do-ao;assert D(x['delta_total_contribution'])==dn-an+do-ao
    if source_a and source_d and source_a[0] and source_d[0]:
     closed_common+=1;ta,td=source_a[0],source_d[0];exact=all(ta[k]==td[k] for k in ['net_pnl','gross_pnl','model_costs','entry_notional','holding_observations','bonus_events']) and all(ta[side][field]==td[side][field] for side in ['entry','exit'] for field in ['session','quantity','price','costs']);assert (x['common_closed_financials_exact']=='True')==exact;identical+=exact
    if bool(source_a)!=bool(source_d):
     p='SYMBOL_DESC' if source_a else 'SYMBOL_ASC';opposite=next(z for z in trace if z['pair']==pair and z['priority']==p and z['symbol']==k[0] and z['session']==k[1]);assert x['other_case_no_entry_reason']==opposite['outcome'];assert x['other_case_spendable']==opposite['spendable_before']
    counts['trade_contribution_rows']+=1
   assert int(s['common_closed_count'])==closed_common==int(s['common_closed_financials_exact'])==identical
   for x in sr:
    symbol=x['symbol']
    for prefix,entries in [('ascending',a),('descending',d)]:
     own=[v for k,v in entries.items() if k[0]==symbol];ts=[v[0] for v in own if v[0]];n=len(ts);net=sum((D(t['net_pnl']) for t in ts),D(0));assert int(x[prefix+'_closed_trades'])==n and D(x[prefix+'_closed_net'])==net;assert D(x[prefix+'_open_net'])==sum((v[1] for v in own),D(0))
    assert D(x['delta_closed_net'])==D(x['descending_closed_net'])-D(x['ascending_closed_net']);assert D(x['delta_total_contribution'])==sum((D(t['delta_total_contribution']) for t in tr if t['symbol']==symbol),D(0));assert x['small_sample_either']=='True';counts['stock_contribution_rows']+=1
   gap=D(rs['SYMBOL_DESC']['ending_equity'])-D(rs['SYMBOL_ASC']['ending_equity']);assert D(s['ending_equity_gap'])==gap;assert sum((D(x['delta_total_contribution']) for x in sr),D(0))==gap;assert sum((D(x['delta_total_contribution']) for x in tr),D(0))==gap;assert D(s['delta_closed_net'])+D(s['delta_open_net'])==gap
   buy_diff=set(a)^set(d);firstday=min(k[1] for k in buy_diff);assert firstday==s['first_divergence_date'];ff=[x for x in first if x['pair']==pair];assert all(x['first_divergence_date']==firstday and x['same_opening_state']=='True' for x in ff)
   for y in [2024,2025,2026]:
    row=next(x for x in years if x['pair']==pair and x['year']==str(y));ma=[m for m in rs['SYMBOL_ASC']['marks'] if m['session'][:4]==str(y)][-1];md=[m for m in rs['SYMBOL_DESC']['marks'] if m['session'][:4]==str(y)][-1];assert D(row['account_gap_end'])==D(md['equity'])-D(ma['equity']);counts['year_gap_rows']+=1
   daily=[x for x in days if x['pair']==pair]
   for x,am,dm in zip(daily,rs['SYMBOL_ASC']['marks'],rs['SYMBOL_DESC']['marks']):assert x['session']==am['session']==dm['session'];assert D(x['equity_gap'])==D(dm['equity'])-D(am['equity']);counts['daily_equity_gap_rows']+=1
   counts['paired_decompositions']+=1
  # Exact join to the previously published heavy-stock contribution file.
  parent={r['symbol']:r for r in read(SRC/'priority_stock_contribution_difference.csv')}
  for x in [r for r in stocks if r['pair']=='NONPOSITIVE_RS_HEAVY']:
   old=parent[x['symbol']];assert x['ascending_closed_net']==old['ascending_closed_net'];assert x['descending_closed_net']==old['descending_closed_net'];assert x['delta_closed_net']==old['descending_minus_ascending_closed_net'];counts['prior_stock_table_exact_matches']+=1
 verify_pins(load(OUT/'preservation_pins.json'));verify_pins(load(SRC/'manifest.json')['pins']);result=dict(status='PASS',counts=dict(counts),prior_artifact_pins=57,original_source_core_pins=9150,rules_changed=False,engine_rerun=False,causal_trade_removal_claim=False,existing_retirement_decision_unchanged=True);atomic_json(OUT/'independent_verification.json',result);print(json.dumps(result))
if __name__=='__main__':
 with localcontext(context()):main()
