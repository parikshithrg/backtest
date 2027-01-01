#!/usr/bin/env python3
"""Independent all-stock classification from original corrected flat trade ledger."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import csv,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import atomic_json,verify_pins
from backtests.execution_terms import context
OUT=ROOT/'outputs/zerodha-allin-multiyear-v1';BASE=ROOT/'outputs/zerodha-cash-availability-v1';SRC=ROOT/'outputs/zerodha-allin-yearly-v1'
def read(p):return list(csv.DictReader(Path(p).open()))
def load(p):return json.loads(Path(p).read_text())
def main():
 pins=load(OUT/'preservation_pins.json');verify_pins(pins);classified=read(OUT/'all_stock_classifications.csv');cells=read(OUT/'all_stock_case_results.csv');yearly=read(SRC/'all_stock_year_results.csv');parent=[r for r in read(BASE/'closed_trade_ledger.csv') if r['allocation_mode']=='ALL_IN_25K'];full=[r for r in read(BASE/'stock_results.csv') if r['allocation_mode']=='ALL_IN_25K'];assert len(classified)==1000 and len(cells)==4000
 groups=defaultdict(list)
 for t in parent:groups[t['book'],t['symbol'],t['cost'],t['priority']].append(t)
 keys=[(c,p) for c in ['CENTRAL','HEAVY'] for p in ['SYMBOL_ASC','SYMBOL_DESC']];actual_primary=[];actual_alternative=[];counters=Counter();fullindex={(r['book'],r['symbol'],r['cost'],r['priority']):r for r in full};yearindex={(r['book'],r['symbol'],r['year'],r['cost'],r['priority']):r for r in yearly};cellindex={(r['book'],r['symbol'],r['cost'],r['priority']):r for r in cells}
 def flag(r,k,want):assert (r[k]=='True')==want,(r['book'],r['symbol'],k,want)
 with localcontext(context()):
  for r in classified:
   b,s=r['book'],r['symbol'];years={y:[] for y in ['2024','2025','2026']};positivecounts=[];totals=[];ns=[];nnegative=0
   for c,p in keys:
    ts=groups[b,s,c,p];net=sum((D(t['net']) for t in ts),D(0));totals.append(net);ns.append(len(ts));gain=sum((max(D(t['net']),D(0)) for t in ts),D(0));loss=sum((max(-D(t['net']),D(0)) for t in ts),D(0));pf=str(gain/loss) if loss else 'INF' if gain else '';annual={y:sum((D(t['net']) for t in ts if t['exit'][:4]==y),D(0)) for y in years};pos={y for y,n in annual.items() if n>0};positivecounts.append(len(pos));nnegative+=sum(n<0 for n in annual.values());prefix=c+'_'+p.removeprefix('SYMBOL_');f=fullindex[b,s,c,p];assert D(f['closed_net_pnl'])==net and int(f['closed_trades'])==len(ts);assert r[prefix+'_full_PF']==pf and int(r[prefix+'_full_trades'])==len(ts) and D(r[prefix+'_full_net'])==net;assert r[prefix+'_profitable_years']==','.join(sorted(pos));cc=cellindex[b,s,c,p];assert cc['full_profit_factor']==pf and int(cc['full_closed_trades'])==len(ts) and D(cc['full_closed_net'])==net;assert cc['source_flags']==f['source_flags'];counters['original_trade_stock_case_joins']+=1
    for y in years:
     years[y].append(annual[y]>0);yy=yearindex[b,s,y,c,p];assert D(yy['net_profit_INR'])==annual[y];assert int(yy['closed_trades'])==sum(t['exit'][:4]==y for t in ts);counters['yearly_source_joins']+=1
   common={y for y,v in years.items() if all(v)};fullpositive=all(n>0 for n in totals);primary=len(common)>=2 and fullpositive;alternative=min(positivecounts)>=2 and fullpositive;completed=all(years['2024']) and all(years['2025']);assert r['common_profitable_exit_years']==','.join(sorted(common));assert int(r['common_profitable_year_count'])==len(common)
   for k,w in [('primary_multiple_year_match',primary),('full_net_positive_all_four',fullpositive),('no_losing_annual_cell',nnegative==0),('primary_and_no_losing_annual_cell',primary and nnegative==0),('atleast_two_profitable_years_each_case_even_if_not_same',alternative),('positive_both_completed_years_all_four',completed),('depends_on_partial_2026',primary and not completed),('all_full_samples_below20',all(n<20 for n in ns))]:flag(r,k,w)
   assert int(r['minimum_full_sample'])==min(ns) and int(r['maximum_full_sample'])==max(ns);assert r['trading_admission']=='False';assert r['source_flags']==fullindex[b,s,'CENTRAL','SYMBOL_ASC']['source_flags'];assert r['any_ending_open']==str(any(fullindex[b,s,c,p]['ending_position']=='True' for c,p in keys))
   if primary:actual_primary.append((b,s));assert nnegative==0 and not completed and max(ns)<20
   if alternative and not primary:actual_alternative.append((b,s))
   counters['all_stock_classifications']+=1
  selected=read(OUT/'common_year_matches.csv');assert {(r['book'],r['symbol']) for r in selected}==set(actual_primary);assert len(selected)==len(actual_primary)==3
  pickedyears=read(OUT/'common_year_matches_yearly.csv');expected=[r for r in yearly if (r['book'],r['symbol']) in actual_primary];assert len(pickedyears)==len(expected)==36
  for r in pickedyears:assert r==yearindex[r['book'],r['symbol'],r['year'],r['cost'],r['priority']];counters['selected_year_cells']+=1
  pickedtrades=read(OUT/'common_year_matches_trades.csv');expected=[t for t in parent if (t['book'],t['symbol']) in actual_primary];assert len(pickedtrades)==len(expected)==28;signature=lambda rr:sorted(json.dumps(t,sort_keys=True) for t in rr);assert signature(pickedtrades)==signature(expected);counters['matched_trade_records']=len(expected)
  for b,s in actual_primary:
   for cost in ['CENTRAL','HEAVY']:
    asc=groups[b,s,cost,'SYMBOL_ASC'];desc=groups[b,s,cost,'SYMBOL_DESC'];fields=['entry','exit','quantity_at_entry','quantity_at_exit','entry_price','exit_price','fees','net'];sig=lambda ts:sorted(tuple(t[k] for k in fields) for t in ts);assert sig(asc)==sig(desc);counters['identical_priority_ledgers_not_independent_replicates']+=1
   assert all(fullindex[b,s,c,p]['ending_position']=='False' and fullindex[b,s,c,p]['ending_locked_claim']=='False' for c,p in keys)
  alternative_rows=read(OUT/'nonmatching_years_near_cases.csv');assert {(r['book'],r['symbol']) for r in alternative_rows}==set(actual_alternative)=={('SECTOR200_LEADER','MARUTI')}
  summary=load(OUT/'summary.json')
  for b in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
   rr=[r for r in classified if r['book']==b];expected=dict(stocks=500,full_positive_all_four=sum(r['full_net_positive_all_four']=='True' for r in rr),common_two_year_matches=sum(r['primary_multiple_year_match']=='True' for r in rr),same_with_no_negative_year=sum(r['primary_and_no_losing_annual_cell']=='True' for r in rr),profitable_both_completed_years=sum(r['positive_both_completed_years_all_four']=='True' for r in rr),alternative_each_case_two_years=sum(r['atleast_two_profitable_years_each_case_even_if_not_same']=='True' for r in rr));assert summary['counts'][b]==expected
 verify_pins(pins);v=dict(status='PASS',counts=dict(counters),preserved_source_parent_pins=len(pins),strategy_rules_changed=False,engine_rerun=False,edge_claim=False,primary_matches=actual_primary);atomic_json(OUT/'verification.json',v);print(json.dumps(v))
if __name__=='__main__':
 with localcontext(context()):main()
