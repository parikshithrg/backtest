#!/usr/bin/env python3
"""Independently join the publication to parent flat trade ledger/account marks."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import csv,json,gzip,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import atomic_json,verify_pins
from backtests.execution_terms import context
SRC=ROOT/'outputs/zerodha-cash-availability-v1';OUT=ROOT/'outputs/zerodha-allin-yearly-v1'
def read(p):return list(csv.DictReader(Path(p).open()))
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def main():
 pins=load(OUT/'preservation_pins.json');verify_pins(pins);rows=read(OUT/'all_stock_year_results.csv');wide=read(OUT/'all_stock_year_comparison.csv');annual=read(OUT/'portfolio_years.csv');ledger=read(OUT/'closed_trade_ledger.csv');parent=[r for r in read(SRC/'closed_trade_ledger.csv') if r['allocation_mode']=='ALL_IN_25K'];counts=Counter();assert len(rows)==12000 and len(wide)==3000 and len(annual)==24 and len(parent)==len(ledger)==1430
 groups=defaultdict(list)
 for t in parent:groups[t['case'],t['symbol'],t['exit'][:4]].append(t)
 casekeys={r['case'] for r in rows};assert len(casekeys)==8
 with localcontext(context()):
  for case in sorted(casekeys):
   original=load(SRC/'cases'/f'{case}.json.gz');assert original['allocation_mode']=='ALL_IN_25K';marks={str(y):next(m for m in reversed(original['marks']) if m['session'][:4]==str(y)) for y in [2024,2025,2026]};sourcefull={(x['symbol']):x for x in read(SRC/'stock_results.csv') if x['case']==case};savedyear={(x['symbol'],x['year']):x for x in read(SRC/'stock_year_results.csv') if x['case']==case}
   actual=[x for x in rows if x['case']==case];assert len(actual)==1500 and len({(x['symbol'],x['year']) for x in actual})==1500
   for x in actual:
    ts=groups[case,x['symbol'],x['year']];gain=sum((max(D(t['net']),D(0)) for t in ts),D(0));loss=sum((max(-D(t['net']),D(0)) for t in ts),D(0));n=len(ts);pf=str(gain/loss) if loss else 'INF' if gain else '';assert int(x['closed_trades'])==n and D(x['net_profit_INR'])==gain-loss and x['profit_factor']==pf;assert D(x['closed_trade_fees_INR'])==sum((D(t['fees']) for t in ts),D(0));assert D(x['gross_profit_after_slippage_INR'])==sum((D(t['gross_after_slippage']) for t in ts),D(0));assert (x['small_sample']=='True')==(n<20);assert x['sample_flag']==('NO_CLOSED_TRADES' if n==0 else 'SMALL_SAMPLE' if n<20 else 'AT_LEAST20_NOT_PROOF_OF_EDGE');assert int(x['closed_from_prior_year_entries'])==sum(t['entry'][:4]<x['year'] for t in ts);assert x['source_flags']==sourcefull[x['symbol']]['source_flags'];assert x['pf_state']==savedyear[x['symbol'],x['year']]['pf_state'];counts['stock_year_pf_count_net_fee_flags']+=1
    mark=marks[x['year']];p=mark['position_marks'].get(x['symbol']);assert x['year_end_observation']==mark['session'];assert (x['year_end_open_position']=='True')==bool(p);assert (x['partial_year']=='True')==(x['year']=='2026')
    if p:
     pending=[t for t in original['trades'] if t['symbol']==x['symbol'] and t['entry']['session']<=mark['session']<t['exit']['session']]
     if x['symbol'] in original['ending_positions'] and original['ending_positions'][x['symbol']]['entry']['session']<=mark['session']:pending.append(original['ending_positions'][x['symbol']])
     assert len(pending)==1;t=pending[0];assert x['year_end_open_entry']==t['entry']['session'];assert D(x['year_end_quantity'])==D(p['quantity']);assert x['year_end_mark_session']==p['mark_session'];expected=D(p['quantity'])*D(p['close'])-D(t['entry_notional'])-D(t['entry']['costs']['total']);assert D(x['year_end_open_pnl_after_entry_fees_INR'])==expected;assert (x['year_end_locked']=='True')==p['frozen'];counts['year_end_open_positions']+=1
    else:assert D(x['year_end_open_pnl_after_entry_fees_INR'])==0
   previous=D(100000)
   for y in ['2024','2025','2026']:
    a=next(x for x in annual if x['case']==case and x['year']==y);tt=[t for t in parent if t['case']==case and t['exit'][:4]==y];assert D(a['closed_net_pnl'])==sum((D(t['net']) for t in tt),D(0));assert int(a['closed_trades'])==len(tt);assert D(a['starting_equity'])==previous;assert a['ending_equity']==marks[y]['equity'];assert D(a['account_equity_change'])==D(a['ending_equity'])-previous;assert D(a['closed_net_pnl'])==sum((D(x['net_profit_INR']) for x in actual if x['year']==y),D(0));previous=D(a['ending_equity']);counts['annual_account_closed_and_carry_joins']+=1
  ix={(x['book'],x['symbol'],x['year'],x['cost'],x['priority']):x for x in rows}
  for w in wide:
   for c in ['CENTRAL','HEAVY']:
    for p in ['ASC','DESC']:
     x=ix[w['book'],w['symbol'],w['year'],c,'SYMBOL_'+p];prefix=c+'_'+p+'_'
     for k in ['profit_factor','closed_trades','net_profit_INR','sample_flag','year_end_open_position','year_end_open_pnl_after_entry_fees_INR','year_end_locked']:assert w[prefix+k]==x[k]
     counts['wide_case_cells']+=1
  for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
   assert read(OUT/f'{book.lower()}_yearly_long.csv')==[x for x in rows if x['book']==book]
   assert read(OUT/f'{book.lower()}_yearly_wide.csv')==[x for x in wide if x['book']==book]
   for c in ['CENTRAL','HEAVY']:
    for p in ['SYMBOL_ASC','SYMBOL_DESC']:assert read(OUT/f'{book.lower()}_{c.lower()}_{p.lower()}.csv')==[x for x in rows if x['book']==book and x['cost']==c and x['priority']==p];counts['individual_case_files']+=1
  pmap={(t['case'],t['symbol'],t['entry']):t for t in parent}
  for t in ledger:
   p=pmap[t['case'],t['symbol'],t['entry']];assert t['exit_year']==p['exit'][:4] and t['net_pnl']==p['net'];assert (t['cross_calendar_year']=='True')==(p['entry'][:4]!=p['exit'][:4]);counts['parent_trade_assignments']+=1
  assert max(int(x['closed_trades']) for x in rows)==4
 verify_pins(pins);record=dict(status='PASS',counts=dict(counts),preserved_parent_source_code_pins=len(pins),engine_rerun=False,strategy_rules_changed=False);atomic_json(OUT/'verification.json',record);print(json.dumps(record))
if __name__=='__main__':
 with localcontext(context()):main()
