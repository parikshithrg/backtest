#!/usr/bin/env python3
"""Publish corrected funding study, individual-stock and calendar-year evidence."""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal as D,localcontext
import json,csv,gzip,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import csv_write,atomic_json
from backtests.execution_terms import context
OUT=ROOT/'outputs/zerodha-cash-availability-v1'
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(name):return list(csv.DictReader((OUT/name).open()))
def money(x):return f'{D(x):+,.2f}'
def pf(x):return f'{D(x):.2f}' if x and x!='INF' else x or '—'
def table(h,rr):return '\n'.join(['| '+' | '.join(h)+' |','| '+' | '.join(['---']*len(h))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rr])+'\n'
def main():
 audit=load(OUT/'independent_verification.json');assert audit['status']=='PASS';cases=read('portfolio_cases.csv');stocks=read('stock_results.csv');summary=load(OUT/'summary.json');annual=[];ledger=[];openrows=[];credits=[];changes=[];wide=[]
 parent=list(csv.DictReader((ROOT/'outputs/nonpositive-rs-shared-2024-v1/portfolio_cases.csv').open()));parentmap={r['case']:r for r in parent}
 for c in cases:
  r=load(OUT/'cases'/f"{c['case']}.json.gz");previous=D(100000);closed=D(0);opened=D(0)
  for year in [2024,2025,2026]:
   mm=[m for m in r['marks'] if m['session'][:4]==str(year)];end=mm[-1];tt=[t for t in r['trades'] if t['exit']['session'][:4]==str(year)];net=sum((D(t['net_pnl']) for t in tt),D(0));equity=D(end['equity']);annual.append(dict(case=c['case'],allocation_mode=c['allocation_mode'],book=c['book'],cost=c['cost'],priority=c['priority'],year=year,starting_equity=previous,ending_equity=equity,account_change=equity-previous,closed_trades=len(tt),closed_net=net,partial_year=year==2026));previous=equity
  for t in r['trades']:
   closed+=D(t['net_pnl']);ledger.append(dict(case=c['case'],allocation_mode=c['allocation_mode'],book=c['book'],cost=c['cost'],priority=c['priority'],symbol=t['symbol'],entry=t['entry']['session'],exit=t['exit']['session'],quantity_at_entry=t['entry']['quantity'],quantity_at_exit=t['exit']['quantity'],entry_price=t['entry']['price'],exit_price=t['exit']['price'],gross_after_slippage=t['gross_pnl'],fees=t['model_costs'],net=t['net_pnl'],exit_reason=t['exit']['reason'],credit_category=t['exit']['credit']['category'],immediate_sale_reuse=t['exit']['credit']['immediate_reuse'],deferred_sale_reuse=t['exit']['credit']['deferred_reuse'],release_due=t['exit']['credit']['due_session']))
  for symbol,p in r['ending_positions'].items():
   m=r['marks'][-1]['position_marks'][symbol];net=D(m['quantity'])*D(m['close'])-D(p['entry_notional'])-D(p['entry']['costs']['total']);opened+=net;openrows.append(dict(case=c['case'],symbol=symbol,entry=p['entry']['session'],quantity=p['quantity'],mark_price=m['close'],mark_session=m['mark_session'],open_pnl_after_entry_fees=net,future_exit_fee_not_charged=True,frozen=p['frozen']))
  assert closed+opened==D(c['full_reference_account_change'])
  for f in r['fills']:
   if f['side']=='sell':credits.append(dict(case=c['case'],symbol=f['symbol'],sale=f['session'],**f['credit']))
  if c['allocation_mode']=='NOTIONAL_25K':
   p=parentmap[f"{c['book']}_{c['cost']}_{c['priority']}"];changes.append(dict(book=c['book'],cost=c['cost'],priority=c['priority'],old_closed_trades=p['closed_trades'],new_closed_trades=c['closed_trades'],old_closed_net=p['closed_net_profit_INR'],new_closed_net=c['closed_net_profit_INR'],old_account_change=p['full_reference_account_change'],new_account_change=c['full_reference_account_change'],change_from_funding_correction=D(c['full_reference_account_change'])-D(p['full_reference_account_change']),same_sizing=True))
 for mode in ['NOTIONAL_25K','ALL_IN_25K']:
  for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
   for symbol in sorted({s['symbol'] for s in stocks}):
    own=[s for s in stocks if s['allocation_mode']==mode and s['book']==book and s['symbol']==symbol];assert len(own)==4;row=dict(allocation_mode=mode,book=book,symbol=symbol,positive_net_all_four=all(D(s['closed_net_pnl'])>0 for s in own),min_sample=min(int(s['closed_trades']) for s in own),max_sample=max(int(s['closed_trades']) for s in own),min_closed_net=min(D(s['closed_net_pnl']) for s in own),small_sample=any(int(s['closed_trades'])<20 for s in own),source_flags=own[0]['source_flags'],no_selection_or_edge_claim=True)
    for s in own:
     k=s['cost']+'_'+s['priority'].removeprefix('SYMBOL_');row.update({k+'_trades':s['closed_trades'],k+'_PF':s['individual_stock_profit_factor'],k+'_net':s['closed_net_pnl'],k+'_open':s['ending_position'],k+'_locked':s['ending_locked_claim']})
    wide.append(row)
 for name,rr in [('portfolio_years.csv',annual),('closed_trade_ledger.csv',ledger),('ending_positions.csv',openrows),('sale_credit_ledger.csv',credits),('old_vs_corrected_cash.csv',changes),('stock_comparison_wide.csv',wide)]:csv_write(OUT/name,rr)
 text='''# Zerodha-guided cash availability: unchanged sector-trend setups

**The 5/10-stock-session delays were operational stress assumptions, not Zerodha settlement rules.** They should not have served as the realistic funding baseline. The old runs and their stress-contract retirement result remain intact. This separately registered correction uses the same broker-guided funding rules for CENTRAL and HEAVY. The unchanged candidate is positive in all corrected cost/priority cases, materially changing the earlier realistic-deployability assessment; it is still not a validated stock-wise edge.

## Verified broker rules and model implementation

| Sale type | Broker-guided reuse implemented |
| --- | --- |
| Settled demat holdings, before 7 October 2024 | 80% of gross sale value less full sale fee immediately; remainder next settlement day |
| Settled demat holdings, from 7 October 2024 | Full net proceeds immediately |
| T1 / unsettled purchase holdings | No immediate sale-credit reuse; defer to next settlement after sale |
| Same-day round trip | Recover entry outlay after net losses/charges immediately; defer positive net trading profit |
| Settlement-holiday sale | Conservatively defer full net sale proceeds to next settlement day |

Sources: [Zerodha effective-date and T1 rules](https://support.zerodha.com/category/trading-and-markets/margins/margin-leverage-and-product-and-order-types/articles/sell-holdings-credit), [T1/BTST and holiday restrictions](https://support.zerodha.com/category/trading-and-markets/general-kite/kite-holdings/articles/t1-holdings-proceeds), [intraday principal versus profit](https://support.zerodha.com/category/trading-and-markets/margins/margin-leverage-and-product-and-order-types/articles/upfront-margin-requirements). This is trading buying power; withdrawal availability is different.

The common calendar uses [NCL T+1 working-day rules](https://www.nseclearing.in/introduction), annual settlement calendars [2024](https://nsearchives.nseindia.com/content/circulars/CMPT59922.pdf), [2025](https://nsearchives.nseindia.com/content/circulars/CMPT65916.pdf), [2026](https://nsearchives.nseindia.com/content/circulars/CMPT71904.pdf), the [September 2024 amendment](https://nsearchives.nseindia.com/content/circulars/CMPT63955.pdf), [September 2025 amendment](https://nsearchives.nseindia.com/content/circulars/CMPT70039.pdf), and preserved documented trading closures. It excludes weekends. It no longer depends on whether an individual stock happens to have a subsequent bar.

**Execution limits:** this is broker-guided, not a reproduction of historical broker statements or all monthly settlement-number/payout timestamps. Entry stock is treated as unsettled through its modeled settlement day. Deferred cash becomes spendable at the next modeled opening on/after its due date; actual payout timing and EPI processing latency are not independently certified. All opening exits precede opening entries; later intraday sales cannot fund earlier opens. Settlement-holiday reuse is conservative. Historical short delivery/auction and bonus-unit demat delays remain unresolved original execution assumptions; no strategy exit was delayed or changed to conceal those limits.

## Frozen strategy and explicit capital cases

Both setups, all 500 current-universe stocks, 1 January 2024 flat account through 24 December 2026 (partial), same pre-2024 warmup and exact saved pre-entry eligibility. Stock20/50 SMA cross; sector above200SMA; stock20return above sector20return; candidate adds nonpositive sector20 RS versus Nifty. Next observed open; 5% stop,10% target,bearish-cross exit,STOP_FIRST,NATIVE. No selection, parameter search, borrowing, mid-study resets, data repairs or feature expansion.

The requested ₹1 lakh / ₹25,000 / four-stock case was already the existing capital contract. We retain it and add an explicit fee-inclusive allocation case:

| Case | Cash | Entry cap | Slots | Sizing |
| --- | --- | --- | --- | --- |
| NOTIONAL_25K | ₹1,00,000 | ₹25,000 purchase value; charges extra | Maximum4 | Existing prior-close whole-share sizing, including original opening-gap cap |
| ALL_IN_25K | ₹1,00,000 | ₹25,000 including entry charges | Maximum4 | Same prior-close quantity upper bound; reduce whole shares only if required by fee-inclusive cap; retain original gap-cap rejection |

Four positions are possible, not compulsory. Signals, losses, fees, gaps and unavailable buying power can leave fewer. It is an entry-allocation cap, not continual rebalancing of winners or a ban on market-value growth above ₹25,000. The main NOTIONAL comparison changes funding only; the additional ALL_IN case explicitly changes the entry budget interpretation. CENTRAL retains0.10% adverse slippage; HEAVY0.25%; same verified current Zerodha/NSE fee tariff as before, applied as a historical scenario. Legacy scenario credit_delay fields are preserved as provenance but ignored by this adapter.

## Actual account results

Amounts in rupees; closed net includes fees and slippage. Account change additionally includes ordinary open marks after entry fees, with no future exit fee. No pooled PF is used for stock selection.

'''
 for mode in ['NOTIONAL_25K','ALL_IN_25K']:
  text+='\n### '+mode+'\n\n'
  text+=table(['Setup','Cost','Priority','Closed n','Closed net₹','Account change₹','Max DD%','Open / locked','Max slots'],[(c['book'],c['cost'],c['priority'].removeprefix('SYMBOL_'),c['closed_trades'],money(c['closed_net_profit_INR']),money(c['full_reference_account_change']),f"{D(c['max_drawdown_pct_reference']):.2f}",c['ending_positions']+' / '+c['locked_claims'],c['max_occupied_slots']) for c in cases if c['allocation_mode']==mode])
 text+='\n## Change versus the preserved stress-funding results\n\nSame strategy, universe, capital, entry sizing and fees; only credit availability changed. This is a model correction, not new OOS.\n\n'
 text+=table(['Setup','Cost','Order','Old closed net','Corrected closed net','Old account change','Corrected account change'],[(x['book'],x['cost'],x['priority'].removeprefix('SYMBOL_'),money(x['old_closed_net']),money(x['new_closed_net']),money(x['old_account_change']),money(x['new_account_change'])) for x in changes])
 text+='\n## Stock-wise results under both costs and priorities\n\nThe complete [wide comparison](stock_comparison_wide.csv) contains all500stocks × bothsetups × bothallocationcases, with separate PF, closed count, net and ending-position flags for allfour cost/priority combinations. The [long table](stock_results.csv) has8,000rows and source flags. [Yearly stock results](stock_year_results.csv) contain24,000rows. No-trade cells are not zero expectancy; INF means no recorded closed losses, not strong statistical evidence.\n\n'
 for mode in ['NOTIONAL_25K','ALL_IN_25K']:
  ww=[w for w in wide if w['allocation_mode']==mode and w['book']=='NONPOSITIVE_RS'];positive=[w for w in ww if w['positive_net_all_four']];assert len(positive)==31
  text+='\n### Candidate '+mode+' — descriptive examples\n\n31stocks have positive closed net in allfour corrected cost/priority cases; **every individual stock/case has at most five closes**. This is an inspected-history description, not an admission list. Examples below are sorted by minimum net across the four cells; all500 names remain in the CSV. Each cell is **PF / closes / net₹**.\n\n'
  shown=sorted(positive,key=lambda w:-w['min_closed_net'])[:10]
  cell=lambda w,k:pf(w[k+'_PF'])+' / '+w[k+'_trades']+' / '+money(w[k+'_net'])
  text+=table(['Stock','Central ASC','Central DESC','Heavy ASC','Heavy DESC'],[(w['symbol'],*[cell(w,k) for k in ['CENTRAL_ASC','CENTRAL_DESC','HEAVY_ASC','HEAVY_DESC']]) for w in shown])
 text+='\n### Adverse stock examples — fee-inclusive candidate\n\nLargest negative minimum net across the same four cells, with no omission of adverse outcomes. All samples remain small.\n\n'
 ww=[w for w in wide if w['allocation_mode']=='ALL_IN_25K' and w['book']=='NONPOSITIVE_RS'];text+=table(['Stock','Central ASC','Central DESC','Heavy ASC','Heavy DESC'],[(w['symbol'],*[cell(w,k) for k in ['CENTRAL_ASC','CENTRAL_DESC','HEAVY_ASC','HEAVY_DESC']]) for w in sorted(ww,key=lambda w:w['min_closed_net'])[:10]])
 text+='\n## Candidate yearly closed results — fee-inclusive case\n\nEach cell is closed count / net₹ by exit year. Full portfolio year-to-year equity carries forward separately in [portfolio_years.csv](portfolio_years.csv); 2026 is partial.\n\n'
 text+=table(['Year','Central ASC','Central DESC','Heavy ASC','Heavy DESC'],[(y,*[next(str(a['closed_trades'])+' / '+money(a['closed_net']) for a in annual if a['year']==y and a['book']=='NONPOSITIVE_RS' and a['allocation_mode']=='ALL_IN_25K' and a['cost']==cost and a['priority']==priority) for cost,priority in [('CENTRAL','SYMBOL_ASC'),('CENTRAL','SYMBOL_DESC'),('HEAVY','SYMBOL_ASC'),('HEAVY','SYMBOL_DESC')]]) for y in [2024,2025,2026]])
 text+='''
## Decision and remaining limitations

Both budget interpretations pass the unchanged administrative comparison criteria under the corrected funding model: **CONTINUE_TO_FUTURE_PROTOCOL_DESIGN_ONLY**. This supersedes interpreting the old cash-stress failure as a realistic-broker rejection. The old stress run and its own RETIRE_SETUP_CANDIDATE result remain valid records under that old contract. We have not chosen DESC retrospectively. Corrected candidate account changes still differ substantially between orders, so allocation sensitivity remains.

This is not a stock-wise edge claim: samples are1–5closes, historical outcomes have been repeatedly inspected, no freshOOS was created, and 31positive names are not a trade recommendation. Current-universe survivorship, price adjustment/corporate action, source/publication and distribution reviews persist. All16accounts have0known source-boundary locks and0stale final active marks;40ordinaryopenrecords across alternative accounts are explicitly marked, not forced closed. Their future exit fees and outcomes remain unknown.

No new product feature, live/paper activation or automatic new experiment is authorized. Requested reruns are complete (0remaining). Four original research roadmap items remain conditional; prospective observation remains inactive. Product0remaining; collection0/4remaining =0%by milestonecount, not a clean-history percentage.

## Validation and reproducibility

16known-answer tests passed: effective-date80/100% switch, BTST, intraday principal/profit, bank holidays, amendments, unknown-calendar rejection, four affordable allocations, no later-intraday funding of an earlier open, fee reclassification and AST proof that only cash-policy/optional budget transforms differ from the preserved adapter. Independent audit checked all500originalsources,7,348exactparentadmissionflags,2,890causalentries and entry-phase funding,5,740fees,2,850sale-credit/trade accounts,11,856dailycash/unit/markstates,8,000stockPF/count/netrows and24,000stockyears. All9,240manifestpins remain preserved. The independent cash replay does not constitute a second independent execution simulator or authenticate all historical economic inputs.

[Analysis plan](analysis_plan.json) · [Source register](sources/source_register.json) · [Calendar](settlement_calendar.json) · [Trade ledger](closed_trade_ledger.csv) · [Sale-credit ledger](sale_credit_ledger.csv) · [Ordinary opens](ending_positions.csv) · [Audit](independent_verification.json)
'''
 (OUT/'REPORT.md').write_text(text)
 # Independent publication sums, separate from generated prose.
 for c in cases:
  aa=[a for a in annual if a['case']==c['case']];assert len(aa)==3;assert sum((a['account_change'] for a in aa),D(0))==D(c['full_reference_account_change']);assert sum((a['closed_net'] for a in aa),D(0))==D(c['closed_net_profit_INR'])
 assert len(wide)==2000 and len(ledger)==2850 and len(credits)==2850 and len(openrows)==40
 atomic_json(OUT/'publication_checks.json',dict(status='PASS',wide_stock_rows=len(wide),trade_rows=len(ledger),credit_rows=len(credits),ordinary_open_rows=len(openrows),portfolio_year_rows=len(annual),requested_reruns_remaining=0))
 print('Published report and full stock-wise/trade/year/credit tables; publication sums PASS')
if __name__=='__main__':
 with localcontext(context()):main()
