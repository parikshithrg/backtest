#!/usr/bin/env python3
"""Descriptive common profitable exit-year classification; no trading selection."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import csv,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import atomic_json,verify_pins
from backtests.execution_terms import context
SRC=ROOT/'outputs/zerodha-allin-yearly-v1';BASE=ROOT/'outputs/zerodha-cash-availability-v1';OUT=ROOT/'outputs/zerodha-allin-multiyear-v1'
CASES=[('CENTRAL','SYMBOL_ASC'),('CENTRAL','SYMBOL_DESC'),('HEAVY','SYMBOL_ASC'),('HEAVY','SYMBOL_DESC')]
def read(p):return list(csv.DictReader(Path(p).open()))
def load(p):return json.loads(Path(p).read_text())
def write(name,rows):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else []);w.writeheader();w.writerows(rows)
def table(h,rr):return '\n'.join(['| '+' | '.join(h)+' |','| '+' | '.join(['---']*len(h))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rr])+'\n'
def money(x):return f'{D(x):+,.2f}'
def pf(x):return f'{D(x):.2f}' if x and x!='INF' else x or '—'
def main():
 pins=load(OUT/'preservation_pins.json');verify_pins(pins);assert load(SRC/'verification.json')['status']=='PASS';yr=read(SRC/'all_stock_year_results.csv');full=[r for r in read(BASE/'stock_results.csv') if r['allocation_mode']=='ALL_IN_25K'];trades=read(BASE/'closed_trade_ledger.csv');trades=[r for r in trades if r['allocation_mode']=='ALL_IN_25K'];index={(x['book'],x['symbol'],x['year'],x['cost'],x['priority']):x for x in yr};fullindex={(x['book'],x['symbol'],x['cost'],x['priority']):x for x in full};groups=defaultdict(list)
 for t in trades:groups[t['book'],t['symbol'],t['cost'],t['priority']].append(t)
 output=[];cellrows=[];selectedyears=[];selectedtrades=[]
 for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
  for symbol in sorted({r['symbol'] for r in full if r['book']==book}):
   sets=[];totals=[];row=dict(book=book,symbol=symbol)
   for cost,priority in CASES:
    own=[index[book,symbol,y,cost,priority] for y in ['2024','2025','2026']];profitable={x['year'] for x in own if int(x['closed_trades'])>0 and D(x['net_profit_INR'])>0};sets.append(profitable);f=fullindex[book,symbol,cost,priority];totals.append(D(f['closed_net_pnl']));key=cost+'_'+priority.removeprefix('SYMBOL_')
    row.update({key+'_profitable_years':','.join(sorted(profitable)),key+'_full_PF':f['individual_stock_profit_factor'],key+'_full_trades':f['closed_trades'],key+'_full_net':f['closed_net_pnl'],key+'_ending_open':f['ending_position']})
    cellrows.append(dict(book=book,symbol=symbol,cost=cost,priority=priority,profitable_exit_years=','.join(sorted(profitable)),profitable_year_count=len(profitable),full_profit_factor=f['individual_stock_profit_factor'],full_closed_trades=f['closed_trades'],full_closed_net=f['closed_net_pnl'],ending_open_position=f['ending_position'],small_sample=int(f['closed_trades'])<20,source_flags=f['source_flags']))
   common=set.intersection(*sets);fullpositive=all(x>0 for x in totals);commonmulti=len(common)>=2;primary=commonmulti and fullpositive;allactive_nonnegative=all(D(index[book,symbol,y,c,p]['net_profit_INR'])>=0 for y in ['2024','2025','2026'] for c,p in CASES);alternative=all(len(x)>=2 for x in sets) and fullpositive;completed=len(common&{'2024','2025'})>=2;fullcounts=[int(fullindex[book,symbol,c,p]['closed_trades']) for c,p in CASES]
   row.update(common_profitable_exit_years=','.join(sorted(common)),common_profitable_year_count=len(common),full_net_positive_all_four=fullpositive,primary_multiple_year_match=primary,no_losing_annual_cell=allactive_nonnegative,primary_and_no_losing_annual_cell=primary and allactive_nonnegative,atleast_two_profitable_years_each_case_even_if_not_same=alternative,positive_both_completed_years_all_four=completed,depends_on_partial_2026=primary and not completed,minimum_full_sample=min(fullcounts),maximum_full_sample=max(fullcounts),all_full_samples_below20=all(n<20 for n in fullcounts),any_ending_open=any(fullindex[book,symbol,c,p]['ending_position']=='True' for c,p in CASES),sample_flag='SMALL_SAMPLE' if any(fullcounts) else 'NO_CLOSED_TRADES',classified_after_outcomes=True,trading_admission=False,source_flags=fullindex[book,symbol,'CENTRAL','SYMBOL_ASC']['source_flags'])
   # Same stock/cost priority outcomes can be identical; do not count them
   # as independent replications merely because four case labels exist.
   signature=lambda tt:sorted((t['entry'],t['exit'],t['quantity_at_entry'],t['quantity_at_exit'],t['entry_price'],t['exit_price'],t['fees'],t['net']) for t in tt)
   row['same_trade_ledger_between_priorities_both_costs']=all(signature(groups[book,symbol,c,'SYMBOL_ASC'])==signature(groups[book,symbol,c,'SYMBOL_DESC']) for c in ['CENTRAL','HEAVY'])
   output.append(row)
   if primary:
    selectedyears.extend(index[book,symbol,y,c,p] for y in ['2024','2025','2026'] for c,p in CASES)
    selectedtrades.extend(t for t in trades if t['book']==book and t['symbol']==symbol)
 write('all_stock_classifications.csv',output);write('all_stock_case_results.csv',cellrows);primary=[x for x in output if x['primary_multiple_year_match']];write('common_year_matches.csv',primary);write('common_year_matches_yearly.csv',selectedyears);write('common_year_matches_trades.csv',selectedtrades);alternative=[x for x in output if x['atleast_two_profitable_years_each_case_even_if_not_same'] and not x['primary_multiple_year_match']];write('nonmatching_years_near_cases.csv',alternative)
 counts={}
 for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
  rr=[x for x in output if x['book']==book];counts[book]=dict(stocks=500,full_positive_all_four=sum(x['full_net_positive_all_four'] for x in rr),common_two_year_matches=sum(x['primary_multiple_year_match'] for x in rr),same_with_no_negative_year=sum(x['primary_and_no_losing_annual_cell'] for x in rr),profitable_both_completed_years=sum(x['positive_both_completed_years_all_four'] for x in rr),alternative_each_case_two_years=sum(x['atleast_two_profitable_years_each_case_even_if_not_same'] for x in rr))
 text='''# Stocks profitable across multiple years — corrected fee-inclusive capital case

**Two stocks match in the nonpositive sector RS setup: GLAND and WHIRLPOOL. The sector-200 leadership comparator has one match: ZENSARTECH. All are small samples, and all depend on partial2026 for the second common profitable exit year.** None is profitable in both completed2024and2025exit years across allfourcases.

Read-only classification of existing ALL_IN_25K results:₹1,00,000initialcash,₹25,000maximumentryoutlayincludingcharges,max4positions,correctedbroker-guidedcash,unchangedsetups/20-50cross/sector200/leadership/5%stop/10%target/exits/fees/slippage and both symbol priorities. No strategy run, parameter adjustment, new stock admission or future observation took place.

## Definition locked for this classification

A primary match requires **positive closed net profit with at least one close in each of the same two or more exit years, in every cost/order case**, and positive full-period closed net in every case. The four cases are CENTRAL/ASC,CENTRAL/DESC,HEAVY/ASC,HEAVY/DESC. A year with no closed trades is not profitable. Zero net is not positive. This definition is descriptive and was recorded before this classification pass, after the parent results had already been inspected; it is not a blind discovery protocol or evidence of significance.

The stricter description also requires no negative annual closed-net cell anywhere in the three-year/four-case grid. All primary matches meet it, but years without trades still do not count as profitable. Separately, a weaker definition allows different profitable years in different cases; MARUTI appears only under that weaker definition in the comparator and is not included as a common-year match.

## Universe-wide counts

'''
 text+=table(['Setup','Full period positive in all4','Same2+ profitable years in all4','Same plus no losing annual cell','Both completed2024and2025'],[(b,c['full_positive_all_four'],c['common_two_year_matches'],c['same_with_no_negative_year'],c['profitable_both_completed_years']) for b,c in counts.items()])
 text+='\n## Stock-level full-period PF, counts and net\n\nEach cell is **PF / closed trades / net₹**. The identical priority results are still shown explicitly. INF means no recorded closed losses, not reliable infinite performance.\n\n'
 cell=lambda r,k:pf(r[k+'_full_PF'])+' / '+r[k+'_full_trades']+' / '+money(r[k+'_full_net'])
 text+=table(['Setup / stock','Common profitable exit years','Central ASC','Central DESC','Heavy ASC','Heavy DESC','Sample'],[(r['book']+' / '+r['symbol'],r['common_profitable_exit_years'],*[cell(r,k) for k in ['CENTRAL_ASC','CENTRAL_DESC','HEAVY_ASC','HEAVY_DESC']],'SMALL — '+str(r['minimum_full_sample'])+'–'+str(r['maximum_full_sample'])+' closes/case') for r in primary])
 for r in primary:
  book=r['book'];symbol=r['symbol'];text+='\n## '+book+' — '+symbol+'\n\n'
  annualcell=lambda a:'— / 0 / 0.00' if int(a['closed_trades'])==0 else pf(a['profit_factor'])+' / '+a['closed_trades']+' / '+money(a['net_profit_INR'])
  text+=table(['Exit year','Central ASC','Central DESC','Heavy ASC','Heavy DESC'],[(y,*[annualcell(index[book,symbol,y,c,p]) for c,p in CASES]) for y in ['2024','2025','2026']])
  text+='\nActual trades for ascending priority (descending has the identical ledger within each cost case). These cases replay the same market history; they are **not independent repetitions or additional trade samples**.\n\n'
  text+=table(['Cost','Entry','Exit','Net₹'],[(c,t['entry'],t['exit'],money(t['net'])) for c in ['CENTRAL','HEAVY'] for t in sorted(groups[book,symbol,c,'SYMBOL_ASC'],key=lambda t:t['entry'])])
 text+='''
## What limits the finding

- GLAND has3closedtrades/case: two closes in2025 and one in2026. Its2025net includes the November2024entry closed inJanuary2025, plus a losing2025trade. This is exit-year evidence, not proof of independent profitable strategies discovered in successive years. It was open at the2024year end; no forced year-end liquidation was added.
- WHIRLPOOL has2closes/case. The2024higher-cost profit is only₹79.36; most cumulative profit is from its2026trade. No closed trades in2025 does not demonstrate profitability that year. Its2026same-day target exit retains the original daily-OHLC/immediate-sellability assumptions; it is not newly certified intraday execution.
- ZENSARTECH’s comparator match has2closes/case, one in2024andonein2026, with no2025close. It is not a match for the nonpositiveRS setup itself.
- All primary matches are flat at the final2026snapshot, with no ending unresolved source lock. Their year-end open/mark/source fields remain in the linked tables. “Flat” does not clear corporate-action, distribution, price-adjustment, membership/survivorship, publication-time or broker payout/EPI review flags.
- All qualifying annual cells have1–2closes. Full-period samples are2–3closes per case, well below the inherited20-trade administrative flag threshold. None qualifies as a statistically established stock-specific edge. Four alternative cost/priority accounts must not be added together to claim8or12independenttrades.
- Every primary match requires partial2026, ending24December. None has two positive completed calendar years under allcases. These are repeatedly inspected historical results, not freshOOS or a trading shortlist.

## Near case: MARUTI in the comparator

MARUTI has positive full-period closed net in allfourcases and two profitable years in each case, but not the same two. Allcases are positive in2024. CENTRAL/ASC is positive in2025 but negative in2026; CENTRAL/DESC has no2025closes and is positive in2026. It therefore fails the common-year definition. Its full samples are4–5closes/case, also small. Complete values are retained in nonmatching_years_near_cases.csv rather than silently broadening the definition to include it.

## Files and verification

- [All1000stock/setup classifications](all_stock_classifications.csv), including failures and full source flags.
- [All4000stock/cost/priority summaries](all_stock_case_results.csv).
- [Three common-year matches](common_year_matches.csv).
- [Matched stocks: all years/costs/priorities](common_year_matches_yearly.csv), retaining year-end open marks and small samples.
- [All matched-stock trades](common_year_matches_trades.csv).
- [Weaker nonmatching-year near cases](nonmatching_years_near_cases.csv).

Independent verification joins the classification back to the original corrected trade ledgers, parent yearly cells and whole-universe stock results; source and economic code pins are preserved. No second execution simulator or economic certification is claimed.

Requested identification complete:0remaining tasks. Original4researchroadmapitems remain conditional; prospectiveinactive;product0remaining. Collection0/4remaining=0%by milestonecount, not historical-data cleanliness. No new strategy run, feature, Git publication, paper/live trade or admission rule.
'''
 (OUT/'REPORT.md').write_text(text);verify_pins(pins);atomic_json(OUT/'summary.json',dict(status='COMPLETE_DESCRIPTIVE_CLASSIFICATION',counts=counts,primary_matches=[dict(book=r['book'],symbol=r['symbol'],common_years=r['common_profitable_exit_years'],sample_flag='SMALL_SAMPLE') for r in primary],full_universe_rows=len(output),case_rows=len(cellrows),matched_yearly_rows=len(selectedyears),matched_trade_rows=len(selectedtrades),engine_rerun=False,strategy_rules_changed=False,edge_claim=False,all_primary_matches_require_partial2026=True));print(json.dumps(load(OUT/'summary.json')))
if __name__=='__main__':
 with localcontext(context()):main()
