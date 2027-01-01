#!/usr/bin/env python3
"""Read-only exit-year publication of the fee-inclusive shared accounts."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import json,csv,gzip,sys,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import atomic_json,verify_pins
from backtests.execution_terms import context
SRC=ROOT/'outputs/zerodha-cash-availability-v1';OUT=ROOT/'outputs/zerodha-allin-yearly-v1'
def csv_write(path,rows):
 with Path(path).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else []);w.writeheader();w.writerows(rows)

def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(h,rr):return '\n'.join(['| '+' | '.join(h)+' |','| '+' | '.join(['---']*len(h))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rr])+'\n'
def fmt(x):return f'{D(x):+,.2f}'
def stats(tt):
 gain=sum((max(D(t['net_pnl']),D(0)) for t in tt),D(0));loss=sum((max(-D(t['net_pnl']),D(0)) for t in tt),D(0));return len(tt),gain,loss,str(gain/loss) if loss else 'INF' if gain else '',gain-loss

def main():
 OUT.mkdir(exist_ok=True)
 if not (OUT/'analysis_plan.json').exists():
  atomic_json(OUT/'analysis_plan.json',dict(kind='SAVED_RESULT_YEARLY_PUBLICATION',source=str(SRC.relative_to(ROOT)),allocation_mode='ALL_IN_25K',cash='100000',entry_budget_including_charges='25000',max_positions=4,years=[2024,2025,2026],books=['NONPOSITIVE_RS','SECTOR200_LEADER'],costs=['CENTRAL','HEAVY'],priorities=['SYMBOL_ASC','SYMBOL_DESC'],grouping='CLOSED_TRADE_EXIT_YEAR',year_end_positions='Actual last saved mark in each year;carrypositionsnotliquidated',small_sample='1to19closed;0distinctNO_CLOSED_TRADES;thresholdadministrativeNOTsignificance',new_strategy_trials=0,engine_rerun=False,rules_changed=False,no_cash_resets=True,partial_2026=True))
  pins=load(SRC/'manifest.json')['pins'].copy()
  for p in SRC.rglob('*'):
   if p.is_file():pins[str(p)]=sha(p)
  atomic_json(OUT/'preservation_pins.json',pins)
 pins=load(OUT/'preservation_pins.json');verify_pins(pins);assert load(SRC/'independent_verification.json')['status']=='PASS'
 cases=[c for c in read(SRC/'portfolio_cases.csv') if c['allocation_mode']=='ALL_IN_25K'];assert len(cases)==8
 sourceyears={(r['case'],r['symbol'],r['year']):r for r in read(SRC/'stock_year_results.csv') if r['allocation_mode']=='ALL_IN_25K'};sourcefull={(r['case'],r['symbol']):r for r in read(SRC/'stock_results.csv') if r['allocation_mode']=='ALL_IN_25K'}
 allrows=[];yearaccounts=[];ledgers=[]
 for c in cases:
  r=load(SRC/'cases'/f"{c['case']}.json.gz");assert r['initial_cash']=='100000' and r['allocation_notional']=='25000' and r['max_positions']==4;yearmarks={str(y):[m for m in r['marks'] if m['session'][:4]==str(y)] for y in [2024,2025,2026]};groups=defaultdict(list);holdings=defaultdict(list);previous=D(100000)
  for t in r['trades']:
   groups[t['symbol'],t['exit']['session'][:4]].append(t);holdings[t['symbol']].append(t)
   ledgers.append(dict(case=c['case'],book=c['book'],cost=c['cost'],priority=c['priority'],symbol=t['symbol'],entry=t['entry']['session'],exit=t['exit']['session'],exit_year=t['exit']['session'][:4],entry_year=t['entry']['session'][:4],net_pnl=t['net_pnl'],fees=t['model_costs'],gross_pnl=t['gross_pnl'],cross_calendar_year=t['entry']['session'][:4]!=t['exit']['session'][:4]))
  for symbol,p in r['ending_positions'].items():holdings[symbol].append(dict(entry=p['entry'],exit=None,entry_notional=p['entry_notional']))
  for year,marks in yearmarks.items():
   end=marks[-1];day=end['session'];n,g,l,pf,net=stats([t for t in r['trades'] if t['exit']['session'][:4]==year]);equity=D(end['equity']);yearaccounts.append(dict(case=c['case'],book=c['book'],cost=c['cost'],priority=c['priority'],year=year,first_observation=marks[0]['session'],last_observation=day,closed_trades=n,closed_net_pnl=net,starting_equity=previous,ending_equity=equity,account_equity_change=equity-previous,year_end_positions=end['occupied_slots'],year_end_locked=end['locked_claims'],partial_year=year=='2026'));previous=equity
   for symbol in sorted({s for case,s in sourcefull if case==c['case']}):
    tt=groups[symbol,year];n,g,l,pf,net=stats(tt);old=sourceyears[c['case'],symbol,year];assert old['individual_stock_profit_factor']==pf and int(old['closed_trades'])==n and D(old['closed_net_pnl'])==net
    full=sourcefull[c['case'],symbol];m=end['position_marks'].get(symbol);active=[t for t in holdings[symbol] if t['entry']['session']<=day and (not t['exit'] or t['exit']['session']>day)];assert len(active)==bool(m)
    pos=active[0] if active else None;openpnl=(D(m['quantity'])*D(m['close'])-D(pos['entry_notional'])-D(pos['entry']['costs']['total'])) if m else D(0)
    allrows.append(dict(book=c['book'],symbol=symbol,year=year,cost=c['cost'],priority=c['priority'],case=c['case'],initial_model_cash='100000',max_entry_outlay_including_charges='25000',max_positions=4,closed_trades=n,profit_factor=pf,pf_state=old['pf_state'],net_profit_INR=net,gross_profit_after_slippage_INR=sum((D(t['gross_pnl']) for t in tt),D(0)),closed_trade_fees_INR=sum((D(t['model_costs']) for t in tt),D(0)),winning_trades=sum(D(t['net_pnl'])>0 for t in tt),losing_trades=sum(D(t['net_pnl'])<0 for t in tt),closed_from_prior_year_entries=sum(t['entry']['session'][:4]<year for t in tt),small_sample=n<20,sample_flag='NO_CLOSED_TRADES' if n==0 else 'SMALL_SAMPLE' if n<20 else 'AT_LEAST20_NOT_PROOF_OF_EDGE',partial_year=year=='2026',year_end_observation=day,year_end_open_position=bool(m),year_end_open_entry=pos['entry']['session'] if pos else '',year_end_quantity=m['quantity'] if m else 0,year_end_mark_session=m['mark_session'] if m else '',year_end_mark_price=m['close'] if m else '',year_end_open_pnl_after_entry_fees_INR=openpnl,year_end_locked=bool(m and m['frozen']),year_end_stale_mark=bool(m and symbol in end['stale_active_mark_symbols']),full_run_ending_open_position=full['ending_position'],source_status=full['source_status'],source_flags=full['source_flags'],pnl_scope='CLOSED_EXIT_YEAR_NOT_ANNUAL_STOCK_RETURN',future_exit_fees_not_charged=True))
 allrows.sort(key=lambda x:(x['book'],x['symbol'],x['year'],x['cost'],x['priority']));csv_write(OUT/'all_stock_year_results.csv',allrows);csv_write(OUT/'portfolio_years.csv',yearaccounts);csv_write(OUT/'closed_trade_ledger.csv',ledgers)
 wide=[];index={(r['book'],r['symbol'],r['year'],r['cost'],r['priority']):r for r in allrows}
 for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
  own=[r for r in allrows if r['book']==book];csv_write(OUT/f'{book.lower()}_yearly_long.csv',own)
  for cost in ['CENTRAL','HEAVY']:
   for priority in ['SYMBOL_ASC','SYMBOL_DESC']:csv_write(OUT/f'{book.lower()}_{cost.lower()}_{priority.lower()}.csv',[r for r in own if r['cost']==cost and r['priority']==priority])
  for symbol in sorted({r['symbol'] for r in own}):
   for year in ['2024','2025','2026']:
    w=dict(book=book,symbol=symbol,year=year,partial_year=year=='2026',all_cells_small_sample=True)
    for cost in ['CENTRAL','HEAVY']:
     for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
      a=index[book,symbol,year,cost,priority];k=cost+'_'+priority.removeprefix('SYMBOL_')
      for key in ['profit_factor','closed_trades','net_profit_INR','sample_flag','year_end_open_position','year_end_open_pnl_after_entry_fees_INR','year_end_locked']:w[k+'_'+key]=a[key]
    wide.append(w)
  csv_write(OUT/f'{book.lower()}_yearly_wide.csv',[w for w in wide if w['book']==book])
 csv_write(OUT/'all_stock_year_comparison.csv',wide)
 text='''# Corrected results by stock and year — ₹1 lakh / ₹25,000 including charges

Read-only split of the eight existing ALL_IN_25K accounts:500stocks ×2setups ×2costs ×2symbolpriorities, grouped into2024,2025andpartial2026. No strategy, fee, funding, sizing or execution rule changed; no new backtest ran. Accounts carry positions, cash and profits across years. No annual cash reset or forced year-end sale.

**Each stock/year/cost/priority cell reports profit factor, closed-trade count and net profit after charges.** Closed results are assigned by exit year, including trades entered in earlier years. These figures are not that stock’s calendar-year mark-to-market return. Year-end open positions and their marked P&L are separate; future exit charges are not deducted until a sale. Portfolio equity changes are carried forward separately.

- [Candidate: all500stocks, yearly side-by-side comparison](nonpositive_rs_yearly_wide.csv).
- [Comparator: all500stocks, yearly side-by-side comparison](sector200_leader_yearly_wide.csv).
- [Both setups: complete detailed12,000rows](all_stock_year_results.csv).
- [Both setups:3,000stock/year comparison rows](all_stock_year_comparison.csv).
- [Portfolio-year closed P&L and carried equity](portfolio_years.csv).
- [Original closed trades and exit-year assignment](closed_trade_ledger.csv).

There are four separate case files per setup (CENTRAL/HEAVY × ASC/DESC), each1,500stock-yearrows. CENTRAL retains0.10%slippage;HEAVY0.25%; both retain identical corrected Zerodha-guided cash availability and verified current-fee scenarios. Capital is₹1,00,000initially, maximum₹25,000entryoutlayincludingfees, maximum4concurrentpositions, no borrowing. Both frozen setups retain20/50SMAcross,sector200leadership,stock20sectorleadership,nextopen,5%stop,10%target,bearishcross exit andSTOP_FIRST;candidate retains nonpositive sectorRS gate.

## Sample flags and dates

`NO_CLOSED_TRADES` distinguishes zero closes from losing trades; PF is blank. `SMALL_SAMPLE` flags1–19closes using the existing administrative20trade threshold, not a significance test. **Every annual cell is small or empty; maximum annual sample is4closedtrades.** INF means no recorded closed losses, not demonstrated reliability. `year_end_open_position` is that year’s actual saved final snapshot, not the2026ending flag copied backwards. Cross-year trade counts, full-run final opens, year-end locks/staleness and original source review flags are retained. 2026 ends24December and is explicitly partial.

## Candidate examples

Fixed explanatory examples include positive, losing and unfunded cells; no new selection rule. Each cell is **PF / closes / net₹**. All populated cells below are SMALL_SAMPLE; a dash is no closed trades.

'''
 cell=lambda a:('— / 0 / 0.00' if a['closed_trades']==0 else (f"{D(a['profit_factor']):.2f}" if a['profit_factor']!='INF' else 'INF')+f" / {a['closed_trades']} / {fmt(a['net_profit_INR'])}")
 for symbol in ['GLAND','WHIRLPOOL','VIJAYA','GRANULES','CASTROLIND','RELIANCE']:
  text+='\n### '+symbol+'\n\n'+table(['Exit year','Central ASC','Central DESC','Heavy ASC','Heavy DESC'],[(year,*[cell(index['NONPOSITIVE_RS',symbol,year,c,p]) for c,p in [('CENTRAL','SYMBOL_ASC'),('CENTRAL','SYMBOL_DESC'),('HEAVY','SYMBOL_ASC'),('HEAVY','SYMBOL_DESC')]]) for year in ['2024','2025','2026']])
 text+='''
## Verification and limits

Publication is independently reconciled to every original saved trade and year-end account mark; see verification.json. All original data/economic-code and corrected parent artifacts remain pinned and untouched. Full historical adjustment, corporate-action, membership/survivorship, distributions, publication-time and exact broker payout/EPI latency uncertainties remain. No freshOOS or stock-wise edge claim is made from this regrouping. See the [parent funding model report](../zerodha-cash-availability-v1/REPORT.md).

Requested yearly split complete:0remaining tasks. Four original research roadmap items remain conditional, prospective observation inactive; product0remaining. Collection0/4remaining=0%by milestonecount, not historical-data cleanliness.
'''
 (OUT/'REPORT.md').write_text(text);verify_pins(pins)
 atomic_json(OUT/'summary.json',dict(status='COMPLETE_READ_ONLY_PUBLICATION',cases=8,stocks_per_setup=500,years=3,stock_year_case_rows=len(allrows),wide_rows=len(wide),trade_rows=len(ledgers),maximum_annual_closed_trades=max(r['closed_trades'] for r in allrows),sample_counts=dict(Counter(r['sample_flag'] for r in allrows)),ordinary_year_end_position_records=sum(r['year_end_open_position'] for r in allrows),no_engine_rerun=True,rules_unchanged=True))
 print(json.dumps(load(OUT/'summary.json')))
if __name__=='__main__':
 with localcontext(context()):main()
