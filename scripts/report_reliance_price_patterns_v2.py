#!/usr/bin/env python3
from pathlib import Path
import json,csv
P=Path(__file__).resolve().parents[1]/'outputs/reliance-price-patterns-v2'
def read(n):return list(csv.DictReader((P/n).open()))
def table(h,rr):return '\n'.join(['| '+' | '.join(h)+' |','| '+' | '.join(['---']*len(h))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rr])+'\n'
def pct(x):return f'{float(x):+.2f}%'
def main():
 assert json.loads((P/'verification.json').read_text())['status']=='PASS';rr=read('conditional_results.csv');gg=read('gap_day_results.csv')
 def row(name,h,period='FULL',basis='PRIMARY'):return next(r for r in rr if r['condition']==name and int(r['horizon'])==h and r['sampling']=='NONOVERLAPPING' and r['period']==period and r['basis']==basis)
 text='''# RELIANCE: additional continuation and reversal patterns

This is a further exploratory scan of the same7,729dailyNSEobservations from29November1995to24December2026. It uses daily open, high, low and close prices, without moving averages, oscillators, volume, sector/regime inputs or the strategy engine. The same bonus normalization and six source/economic segments remain. Original study results and sources are unchanged.

## 1. Strong bullish days showed modest next-day continuation

A qualifying day closes at least2%above its own open and in the upper quarter of its own high–low range. The condition is known at that close. Returns below start from that close and end at a later close.

'''
 text+=table(['Following sessions','Events','Mean','Median','Positive','Ordinary eligible mean','Worst endpoint'],[(h,row('UP_BODY_2_UPPER_QUARTER',h)['n'],pct(row('UP_BODY_2_UPPER_QUARTER',h)['mean_return']),pct(row('UP_BODY_2_UPPER_QUARTER',h)['median_return']),f"{float(row('UP_BODY_2_UPPER_QUARTER',h)['positive_pct']):.1f}%",pct(row('UP_BODY_2_UPPER_QUARTER',h)['unconditional_eligible_mean']),pct(row('UP_BODY_2_UPPER_QUARTER',h)['worst_return'])) for h in [1,5,20]])
 text+='\nThe next-day effect is modest:53.3%positive, not a high-certainty prediction. It remains positive under the older-source comparison, but the2010–2019median is near zero and the positive fraction is below50%.\n\n## 2. Large opening gaps often moved back against the gap during that session\n\nA gap compares today’s open with the preceding comparable close. The next table reports **same-day open-to-close** returns, not the subsequent close-to-close returns in other tables.\n\n'
 text+=table(['Opening gap','Days','Mean open-to-close','Median','Moved against gap','Gap fully closed by closing price'],[(r['condition'],r['n'],pct(r['mean_return']),pct(r['median_return']),f"{float(r['gap_direction_reversed_open_to_close_pct']):.1f}%",f"{float(r['gap_fully_closed_by_close_pct']):.1f}%") for r in gg if r['basis']=='PRIMARY' and r['period']=='FULL'])
 text+='\nMoving against a gap does not mean filling it completely. Only about22–23%closed far enough to erase the whole opening gap. In2020onward, the gap-up mean open-to-close return turns positive and the gap-down mean is approximately zero. The full-history reversal averages should not be treated as stable current effects.\n\n'
 text+=table(['Gap / era','Days','Mean open-to-close','Median','Moved against gap'],[(r['condition']+' / '+r['period'],r['n'],pct(r['mean_return']),pct(r['median_return']),f"{float(r['gap_direction_reversed_open_to_close_pct']):.1f}%") for r in gg if r['basis']=='PRIMARY' and r['period']!='FULL'])
 text+='\n## 3. Gap-down days that recovered from their opens had better later outcomes\n\nThe stock opens at least2%below the preceding close, then closes above its own open. It does not have to recover the entire opening gap. The condition becomes known only at the day’s close. Subsequent returns start from that close.\n\n'
 text+=table(['Following sessions','Non-overlapping events','Mean','Median','Positive','Ordinary eligible mean','Worst endpoint'],[(h,row('GAP_DOWN_2_RECOVERED',h)['n'],pct(row('GAP_DOWN_2_RECOVERED',h)['mean_return']),pct(row('GAP_DOWN_2_RECOVERED',h)['median_return']),f"{float(row('GAP_DOWN_2_RECOVERED',h)['positive_pct']):.1f}%",pct(row('GAP_DOWN_2_RECOVERED',h)['unconditional_eligible_mean']),pct(row('GAP_DOWN_2_RECOVERED',h)['worst_return'])) for h in [1,5,20,60]])
 text+='\nThe20-session mean is+4.90%versus+1.69%ordinarily, with64.6%positive endpoints. The worst endpoint is−27.81%. The recent-era20-session sample has only7non-overlapping observations, with a mean much larger than its median, so large positive outliers matter.\n\n## 4. Five rising closes preceded weaker20-session performance\n\nThis counts the first completion of five consecutive rising closes. A sixth or seventh rising close in the same run does not create another five-day trigger.\n\n'
 text+=table(['Following sessions','Events','Mean','Median','Positive','Mean minus ordinary drift'],[(h,row('FIRST_5_UP',h)['n'],pct(row('FIRST_5_UP',h)['mean_return']),pct(row('FIRST_5_UP',h)['median_return']),f"{float(row('FIRST_5_UP',h)['positive_pct']):.1f}%",pct(row('FIRST_5_UP',h)['mean_minus_baseline'])) for h in [1,5,20,60]])
 text+='\nThe20-session full-history mean is−0.25%versus+1.69%ordinarily. Using the older overlap source changes the mean to approximately+0.06%, but it remains below the source-matched baseline. The source-sensitive sign makes **subsequent underperformance** a better description than a reliable outright reversal. Since2020there are only21eligible20-session observations.\n\n## Stability across periods\n\n'
 text+=table(['Condition / horizon','Era','Events','Mean','Median','Positive','Mean minus baseline'],[(n+' / '+str(h),p,row(n,h,p)['n'],pct(row(n,h,p)['mean_return']),pct(row(n,h,p)['median_return']),f"{float(row(n,h,p)['positive_pct']):.1f}%",pct(row(n,h,p)['mean_minus_baseline'])) for n,h in [('UP_BODY_2_UPPER_QUARTER',1),('GAP_DOWN_2_RECOVERED',20),('FIRST_5_UP',20),('FIRST_5_DOWN',20),('FRESH_20_CLOSE_LOW',1)] for p in ['PRE2010','2010_2019','2020_ONWARD']])
 text+='''
Two cautionary examples matter. The first fresh20-session closing low has a negative next-day mean over full history, but positive means during both2010–2019and2020onward. That apparent downside continuation is concentrated in older data. Five consecutive falling closes have a positive20-session mean overall, yet the2020onwardmedian is negative and its mean is below ordinary drift. Neither qualifies as a stable modern rebound/continuation finding from these tables.

## All tested raw-price definitions

'''
 defs=[('GAP_UP_2','Open at least2%above prior close'),('GAP_DOWN_2','Open at least2%below prior close'),('GAP_UP_2_FADED','Gap up≥2%, then close below own open'),('GAP_DOWN_2_RECOVERED','Gap down≥2%, then close above own open'),('UP_BODY_2_UPPER_QUARTER','Close≥2%above own open, in upper25%of daily range'),('DOWN_BODY_2_LOWER_QUARTER','Close≤−2%from own open, in lower25%of range'),('FRESH_20_CLOSE_HIGH','Close above prior20closes, previous bar not itself a20closehigh'),('FRESH_20_CLOSE_LOW','Close below prior20closes, previous bar not itself a20closelow'),('FAILED_20_HIGH','Open at/inside prior20high, high breaks above, close returns below'),('FAILED_20_LOW','Open at/inside prior20low, low breaks below, close returns above'),('FIRST_5_DOWN','First completion of exactly5consecutive lower closes'),('FIRST_5_UP','First completion of exactly5consecutive higher closes'),('INSIDE_AFTER_UP','Strictly inside prior high–low range, after prior day higher close'),('INSIDE_AFTER_DOWN','Strictly inside prior high–low range, after prior day lower close')]
 text+=table(['Condition','Definition'],defs)
 text+='\n## Complete full-history non-overlapping result matrix\n\n'
 text+=table(['Condition','Next sessions','Events','Mean','Median','Positive','Mean minus baseline'],[(n,h,row(n,h)['n'],pct(row(n,h)['mean_return']),pct(row(n,h)['median_return']),f"{float(row(n,h)['positive_pct']):.1f}%",pct(row(n,h)['mean_minus_baseline'])) for n,_ in defs for h in [1,5,20,60]])
 text+='\n## Source sensitivity\n\n'
 text+=table(['Condition / horizon','Source basis','Events','Mean','Median','Positive','Mean minus baseline'],[(n+' / '+str(h),b,row(n,h,basis=b)['n'],pct(row(n,h,basis=b)['mean_return']),pct(row(n,h,basis=b)['median_return']),f"{float(row(n,h,basis=b)['positive_pct']):.1f}%",pct(row(n,h,basis=b)['mean_minus_baseline'])) for n,h in [('UP_BODY_2_UPPER_QUARTER',1),('GAP_DOWN_2_RECOVERED',20),('FIRST_5_UP',20),('FRESH_20_CLOSE_LOW',1)] for b in ['PRIMARY','LEGACY_OVERLAP_SENSITIVITY']])
 text+='''
## Method and limitations

The plan fixes14raw-price definitions and1/5/20/60session horizons before calculating this extension. It retains all896summaryrows across two source bases, four eras and both all-event/non-overlapping sampling modes. The extra16gap-dayrows use open-to-close outcomes. This extends an already inspected historical scan, so these observations are hypotheses, not independent confirmations or new out-of-sample results. No significance or multiple-testing-adjusted edge is claimed. All fixed comparisons, weak effects and null results remain accessible.

For each condition/horizon, non-overlap accepts the first eligible event and waits until that forward window ends before considering another event in the same segment. It never uses the forward outcome to select dates. Window overlap is reduced, not all dependence or market-episode clustering. Era checks require both the event and forward endpoint to fall within the same era. The ordinary mean uses all dates satisfying that family’s history and source-field eligibility, and is an overlapping-date descriptive benchmark. It does not match risks or regimes.

Only documented bonuses receive unit normalization. Unknown source/economic boundaries remain separate. The known unresolved10July2017low is excluded from conditions that need that low, and from their relevant lookbacks. Conditions using open/close only keep that date. InvalidOHLCbars cannot supply range conditions. These filters do not remove the source row or fabricate a replacement. All7,729rows remain in the output price path. Historical publication, adjustment, distribution and calendar reviews persist.

Close-known conditions measure forward returns from their event close. No execution simulation establishes that a trader could obtain that close after identifying the condition. Gap-only same-day statistics use information known at the open, but they still omit slippage, fees, spreads and order constraints. These are raw price outcomes, not actual trading profits. No stock selection, strategy rule, existing backtest result, website feature or live order changed.

Eight known-answer fixtures passed. Independent verification reconciled30,916OHLCsourcefields,all896summaryrows,16gap-dayrows and31,688eventwindows. All27source and previous-study pins remain unchanged. Accounting consistency does not certify the underlying historical prices or turn the findings into a deployable strategy.

[Every result and period](conditional_results.csv) · [Gap-day results](gap_day_results.csv) · [Every event date and outcome](event_outcomes.csv) · [OHLC price basis](ohlc_price_path.csv) · [Plan](analysis_plan.json) · [Verification](verification.json)

Requested exploration complete. Original4researchitems remain conditional; prospectiveinactive;product0remaining. Collection0/4remaining=0%by milestonecount, not historical-data cleanliness.
'''
 (P/'REPORT.md').write_text(text);print('Additional price-pattern report saved')
if __name__=='__main__':main()
