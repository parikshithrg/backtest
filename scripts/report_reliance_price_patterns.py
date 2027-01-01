#!/usr/bin/env python3
from pathlib import Path
import csv,json
P=Path(__file__).resolve().parents[1]/'outputs/reliance-price-patterns-v1'
def read(n):return list(csv.DictReader((P/n).open()))
def table(h,rr):return '\n'.join(['| '+' | '.join(h)+' |','| '+' | '.join(['---']*len(h))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rr])+'\n'
def pct(x):return f'{float(x):+.2f}%'
def main():
 assert json.loads((P/'verification.json').read_text())['status']=='PASS';s=json.loads((P/'summary.json').read_text());allrows=read('conditional_results.csv')
 def row(name,h,period='FULL',basis='PRIMARY'):return next(r for r in allrows if r['condition']==name and int(r['horizon'])==h and r['period']==period and r['basis']==basis and r['sampling']=='NONOVERLAPPING')
 text='''# RELIANCE: simple daily-price exploration

This experiment uses only stored daily closing prices and dates. No SMA, EMA, RSI, ATR, volume, market regime or strategy signals enter the calculations. It looks at price movements and subsequent price movements, without a trading simulation.

## History and price basis

There are **7,729 stored NSE daily closes, from29November1995through24December2026**, including1,020pre2000rows. This is the stored NSE series, not Reliance’s entire history since its older BSE listing. It combines the original NSE CSV before2000with the current frozen native NSE packet thereafter. There are61overlapping close differences between the older CSV and the later packet; both views remain available for sensitivity checks.

The study neutralizes the documented2009,2017and2024one-for-one bonuses so they do not masquerade as50%falls. It separates the uncertain1997bonus discontinuity,2000source handoff,2006demerger,2020rights and2023demerger boundaries. All7,729closes remain in the file, but returns and forward windows stay inside six comparable segments. The five cross-boundary daily jumps never count as ordinary crashes. Price-only results exclude dividends, child-company claims and costs. Event-date timing and source completeness reviews remain attached.

## 1. Observed falls can be very large and recover slowly

'''
 d=s['largest_segment_drawdown'];text+=table(['Measure','Stored-history observation'],[['Largest comparable one-session close fall',pct(s['minimum_daily_return']['daily_return_pct'])+' on '+s['minimum_daily_return']['session']],['Largest comparable one-session close rise',pct(s['maximum_daily_return']['daily_return_pct'])+' on '+s['maximum_daily_return']['session']],['Largest within-segment peak-to-trough close fall',pct(d['peak_to_trough_pct'])],['Peak / trough',d['peak_date']+' / '+d['trough_date']],['Observed sessions from peak to trough',d['observed_sessions_to_trough']],['First close recovering the old unit-neutral price peak',d['recovery_date']],['Observed sessions from peak to price recovery',d['observed_sessions_peak_to_recovery']]])
 text+='\nThe maximum is a historical observation, not a bound on a future fall. Recovery refers to the bonus-neutral parent closing-price path, excluding dividends and other shareholder claims. Events split the history, so this is the largest comparable segment drawdown rather than a reconstructed lifetime shareholder total-return drawdown.\n\n## 2. A one-day fall of at least5% often preceded a rebound\n\n'
 text+=table(['Forward observed sessions','Non-overlapping events','Mean return','Median return','Positive outcomes','Unconditional mean','Worst endpoint return'],[(h,row('DAILY_FALL_5',h)['n'],pct(row('DAILY_FALL_5',h)['mean_return']),pct(row('DAILY_FALL_5',h)['median_return']),f"{float(row('DAILY_FALL_5',h)['positive_pct']):.1f}%",pct(row('DAILY_FALL_5',h)['unconditional_mean']),pct(row('DAILY_FALL_5',h)['worst_return'])) for h in [1,5,20,60]])
 text+='\nThere is a descriptive rebound tendency over the next1–20sessions. It is not a guaranteed rebound: subsequent20-session endpoint returns include losses worse than25%. Most events occurred in the earlier history, and the recent samples below are sparse.\n\n'
 text+=table(['Period','Next-day n / mean / positive','20-session n / mean / positive'],[(p,*[row('DAILY_FALL_5',h,p)['n']+' / '+pct(row('DAILY_FALL_5',h,p)['mean_return'])+' / '+f"{float(row('DAILY_FALL_5',h,p)['positive_pct']):.1f}%" for h in [1,20]]) for p in ['PRE2010','2010_2019','2020_ONWARD']])
 text+='\nEra results use forward windows entirely inside that era. Small recent samples cannot establish a stable modern probability. A single long crash can generate several separated observations.\n\n## 3. Sharp five-session falls tended to rebound sooner than sharp rallies continued\n\n'
 text+=table(['Preceding price move','Next sessions','Events','Mean return','Median return','Positive outcomes','Unconditional mean'],[(name,h,row(code,h)['n'],pct(row(code,h)['mean_return']),pct(row(code,h)['median_return']),f"{float(row(code,h)['positive_pct']):.1f}%",pct(row(code,h)['unconditional_mean'])) for name,code in [('Fall of at least10% in5sessions','FIVE_SESSION_FALL_10'),('Rise of at least10% in5sessions','FIVE_SESSION_RISE_10')] for h in [5,20]])
 text+='\nAfter a sharp five-session fall, the next five-session mean is positive and higher than the unconditional mean, but the20-session advantage disappears. After a sharp five-session rise, fewer than half of the five-session outcomes are positive and the median is slightly negative. That is weak follow-through, not proof of a profitable short or an inevitable reversal. Positive outliers still make the mean return slightly positive.\n\n## 4. Three consecutive red closes alone show little extra rebound\n\n'
 text+=table(['Sequence','Next sessions','Events','Mean return','Unconditional mean','Positive outcomes'],[(name,h,row(code,h)['n'],pct(row(code,h)['mean_return']),pct(row(code,h)['unconditional_mean']),f"{float(row(code,h)['positive_pct']):.1f}%") for name,code in [('First completion of3downcloses','THREE_DOWN_CLOSES'),('First completion of3upcloses','THREE_UP_CLOSES')] for h in [1,5,20]])
 text+='\nA three-down-close pattern has a slightly positive next-day mean but does not beat the ordinary next-day drift in this sample. The size of a fall appears more informative here than merely counting three red days. This is a comparison within these fixed exploratory definitions, not a tuned rule or a claim that other streak lengths fail.\n\n## Full threshold matrix, including weaker results\n\n'
 text+=table(['Condition','Next sessions','Events','Mean','Median','Positive','Mean minus baseline'],[(name,h,row(name,h)['n'],pct(row(name,h)['mean_return']),pct(row(name,h)['median_return']),f"{float(row(name,h)['positive_pct']):.1f}%",pct(row(name,h)['mean_vs_unconditional'])) for name in ['DAILY_FALL_3','DAILY_FALL_5','DAILY_RISE_3','DAILY_RISE_5','FIVE_SESSION_FALL_10','FIVE_SESSION_RISE_10','THREE_DOWN_CLOSES','THREE_UP_CLOSES'] for h in [1,5,20,60]])
 text+='\n## Older-source sensitivity\n\nThese estimates change when the alternate older CSV replaces overlapping closes. The direction of the main rebound findings remains, but precision is source-dependent.\n\n'
 text+=table(['Condition / horizon','Current-source n / mean / positive','Alternate-old-source n / mean / positive'],[(name+' / '+str(h),*[row(name,h,basis=b)['n']+' / '+pct(row(name,h,basis=b)['mean_return'])+' / '+f"{float(row(name,h,basis=b)['positive_pct']):.1f}%" for b in ['PRIMARY','LEGACY_OVERLAP_SENSITIVITY']]) for name,h in [('DAILY_FALL_5',1),('DAILY_FALL_5',20),('FIVE_SESSION_FALL_10',5),('FIVE_SESSION_RISE_10',5)]])
 text+='\n## Largest comparable drawdown cycles\n\n'
 text+=table(['Peak','Trough','Fall','Price-recovery date','Observation'],[(r['peak_date'],r['trough_date'],pct(r['peak_to_trough_pct']),r['recovery_date'] or 'Not recovered inside segment',r['recovery_state']) for r in read('drawdown_cycles.csv')[:10]])
 text+='''
Unrecovered at a segment end means that the study stops the comparison at a corporate-action/source boundary or the data end. It does not assert that the stock never recovered subsequently.

## Sampling and interpretation

For each condition and horizon, the non-overlapping sample accepts the first eligible event and then waits until its forward window ends before accepting another event in that segment. It uses the event date, not the outcome, to choose observations. Different horizons therefore have different event counts. All-event results, overlapping windows and every event date remain in the files. Non-overlap reduces repeated return windows but does not make observations independent or control for volatility regimes. Threshold families, eras and alternative-source comparisons overlap with one another and are not separate confirmations.

The baseline is the mean forward price return across all eligible dates for the same horizon and era. It is a descriptive overlapping-date reference, not a matched risk-controlled benchmark. Daily events need one preceding close, five-session moves need five, and the first three-day streak completion needs three price changes. Incomplete forward windows do not receive fabricated outcomes. No model chooses a trough in advance: the peak/trough recovery table is an explicitly hindsight historical description.

Eight fixed price conditions × four horizons form the search matrix. Results also show three eras, full history and both source bases. The analysis retains all512condition/horizon/era/sampling/source rows, including null results. None represents a fitted strategy, trade P&L, calibrated prediction, multiple-testing-adjusted result or fresh out-of-sample finding. Returns begin at the event close, after that close reveals the condition, so these results do not establish that an order could capture that close. No new backtest, orders or website feature was added.

Four known-answer tests passed: bonus neutrality, event segmentation, exact first three-day streak and drawdown/recovery. Independent checks reconciled7,729sourcecloses,7,723dailyreturns,all512summaryrows,16,210individualeventwindows and the maximum drawdown. The initially unnecessary common five-bar eligibility restriction was corrected before publication; the initial outputs/code remain archived. Source prices and existing backtest rules remain unchanged.

[Every conditional result](conditional_results.csv) · [All event dates and outcomes](event_outcomes.csv) · [Price path and source basis](price_path.csv) · [Drawdown cycles](drawdown_cycles.csv) · [Largest daily falls](largest_daily_falls.csv) · [Largest daily rises](largest_daily_rises.csv) · [61 source differences](source_differences.csv) · [Verification](verification.json)

Requested experiment complete. Original four research roadmap items remain conditional, prospective observation inactive. Product milestones remaining:0. Collection milestones remaining:0/4,0%by milestone count, not historical-data cleanliness.
'''
 (P/'REPORT.md').write_text(text)
 print('Price-only report written')
if __name__=='__main__':main()
