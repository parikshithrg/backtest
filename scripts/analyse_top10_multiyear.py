#!/usr/bin/env python3
"""Descriptive persistence audit; no resimulation or trading admission."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import defaultdict,Counter
import sys,csv,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import csv_write,atomic_json,verify_pins
from backtests.execution_terms import context
SRC=ROOT/'outputs/top10-yearly-results-v1';OUT=ROOT/'outputs/top10-multiyear-stability-v1'
def load(p):return json.loads(Path(p).read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def period_metrics(rows):
 with localcontext(context()):
  visible=[r for r in rows if r['closed_trades']!=''];g=sum((D(r['closed_gains_INR']) for r in visible),D(0));l=sum((D(r['closed_losses_INR']) for r in visible),D(0));n=sum(int(r['closed_trades']) for r in visible)
  return dict(profit_factor=str(g/l) if l else 'INF' if g else '',closed_trades=n if visible else '',net_profit_INR=str(g-l) if visible else '',closed_gains_INR=str(g) if visible else '',closed_losses_INR=str(l) if visible else '',sample_flag='NO_PERFORMANCE_ESTIMATE' if not visible else 'NO_CLOSED_TRADES' if not n else 'SMALL_SAMPLE_LT20' if n<20 else '20_PLUS_NOT_VALIDATION',source_observed_years=sum(int(r.get('observed_source_sessions') or 0)>0 for r in rows),conditional_coverage_years=sum(r['coverage_state']=='CONDITIONAL_OBSERVED_COVERAGE' for r in rows),closed_trade_years=sum(int(r['closed_trades'])>0 for r in visible),no_performance_years=len(rows)-len(visible))
def positive(m):return int(m['closed_trades'] or 0)>0 and D(m['net_profit_INR'] or 0)>0
def year_state(c,h):
 if not int(c['closed_trades'] or 0) or not int(h['closed_trades'] or 0):return 'NOT_ACTIVE_BOTH_COSTS'
 a,b=D(c['net_profit_INR']),D(h['net_profit_INR'])
 return 'POSITIVE_BOTH' if a>0 and b>0 else 'NEGATIVE_BOTH' if a<0 and b<0 else 'ZERO_OR_COST_SENSITIVE'
def classify(periods,positive_years):
 multi=len(positive_years)>=2;continuity=multi and all(positive(periods[p,c]) for p in ['EARLIER','RECENT'] for c in ['CENTRAL','HEAVY']);recent=[y for y in positive_years if y>=2024]
 return dict(multiple_profitable_years_both=multi,positive_earlier_and_recent_both=continuity,recent_multi_year_repeatability=continuity and len(recent)>=2,all_2024_2025_2026_positive_both=set([2024,2025,2026])<=set(positive_years))
def analyse(rows,basis):
 groups=defaultdict(list)
 for r in rows:groups[r['symbol'],r['strategy'],r['book']].append(r)
 findings=[];periodrows=[];yearrows=[]
 for (symbol,strategy,book),rs in groups.items():
  first=rs[0];costyears={(r['cost'],int(r['year'])):r for r in rs};years=sorted({int(r['year']) for r in rs});periods={};states={}
  for p,keep in [('EARLIER',lambda y:y<=2023),('RECENT',lambda y:y>=2024),('FULL',lambda y:True)]:
   for cost in ['CENTRAL','HEAVY']:
    xx=[r for r in rs if r['cost']==cost and keep(int(r['year']))];m=period_metrics(xx);periods[p,cost]=m
    periodrows.append(dict(symbol=symbol,rank=first['rank'],universe_scope=first['universe_scope'],timeframe=first['timeframe'],strategy=strategy,book=book,basis=basis,period=p,cost=cost,**m))
  for y in years:
   c,h=costyears['CENTRAL',y],costyears['HEAVY',y];state=year_state(c,h);states[y]=state
   yr=dict(symbol=symbol,rank=first['rank'],universe_scope=first['universe_scope'],timeframe=first['timeframe'],strategy=strategy,book=book,basis=basis,year=y,comparison=state)
   for cost,r in [('central',c),('heavy',h)]:
    for field in ['profit_factor','closed_trades','net_profit_INR','coverage_state','flags','open_positions_at_period_end','unresolved_positions_at_period_end','snapshot_unresolved_positions','snapshot_terminal_open_positions','source_data_flags']:yr[cost+'_'+field]=r[field]
   yearrows.append(yr)
  good=[y for y,v in states.items() if v=='POSITIVE_BOTH'];bad=[y for y,v in states.items() if v=='NEGATIVE_BOTH'];sensitive=[y for y,v in states.items() if v=='ZERO_OR_COST_SENSITIVE'];active=[y for y,v in states.items() if v!='NOT_ACTIVE_BOTH_COSTS'];cls=classify(periods,good)
  row=dict(symbol=symbol,rank=int(first['rank']),universe_scope=first['universe_scope'],timeframe=first['timeframe'],strategy=strategy,book=book,basis=basis,**cls,positive_years_both=good,positive_earlier_years_both=[y for y in good if y<=2023],positive_recent_years_both=[y for y in good if y>=2024],negative_years_both=bad,cost_sensitive_or_zero_years=sensitive,active_years_both=active,positive_year_count=len(good),earlier_positive_year_count=sum(y<=2023 for y in good),recent_positive_year_count=sum(y>=2024 for y in good),active_year_count=len(active),source_account_status=first['source_account_status'],source_data_flags=first['source_data_flags'])
  flags=[]
  for (p,cost),m in periods.items():
   for k,v in m.items():row[p.lower()+'_'+cost.lower()+'_'+k]=v
   if p in ['EARLIER','RECENT'] and m['sample_flag']!='20_PLUS_NOT_VALIDATION':flags.append(p+'_'+cost+'_'+m['sample_flag'])
  for cost in ['CENTRAL','HEAVY']:
   end=costyears[cost,2026];pre=costyears[cost,2023]
   for field in ['snapshot_unresolved_positions','snapshot_terminal_open_positions']:
    row[cost.lower()+'_'+field]=end[field]
    if int(end[field] or 0):flags.append(cost+'_'+field.upper()+'_'+end[field])
   for p,x in [('earlier_end',pre),('recent_end',end)]:
    for field in ['open_positions_at_period_end','unresolved_positions_at_period_end']:row[cost.lower()+'_'+p+'_'+field]=x[field]
   small=[y for y in years if 0<int(costyears[cost,y]['closed_trades'] or 0)<20];row[cost.lower()+'_small_sample_years']=small
  if symbol=='JIO_PLATFORMS_UNAVAILABLE':flags.append('MISSING_HISTORY_NOT_ZERO_PERFORMANCE')
  if first['universe_scope']!='PRIMARY_NSE_TOP10':flags.append('SUPPLEMENTAL_RANK11_NOT_PRIMARY')
  flags+=['PARTIAL_2026_THROUGH_DEC24','DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION','CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN','NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS']
  row['flags']=';'.join(flags);findings.append(row)
 return sorted(findings,key=lambda r:(r['rank'],r['timeframe'],r['strategy'],r['book'])),periodrows,yearrows
def primary(r):return r['universe_scope']=='PRIMARY_NSE_TOP10' and r['symbol']!='JIO_PLATFORMS_UNAVAILABLE'
def pending_free(r):return all(int(r[c+'_snapshot_unresolved_positions'] or 0)==0 for c in ['central','heavy'])
def no_unclosed(r):return pending_free(r) and all(int(r[c+'_snapshot_terminal_open_positions'] or 0)==0 for c in ['central','heavy'])
def pf(v):return '—' if v=='' else '∞' if v=='INF' else f'{D(v):.2f}'
def pm(r,p,c):
 k=p+'_'+c+'_';n=r[k+'closed_trades'];return '—' if n=='' else f"{pf(r[k+'profit_factor'])} / {n} / {D(r[k+'net_profit_INR']):,.2f}"
def table(head,rows):return '\n'.join(['| '+' | '.join(head)+' |','|'+'|'.join(['---']*len(head))+'|']+['| '+' | '.join(map(str,r))+' |' for r in rows])
def identifier(r):return r['symbol']+' / '+r['strategy']+(' / '+r['book'] if r['timeframe']=='5MIN' else '')
def detail_table(rows):return table(['Stock / strategy','Earlier C: PF/n/net ₹','Earlier H: PF/n/net ₹','2024–26 C: PF/n/net ₹','2024–26 H: PF/n/net ₹','Positive recent years, both costs','Snapshot unresolved C/H; terminal open C/H'],[[identifier(r),pm(r,'earlier','central'),pm(r,'earlier','heavy'),pm(r,'recent','central'),pm(r,'recent','heavy'),', '.join(map(str,r['positive_recent_years_both'])) or 'None',f"{r['central_snapshot_unresolved_positions']}/{r['heavy_snapshot_unresolved_positions']}; {r['central_snapshot_terminal_open_positions']}/{r['heavy_snapshot_terminal_open_positions']}"] for r in rows])
def main():
 verify_pins(load(OUT/'preservation_pins.json'));verify_pins(load(ROOT/'outputs/top10-marketcap-strategies-v1/manifest.json')['pins'])
 summary={};bybasis={}
 for name,basis in [('exit','EXIT_YEAR'),('entry','ENTRY_YEAR')]:
  findings,periods,years=analyse(read(SRC/f'yearly_{name}_long.csv'),basis);bybasis[basis]=findings
  for filename,data in [(f'{name}_year_combinations.csv',findings),(f'{name}_year_period_results.csv',periods),(f'{name}_year_signs.csv',years)]:csv_write(OUT/filename,data)
 ex=bybasis['EXIT_YEAR'];en={(r['symbol'],r['strategy'],r['book']):r for r in bybasis['ENTRY_YEAR']};cross=[]
 for r in ex:
  ee=en[r['symbol'],r['strategy'],r['book']];row={k:r[k] for k in ['symbol','rank','universe_scope','timeframe','strategy','book']}
  for flag in ['multiple_profitable_years_both','positive_earlier_and_recent_both','recent_multi_year_repeatability','all_2024_2025_2026_positive_both']:row['exit_'+flag]=r[flag];row['entry_'+flag]=ee[flag]
  row['continuity_passes_both_attribution_bases']=r['positive_earlier_and_recent_both'] and ee['positive_earlier_and_recent_both'];cross.append(row)
 csv_write(OUT/'entry_exit_attribution_comparison.csv',cross)
 csv_write(OUT/'primary_multi_year_positive_years.csv',[r for r in ex if primary(r) and r['multiple_profitable_years_both']])
 candidate_keys={(r['symbol'],r['strategy'],r['book']) for r in ex if primary(r) and r['positive_earlier_and_recent_both']}
 recent_rows=[r for r in read(OUT/'exit_year_signs.csv') if (r['symbol'],r['strategy'],r['book']) in candidate_keys and int(r['year'])>=2024]
 csv_write(OUT/'candidate_recent_yearly.csv',recent_rows)
 for label,rs in [('PRIMARY',[r for r in ex if primary(r)]),('SUPPLEMENT',[r for r in ex if not primary(r) and r['symbol']!='JIO_PLATFORMS_UNAVAILABLE'])]:
  summary[label]=dict(combinations=len(rs),multi_year=sum(r['multiple_profitable_years_both'] for r in rs),earlier_recent_positive=sum(r['positive_earlier_and_recent_both'] for r in rs),recent_repeat=sum(r['recent_multi_year_repeatability'] for r in rs),recent_all3=sum(r['all_2024_2025_2026_positive_both'] for r in rs),continuity_no_known_claims=sum(r['positive_earlier_and_recent_both'] and pending_free(r) for r in rs),continuity_no_unclosed_positions=sum(r['positive_earlier_and_recent_both'] and no_unclosed(r) for r in rs))
 survivors=[r for r in ex if primary(r) and r['positive_earlier_and_recent_both']];repeat=[r for r in survivors if r['recent_multi_year_repeatability']];reversed=[r for r in ex if primary(r) and r['multiple_profitable_years_both'] and all(positive(dict(closed_trades=r['earlier_'+c+'_closed_trades'],net_profit_INR=r['earlier_'+c+'_net_profit_INR'])) for c in ['central','heavy']) and not all(positive(dict(closed_trades=r['recent_'+c+'_closed_trades'],net_profit_INR=r['recent_'+c+'_net_profit_INR'])) for c in ['central','heavy'])]
 for name,data in [('primary_continuity_candidates.csv',survivors),('primary_recent_repeatability.csv',repeat),('primary_earlier_profit_later_failure.csv',reversed),('supplemental_kotak_findings.csv',[r for r in ex if r['symbol']=='KOTAKBANK'])]:csv_write(OUT/name,data)
 report=['# Stock/strategy profitability across years','', '**Read-only comparison of the existing trades. Rules, fills, fees, cash timing and source data are unchanged.** Main comparison: calendar exit year; companion entry-year cohorts are retained. Earlier means the saved start through 2023; recent means 2024–24 December 2026.','',
  '## Definitions fixed before this aggregation','', '- A positive year requires at least one closed trade in each cost case and strictly positive closed net P&L in both. Missing/no-trade years do not count as wins.','- Multi-year means at least two such years over the saved history. Period continuity additionally requires positive aggregate net P&L under both costs in both the earlier and recent periods.','- Recent repeatability additionally requires at least two positive recent years. All three recent years positive is shown separately. These are descriptive labels, not strategy admission or statistical tests.','- Period PF is reconstructed from total annual gains and losses, never an average of yearly PFs. Cells below are **PF / closed trades / closed net profit ₹**. C=central, H=higher-cost case.','- Daily CENTRAL retains 0.10% adverse slippage/five-observation cash release; HEAVY retains 0.25%/ten observations. Intraday uses 0.10%/0.25% with the same intraday cash clock. Saved current-fee historical scenarios are unchanged; HEAVY is not a pure fee deduction from CENTRAL trades.',
  '- Every period/year below 20 closed trades is flagged in the CSVs. Twenty is not a statistical validation threshold. ∞ means no closed losses, not certainty. No-trade PF is undefined.','- The snapshot unresolved/open columns are retrospective full-account context. Their unknown P&L is excluded from closed net results. Period-end positions and original coverage/source flags remain in the yearly source and sign export.','',
  '## Counts, primary nine available names','',table(['Scope','Combinations','≥2 positive years','Earlier and recent positive','Also ≥2 recent positive years','All 3 recent years positive','Continuity and no known claims','Continuity and no unclosed positions'],[[k]+[v[z] for z in ['combinations','multi_year','earlier_recent_positive','recent_repeat','recent_all3','continuity_no_known_claims','continuity_no_unclosed_positions']] for k,v in summary.items()]),'',
  'Primary has 9 available stocks ×13 strategy/directional books. Kotak rank eleven is supplemental. The 13 Jio combinations remain unestimated and excluded from these denominators. These books share market paths and often trades; they are not independent tests.','',
  '## Earlier and recent periods remain positive under both costs','',detail_table(survivors),'',
  '## Stronger recent-year repetition','',detail_table(repeat),'',
  '## Earlier profits that do not persist in 2024–2026','',detail_table(reversed),'',
  '## Every positive and losing year for continuity combinations','']
 for r in survivors:
  report+=['### '+identifier(r),'', 'Earlier positive years (both): '+(', '.join(map(str,r['positive_earlier_years_both'])) or 'None')+'. Recent positive years (both): '+(', '.join(map(str,r['positive_recent_years_both'])) or 'None')+'. Losing years (both): '+(', '.join(map(str,r['negative_years_both'])) or 'None')+'. Cost-sensitive/zero years with trades in both: '+(', '.join(map(str,r['cost_sensitive_or_zero_years'])) or 'None')+'.','',
   'Active years with closed trades in both costs: '+str(r['active_year_count'])+'; positive years: '+str(r['positive_year_count'])+'. Per-period sample/account flags: '+r['flags']+'.','']
 report+=['## Supplemental Kotak Bank','',detail_table([r for r in ex if r['symbol']=='KOTAKBANK' and r['positive_earlier_and_recent_both']]),'',
  '## Candidate results in each recent year','',
  table(['Stock / strategy','Year','CENTRAL: PF/n/net ₹','HEAVY: PF/n/net ₹','Year result','Open at year-end C/H; unresolved C/H'],[[r['symbol']+' / '+r['strategy'],r['year']+('*' if r['year']=='2026' else ''),('—' if r['central_closed_trades']=='' else pf(r['central_profit_factor'])+' / '+r['central_closed_trades']+' / '+f"{D(r['central_net_profit_INR']):,.2f}"),('—' if r['heavy_closed_trades']=='' else pf(r['heavy_profit_factor'])+' / '+r['heavy_closed_trades']+' / '+f"{D(r['heavy_net_profit_INR']):,.2f}"),r['comparison'],r['central_open_positions_at_period_end']+'/'+r['heavy_open_positions_at_period_end']+'; '+r['central_unresolved_positions_at_period_end']+'/'+r['heavy_unresolved_positions_at_period_end']] for r in recent_rows]),'',
  'All candidate active individual-year samples are below 20 closed trades per cost case; even the channel method reaches 20 only after adding several years. The combined recent period does not imply that 2024, 2025 and 2026 were each profitable.','',
  '## Interpretation','',
  '- HDFCBANK leadership reference is the only primary combination positive in each of 2024, 2025 and 2026 under both costs. It has only two closed trades per year, six recent in total, and one unresolved historical entry per cost. It remains conditional closed-trade evidence.',
  '- BAJFINANCE close-channel has 23/22 recent closed trades, but HEAVY PF is only 1.04 and closed net is ₹472.23. Seven unresolved entries per cost prevent a complete-account conclusion; 2024 itself lost money.',
  '- Four continuity combinations have no known unresolved or terminal-open positions: HDFCBANK nonpositive RS, BAJFINANCE nonpositive RS, SUNPHARMA nonpositive RS, and SUNPHARMA sector-200 leadership. Their recent samples are 2, 1, 1 and 4 closed trades respectively. No claim-free continuity combination reaches 20 recent closed trades in either case.',
  '- SUNPHARMA sector-200 leadership passes the exit-year period split but fails the entry-year split. Its earlier closed profit under HEAVY is only ₹180.05 by exit year; attribution changes reveal fragility. The other nine continuity combinations pass both period attribution views. These are the same trades, not independent replications.',
  '- SUNPHARMA leadership reference has only ₹47.07 earlier HEAVY closed profit; the PF rounds to 1.00 in the table. Treat that as a marginal result, not a comfortable cushion.',
  '- No primary RSI2 or intraday strategy/direction passes both-period continuity. RELIANCE and LT simple crossovers, among others, show earlier profit followed by recent loss. Some intraday earlier-period coverage is absent, so nonqualification is not automatically a negative result. No deployable stock-specific edge is established; do not retune filters to rescue failed combinations.', '',
  '## Attribution and limitations','', 'The full candidate lists and all negative/missing combinations are exported. Check entry_exit_attribution_comparison.csv before interpreting persistence: an earlier entry exiting after 2024 can shift profit between periods. The two bases are accounting views of the same trades, not independent confirmations.','',
  'No new earlier-only stock selection was simulated. All combinations were inspected retrospectively in a current-market-cap cohort. Positive combinations are descriptions, not a deployable stock list; ranking the best method per stock here would add selection bias. Annual regimes, overlapping methods, small samples, partial 2026 and different available windows remain. Source availability gates for intraday are retrospective and sector history excludes BHARTIARTL/LT in those books. Gross/closed profit excludes open and unresolved economic claims and is not a funded portfolio return.','',
  '## Files','', '- [All combinations, exit-year findings](exit_year_combinations.csv)','- [Every period, individual cost case](exit_year_period_results.csv)','- [Every year, both costs and position flags](exit_year_signs.csv)','- [Entry-year companion findings](entry_year_combinations.csv)','- [Entry/exit attribution comparison](entry_exit_attribution_comparison.csv)','- [All 59 primary combinations with multiple positive years](primary_multi_year_positive_years.csv)','- [Candidate 2024–2026 year-by-year details](candidate_recent_yearly.csv)','- [Primary continuity list](primary_continuity_candidates.csv)','- [Primary recent-repeatability list](primary_recent_repeatability.csv)','- [Earlier profitable / recent failing](primary_earlier_profit_later_failure.csv)','',
  'Requested comparison complete. This regrouping does not complete the next frozen-contract milestone. Seven steps remain in the earlier research sequence; product 0; collection 0/4 remaining (0% by milestone count, not historical-data cleanliness). Prospective observation remains inactive.','']
 (OUT/'REPORT.md').write_text('\n'.join(report));atomic_json(OUT/'summary.json',dict(status='COMPLETE_READ_ONLY_DESCRIPTIVE_COMPARISON',counts=summary,all_combinations=len(ex),unestimated_jio_combinations=13,engine_rerun=False,rules_changed=False,remaining_research_steps=7));verify_pins(load(OUT/'preservation_pins.json'));print(json.dumps(load(OUT/'summary.json')))
 print('CONTINUITY:')
 for r in survivors:print(identifier(r),'earlier',pm(r,'earlier','central'),pm(r,'earlier','heavy'),'recent',pm(r,'recent','central'),pm(r,'recent','heavy'),'years',r['positive_recent_years_both'],'claims',r['central_snapshot_unresolved_positions'],r['heavy_snapshot_unresolved_positions'])
if __name__=='__main__':
 with localcontext(context()):main()
