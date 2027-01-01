#!/usr/bin/env python3
"""Publish stock-wise results with source admission exclusions kept distinct."""
from pathlib import Path
import sys,json,gzip,csv
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import csv_write,atomic_json
from backtests.execution_terms import context
from backtests.individual_pf import trade_stats
from backtests.intraday_service import IntradayService
OUT=ROOT/'outputs/top10-marketcap-strategies-v1'
SOURCES={'LEADER_REFERENCE':('sector-index-sma200-v1','REFERENCE'),'SECTOR200_LEADER':('sector-index-sma200-v1','SETUP'),'POSITIVE_RS':('sector-positive-rs-backtest-v1','SETUP'),'NONPOSITIVE_RS':('sector-nonpositive-rs-backtest-v1','SETUP')}
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,r))+' |' for r in rows])
def pf(r):return '—' if r['individual_stock_profit_factor']=='' else 'No losses' if r['individual_stock_profit_factor']=='INF' else f"{D(r['individual_stock_profit_factor']):.2f}"
def f(v):return f'{D(v):,.2f}'
def cell(c,h):
 if c['status'].startswith('EXCLUDED'):return 'Excluded: sector history'
 mark=' †' if int(c.get('unresolved_boundary_claims',0)) or int(h.get('unresolved_boundary_claims',0)) else ''
 return f"{pf(c)} ({c['closed_trades']}) / {pf(h)} ({h['closed_trades']}){mark}"
def main():
 plan=load(OUT/'analysis_plan.json');audit=load(OUT/'independent_verification.json');assert audit['status']=='PASS'
 svc=IntradayService();intraday_flags={}
 for symbol in load(OUT/'summary.json')['tested_symbols']:
  assessment=svc.reader.assessment(symbol);packet=load(ROOT/svc.raw['symbols'][symbol]['path']);intraday_flags[symbol]=sorted(set(assessment.get('global_flags',[])+packet.get('flags',[])+[f['code'] for f in assessment['known_collection_flags']]))
 rows=read(OUT/'stock_wise_results.csv');ranks={r['symbol']:r for r in plan['ranking']['rows']};sources={};corrections=[]
 for r in rows:
  if r['strategy'] in SOURCES:
   folder,book=SOURCES[r['strategy']];key=folder,r['symbol']
   if key not in sources:sources[key]=load(ROOT/'outputs'/folder/'stocks'/f"{r['symbol']}.json.gz")
   d=sources[key];before=next(x for x in d['stock_rows'] if x['book']==book and x['path']==r['path'])
   assert str(before['closed_trades'])==r['closed_trades'];assert before['closed_net_pnl']==r['closed_net_pnl'];assert before['individual_stock_profit_factor']==r['individual_stock_profit_factor']
   r['execution_account_status']=r['status'];r['status']=before['status'];r['pf_screen_eligible']=before['pf_screen_eligible'];r['data_flags']=sorted(set(d['source_flags']+before.get('data_flags',[])));r['sector_index']=d['sector_index'] or '';r['industry']=d['industry'] or ''
   if r['execution_account_status']!=r['status']:corrections.append({k:r[k] for k in ['symbol','strategy','cost','execution_account_status','status']})
  if r['timeframe']=='5MIN':r['data_flags']=sorted(set(json.loads(r['data_flags'])+intraday_flags[r['symbol']]))
  r['sample_flag']='NO_CLOSED_TRADES' if int(r['closed_trades'])==0 else 'SMALL_SAMPLE_LT20' if int(r['closed_trades'])<20 else '20_PLUS_IS_NOT_EDGE_VALIDATION'
 csv_write(OUT/'published_stock_wise_results.csv',rows);csv_write(OUT/'admission_status_overlay.csv',corrections)
 keys=list(dict.fromkeys((r['strategy'],r['timeframe'],r['book'],r['cost']) for r in rows));missing=[]
 for strategy,tf,book,cost in keys:missing.append(dict(symbol='JIO_PLATFORMS_UNAVAILABLE',rank=3,universe_scope='PRIMARY_NSE_TOP10',strategy=strategy,timeframe=tf,book=book,cost=cost,status='EXCLUDED_NOT_IN_FROZEN_DATASET_NOT_JIOFIN',closed_trades='',individual_stock_profit_factor='',closed_net_pnl='',unresolved_boundary_claims='',terminal_open_entries='',sample_flag='NO_DATA_NOT_ZERO_TRADES'))
 csv_write(OUT/'all_ranked_slot_results.csv',rows+missing)
 lookup={(r['symbol'],r['strategy'],r['book'],r['cost']):r for r in rows};syms=load(OUT/'summary.json')['tested_symbols'];daily=list(plan['daily']['strategies']);compact=[]
 for s in syms:
  r=dict(symbol=s,rank=ranks[s]['rank'],scope=ranks[s]['scope'])
  for strategy in daily:
   for cost in ['CENTRAL','HEAVY']:
    x=lookup[s,strategy,'LONG_ONLY',cost];prefix=strategy+'_'+cost
    for k in ['individual_stock_profit_factor','closed_trades','closed_net_pnl','unresolved_boundary_claims','terminal_open_entries','status','sample_flag']:r[prefix+'_'+k]=x[k]
  compact.append(r)
 csv_write(OUT/'daily_stock_matrix.csv',compact)
 stats=[]
 for strategy,tf,book in dict.fromkeys((r['strategy'],r['timeframe'],r['book']) for r in rows):
  primary=[s for s in syms if ranks[s]['rank']<=10];both=[];clean=[];n20=[]
  for s in primary:
   c,h=[lookup[s,strategy,book,cost] for cost in ['CENTRAL','HEAVY']]
   if D(c['closed_net_pnl'])>0 and D(h['closed_net_pnl'])>0:
    both.append(s)
    if not int(c['unresolved_boundary_claims']) and not int(h['unresolved_boundary_claims']):
     clean.append(s)
     if min(int(c['closed_trades']),int(h['closed_trades']))>=20:n20.append(s)
  stats.append(dict(strategy=strategy,timeframe=tf,book=book,primary_stocks_tested=9,closed_positive_both=both,no_known_claims_also=clean,min20_also=n20,retrospective_description_not_admission=True))
 csv_write(OUT/'descriptive_stock_counts.csv',stats)
 years=[];latest=[];trades_out=[];coverage=[]
 for s in syms:
  d=load(OUT/'daily'/f'{s}.json.gz')
  for strategy in daily:
   for cost in ['CENTRAL','HEAVY']:
    es=d['details'][strategy+'_'+cost];path=cost+'_STOP_FIRST_NATIVE';ts=[t for e in es for t in e['paths'][path]['trades']];base=lookup[s,strategy,'LONG_ONLY',cost]
    for year in range(2000,2027):
     tt=[t for t in ts if t['entry']['session'][:4]==str(year)];years.append(dict(symbol=s,strategy=strategy,cost=cost,entry_year=year,scope='FIXED_CLOSED_ENTRY_COHORT_NOT_YEAR_RETURN',coverage_status=base['status'],**trade_stats(tt)))
    tt=[t for t in ts if t['entry']['session']>='2024-01-01'];latest.append(dict(symbol=s,strategy=strategy,cost=cost,period='2024_2026_PARTIAL',scope='FIXED_CLOSED_ENTRY_COHORT_RIGHT_CENSORED',**trade_stats(tt)))
    for t in ts:trades_out.append(dict(symbol=s,strategy=strategy,cost=cost,entry=t['entry']['session'],exit=t['exit']['session'],net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],fees=t['model_costs'],entry_quantity=t['entry']['quantity'],exit_quantity=t['exit']['quantity'],exit_reason=t['exit']['reason']))
  intr=load(OUT/'intraday'/s/'summary.json');st=intr['session_states'];r=intr['results'][0];coverage.append(dict(symbol=s,scope=ranks[s]['scope'],first_conditional=r['observed_start'],last_conditional=r['observed_end'],conditional_sessions=sum(v for k,v in st.items() if k.startswith('CONDITIONAL_')),excluded_sessions=sum(v for k,v in st.items() if not k.startswith('CONDITIONAL_')),states=st,account_lock_any=any(x['unresolved_claim'] for x in intr['results'])))
 csv_write(OUT/'daily_stock_year_results.csv',years);csv_write(OUT/'daily_recent_results.csv',latest);csv_write(OUT/'daily_closed_trades.csv',trades_out);csv_write(OUT/'intraday_coverage.csv',coverage)
 lr={(r['symbol'],r['strategy'],r['cost']):r for r in latest}
 lines=['# Top market-cap stocks: fixed strategy batch','', '**Completed: seven daily books and two five-minute methods with long-only, short-only and combined books, under both cost cases.** These cover six of the ten earlier strategy families. Pullback and mean reversion use the same RSI2 rule once. Four families remain unsupported; no fictional substitutes were used.','',
 '## Universe and dates','', 'Selection is a static current-size cohort, not historical top-ten membership. The secondary [Dhan snapshot](https://dhan.co/stocks/market/top-10-stocks-by-market-cap/) is dated 29 December 2026, 15:59 IST, sorted on total market capitalization for NSE-listed stocks. NSE official archive retrieval was unavailable in this session; the ranking is not independently exchange-certified. BSE-only stocks are outside this NSE cohort. Selection after the price-history end introduces retrospective membership/size bias.','',
 table(['Rank','Symbol / company','Market cap ₹ crore','Study scope'],[[r['rank'],'Jio Platforms' if r['rank']==3 else r['symbol'],f"{r['market_cap_INR_crore']:,}",'Missing from frozen data' if r['rank']==3 else r['scope']] for r in plan['ranking']['rows']]),'',
 '**Nine of the actual NSE top ten were testable. Jio Platforms is absent; JIOFIN is a different issuer and was not substituted. Kotak Bank is rank eleven and a labelled supplement, not silently promoted to the top ten.** All ten ranked slots remain in all_ranked_slot_results.csv with blank metrics for missing history.','',
 'Daily requested range: 1 January 2000–24 December 2026, or later observed episode start. Five-minute requested range: 1 January 2015–24 December 2026. Both are bounded by usable source windows; they are not complete-history certifications. Each stock/strategy has independent ₹1 lakh cash and ₹25,000 entry notional, 5% stop, 10% target, STOP_FIRST. Daily cash resets at unsupported episode boundaries; intraday cash carries across admitted sessions. No cross-stock shared portfolio return is reported.','',
 '## Rules frozen before outcomes','',table(['Daily method','Definition'],[[k,v] for k,v in plan['daily']['strategies'].items()]),'',
 table(['Five-minute method','Definition'],[[k,v] for k,v in plan['intraday']['strategies'].items()]),'',
 'Close-channel is a new close-only Turtle-inspired interpretation, not a replication of the original Turtle system. Only adjusted closes are used for daily signals; raw NSE OHLCV is used for fills. It has no ATR sizing, pyramiding or original Turtle filters. Opening-range is one fixed interpretation of short-term breakout trading, not a reconstruction of a named trader’s full method. Repeated channel highs can issue repeated flat-entry opportunities; opening-range entries require a fresh threshold crossing. No lookback, threshold, stop or target search occurred.','',
 'CENTRAL daily: 0.10% adverse slippage / five-observation cash release. HEAVY daily: 0.25% / ten observations. Intraday CENTRAL/HEAVY use 0.10%/0.25% with the same intraday cash clock. Verified delivery tariff and the existing intraday tariff are current-fee historical scenarios, not reconstructed historical contract notes. The new RSI2 cases now use the verified delivery fee kernel; old RSI releases used their original kernel and should not be compared as fee-identical.','',
 '## Daily stock-wise matrix','', '**Cell = CENTRAL PF (closed trades) / HEAVY PF (closed trades). † means at least one known unresolved entry under either cost case. Blank PF is not zero profitability.** Tables retain independent strategy coverage; they are not a matched-opportunity test of incremental edge.','']
 for subset in [daily[:4],daily[4:]]:
  lines += [table(['Stock']+subset,[[s+(' [supplement]' if ranks[s]['rank']>10 else '')]+[cell(lookup[s,k,'LONG_ONLY','CENTRAL'],lookup[s,k,'LONG_ONLY','HEAVY']) for k in subset] for s in syms]),'']
 lines += ['BHARTIARTL and LT sector books are excluded because their retained sector series lack 200 valid observations. This is a coverage exclusion, not a zero-return strategy. The published CSV overlays the original source admission status and flags on raw execution summaries. Economic metrics and ledgers are unchanged; the status overlay is recorded separately.','',
 '## Recent daily closed cohorts: 2024–2026','', 'The latest partial cohort is right-censored and excludes still-open positions. PF and counts cannot certify complete account profit.','',
 table(['Stock']+daily,[[s]+[f"{pf(lr[s,k,'CENTRAL'])} ({lr[s,k,'CENTRAL']['closed_trades']}) / {pf(lr[s,k,'HEAVY'])} ({lr[s,k,'HEAVY']['closed_trades']})" for k in daily] for s in syms]),'',
 '## Five-minute stock-wise results','', 'Same cell convention: CENTRAL PF (closed trades) / HEAVY PF (closed trades). Long/short books are independent alternatives, not positions to sum together.','']
 for strategy in ['SMA20_50_5MIN','OPENING_RANGE15']:
  lines += ['### '+strategy,'',table(['Stock','Long only','Short only','Long and short'],[[s]+[cell(lookup[s,strategy,b,'CENTRAL'],lookup[s,strategy,b,'HEAVY']) for b in ['LONG_ONLY','SHORT_ONLY','LONG_SHORT']] for s in syms]),'']
 lines += ['## What survives both costs?','', 'Counts below concern the nine available primary names; Kotak is excluded from these counts. These are retrospective closed-trade descriptions, not a historical admission screen or multiple-testing correction. Twenty trades is a sample label, not statistical validation.','',
 table(['Method / book','Positive closed P&L, both costs','Also no known claims','Also ≥20 closed trades in each'],[[r['strategy']+' / '+r['book'],len(r['closed_positive_both']),', '.join(r['no_known_claims_also']) or 'None',', '.join(r['min20_also']) or 'None'] for r in stats]),'',
 '## Interpretation and research decision','',
 '- The plain daily crossover remains closed-profitable for RELIANCE under both costs, with 71/72 closed trades and no known boundary claims. This is a useful simpler comparator, not proof of a future stock-specific edge.',
 '- RELIANCE plain-crossover 2024–2026 closes are negative: PF 0.35/0.33 on eight trades per cost, versus its positive full-history PF. A positive long-history result does not establish current persistence.',
 '- HDFCBANK, BAJFINANCE and SUNPHARMA have positive nonpositive-RS closed results, but only 8/8, 5/5 and 6/6 closed trades respectively. Do not turn those PFs into an approved stock list.',
 '- The RSI2 pullback has no primary stock with positive closed net P&L under both costs. The new close-channel rule has only BAJFINANCE among primary names positive under both, and its seven known unresolved entries per cost prevent complete-account interpretation.',
 '- Neither intraday method has a primary stock/book profitable under both costs. Isolated one-cost positives have very small samples. Keep the adverse results; do not tighten stops or change thresholds in this batch to rescue them.',
 '- The batch does not overturn the earlier universe-wide candidate assessment. Continue the frozen candidate/comparator research contract if authorized. Avoid selecting each stock’s best method from this same inspected history; all methods and outcomes belong to the trial family.', '',
 '## Coverage and unresolved limitations','',table(['Stock','Conditional five-minute sessions','Excluded sessions','First / last admitted'],[[r['symbol'],r['conditional_sessions'],r['excluded_sessions'],r['first_conditional']+' / '+r['last_conditional']] for r in coverage]),'',
 'Intraday source completeness and same-day OHL reconciliation gates use end-of-session evidence. They define a retrospective conditional sample, not a causal tradable-session selector. Higher slippage changes which modeled prices fit inside candle ranges and which entries fit budget; HEAVY is not CENTRAL trades with an extra fee deducted. Historical shortability/eligibility is unverified. Native provider adjustments remain uncertain; no range rescaling or filled gaps were introduced.','',
 'Current-universe/sector classification, index backcasts, source/calendar gaps, retrospective price adjustments, corporate-action completeness, excluded cash dividends and non-cash claims remain visible flags. Daily episode resets preclude reading summed stock profits as one funded portfolio. Closed PF excludes open and unresolved positions. Different strategy warmups and sector availability mean the cross-method cells do not share a common opportunity denominator. All historical outcomes have been viewed; no fresh OOS or statistically established edge is claimed.','',
 '## Unsupported families','']+[ '- '+x for x in plan['unsupported']]+['',
 '## Verification and reproduction','',f"Independent audit PASS: {audit['counts']}. All {audit['pins_preserved']:,} input/core/prior-result pins preserved. New signal known-answer tests and existing fee, RSI and intraday execution fixtures pass. Eighty sector/cost/stock financial paths exactly replay existing results. This is not a second independent execution engine.",'',
 'Run from the project root (runner intentionally refuses to overwrite an existing manifest):','', '```bash','PYTHONPATH=src python3 scripts/run_top10_marketcap.py','PYTHONPATH=src python3 scripts/verify_top10_marketcap.py','PYTHONPATH=src python3 scripts/report_top10_marketcap.py','```','',
 'Files: published_stock_wise_results.csv (260 enriched stock rows), all_ranked_slot_results.csv (286 including 26 missing-history slots), daily_stock_matrix.csv, daily_stock_year_results.csv, daily_recent_results.csv, daily_closed_trades.csv, intraday_coverage.csv, daily_unresolved_claims.csv, admission_status_overlay.csv, source shards, frozen plan, manifest, tests and audit. Original execution-only stock_wise_results.csv remains intact; use published_stock_wise_results.csv for admission status and full source flags.','',
 'This requested comparison batch is complete. No UI, live order or prospective activation occurred. Seven steps remain in the previously proposed edge-research sequence; this side comparison does not complete Step 2. Product 0; original collection 0/4 remaining (0% by milestone count, not clean-history percentage). The existing prospective reservation remains inactive.','']
 (OUT/'REPORT.md').write_text('\n'.join(lines));atomic_json(OUT/'publication.json',dict(status='COMPLETE_WITH_LIMITATIONS',published_rows=260,missing_history_slots=26,admission_status_overlays=len(corrections),primary_scope='NINE_AVAILABLE_OF_NSE_TOP10_PLUS_MISSING_JIO',supplement='KOTAKBANK_RANK11',best_method_selection_authorized=False,validated_edge=False));print('Report and stock-wise evidence published.')
if __name__=='__main__':
 with localcontext(context()):main()
