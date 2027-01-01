# RELIANCE: simple daily-price exploration

This experiment uses only stored daily closing prices and dates. No SMA, EMA, RSI, ATR, volume, market regime or strategy signals enter the calculations. It looks at price movements and subsequent price movements, without a trading simulation.

## History and price basis

There are **7,729 stored NSE daily closes, from29November1995through24December2026**, including1,020pre2000rows. This is the stored NSE series, not Reliance’s entire history since its older BSE listing. It combines the original NSE CSV before2000with the current frozen native NSE packet thereafter. There are61overlapping close differences between the older CSV and the later packet; both views remain available for sensitivity checks.

The study neutralizes the documented2009,2017and2024one-for-one bonuses so they do not masquerade as50%falls. It separates the uncertain1997bonus discontinuity,2000source handoff,2006demerger,2020rights and2023demerger boundaries. All7,729closes remain in the file, but returns and forward windows stay inside six comparable segments. The five cross-boundary daily jumps never count as ordinary crashes. Price-only results exclude dividends, child-company claims and costs. Event-date timing and source completeness reviews remain attached.

## 1. Observed falls can be very large and recover slowly

| Measure | Stored-history observation |
| --- | --- |
| Largest comparable one-session close fall | -16.27% on 2008-10-24 |
| Largest comparable one-session close rise | +21.37% on 2009-05-18 |
| Largest within-segment peak-to-trough close fall | -68.35% |
| Peak / trough | 2008-01-14 / 2008-10-24 |
| Observed sessions from peak to trough | 193 |
| First close recovering the old unit-neutral price peak | 2017-07-24 |
| Observed sessions from peak to price recovery | 2357 |

The maximum is a historical observation, not a bound on a future fall. Recovery refers to the bonus-neutral parent closing-price path, excluding dividends and other shareholder claims. Events split the history, so this is the largest comparable segment drawdown rather than a reconstructed lifetime shareholder total-return drawdown.

## 2. A one-day fall of at least5% often preceded a rebound

| Forward observed sessions | Non-overlapping events | Mean return | Median return | Positive outcomes | Unconditional mean | Worst endpoint return |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 105 | +0.77% | +1.14% | 60.0% | +0.09% | -16.27% |
| 5 | 78 | +2.12% | +1.74% | 59.0% | +0.43% | -20.72% |
| 20 | 53 | +4.85% | +4.13% | 69.8% | +1.69% | -25.63% |
| 60 | 32 | +5.50% | +1.91% | 59.4% | +4.78% | -26.62% |

There is a descriptive rebound tendency over the next1–20sessions. It is not a guaranteed rebound: subsequent20-session endpoint returns include losses worse than25%. Most events occurred in the earlier history, and the recent samples below are sparse.

| Period | Next-day n / mean / positive | 20-session n / mean / positive |
| --- | --- | --- |
| PRE2010 | 89 / +0.57% / 58.4% | 43 / +4.99% / 67.4% |
| 2010_2019 | 7 / +1.03% / 71.4% | 5 / +1.89% / 60.0% |
| 2020_ONWARD | 9 / +2.50% / 66.7% | 5 / +6.63% / 100.0% |

Era results use forward windows entirely inside that era. Small recent samples cannot establish a stable modern probability. A single long crash can generate several separated observations.

## 3. Sharp five-session falls tended to rebound sooner than sharp rallies continued

| Preceding price move | Next sessions | Events | Mean return | Median return | Positive outcomes | Unconditional mean |
| --- | --- | --- | --- | --- | --- | --- |
| Fall of at least10% in5sessions | 5 | 63 | +1.35% | +1.66% | 61.9% | +0.43% |
| Fall of at least10% in5sessions | 20 | 43 | +1.10% | +0.68% | 51.2% | +1.69% |
| Rise of at least10% in5sessions | 5 | 94 | +0.09% | -0.23% | 47.9% | +0.43% |
| Rise of at least10% in5sessions | 20 | 70 | +1.69% | -0.38% | 47.1% | +1.69% |

After a sharp five-session fall, the next five-session mean is positive and higher than the unconditional mean, but the20-session advantage disappears. After a sharp five-session rise, fewer than half of the five-session outcomes are positive and the median is slightly negative. That is weak follow-through, not proof of a profitable short or an inevitable reversal. Positive outliers still make the mean return slightly positive.

## 4. Three consecutive red closes alone show little extra rebound

| Sequence | Next sessions | Events | Mean return | Unconditional mean | Positive outcomes |
| --- | --- | --- | --- | --- | --- |
| First completion of3downcloses | 1 | 465 | +0.07% | +0.09% | 54.0% |
| First completion of3downcloses | 5 | 433 | +0.37% | +0.43% | 54.3% |
| First completion of3downcloses | 20 | 233 | +1.42% | +1.69% | 57.1% |
| First completion of3upcloses | 1 | 511 | +0.13% | +0.09% | 50.7% |
| First completion of3upcloses | 5 | 483 | +0.17% | +0.43% | 50.9% |
| First completion of3upcloses | 20 | 248 | +0.85% | +1.69% | 50.4% |

A three-down-close pattern has a slightly positive next-day mean but does not beat the ordinary next-day drift in this sample. The size of a fall appears more informative here than merely counting three red days. This is a comparison within these fixed exploratory definitions, not a tuned rule or a claim that other streak lengths fail.

## Full threshold matrix, including weaker results

| Condition | Next sessions | Events | Mean | Median | Positive | Mean minus baseline |
| --- | --- | --- | --- | --- | --- | --- |
| DAILY_FALL_3 | 1 | 426 | +0.01% | +0.05% | 51.2% | -0.07% |
| DAILY_FALL_3 | 5 | 304 | +0.82% | +0.34% | 52.6% | +0.39% |
| DAILY_FALL_3 | 20 | 175 | +2.46% | +1.43% | 61.1% | +0.77% |
| DAILY_FALL_3 | 60 | 83 | +4.36% | +0.97% | 55.4% | -0.42% |
| DAILY_FALL_5 | 1 | 105 | +0.77% | +1.14% | 60.0% | +0.68% |
| DAILY_FALL_5 | 5 | 78 | +2.12% | +1.74% | 59.0% | +1.69% |
| DAILY_FALL_5 | 20 | 53 | +4.85% | +4.13% | 69.8% | +3.16% |
| DAILY_FALL_5 | 60 | 32 | +5.50% | +1.91% | 59.4% | +0.72% |
| DAILY_RISE_3 | 1 | 517 | +0.40% | +0.17% | 54.4% | +0.31% |
| DAILY_RISE_3 | 5 | 354 | +0.90% | +0.59% | 54.8% | +0.47% |
| DAILY_RISE_3 | 20 | 198 | +2.07% | +1.11% | 55.1% | +0.38% |
| DAILY_RISE_3 | 60 | 93 | +4.71% | +3.85% | 58.1% | -0.07% |
| DAILY_RISE_5 | 1 | 158 | +0.33% | -0.04% | 49.4% | +0.25% |
| DAILY_RISE_5 | 5 | 118 | +0.83% | -0.06% | 49.2% | +0.41% |
| DAILY_RISE_5 | 20 | 81 | +3.52% | +2.71% | 61.7% | +1.83% |
| DAILY_RISE_5 | 60 | 49 | +5.47% | +4.07% | 65.3% | +0.69% |
| FIVE_SESSION_FALL_10 | 1 | 149 | +0.38% | +0.77% | 56.4% | +0.29% |
| FIVE_SESSION_FALL_10 | 5 | 63 | +1.35% | +1.66% | 61.9% | +0.93% |
| FIVE_SESSION_FALL_10 | 20 | 43 | +1.10% | +0.68% | 51.2% | -0.59% |
| FIVE_SESSION_FALL_10 | 60 | 30 | +6.88% | +4.65% | 63.3% | +2.10% |
| FIVE_SESSION_RISE_10 | 1 | 245 | -0.02% | -0.08% | 47.8% | -0.10% |
| FIVE_SESSION_RISE_10 | 5 | 94 | +0.09% | -0.23% | 47.9% | -0.33% |
| FIVE_SESSION_RISE_10 | 20 | 70 | +1.69% | -0.38% | 47.1% | -0.00% |
| FIVE_SESSION_RISE_10 | 60 | 44 | +5.54% | +3.74% | 56.8% | +0.76% |
| THREE_DOWN_CLOSES | 1 | 465 | +0.07% | +0.14% | 54.0% | -0.01% |
| THREE_DOWN_CLOSES | 5 | 433 | +0.37% | +0.33% | 54.3% | -0.06% |
| THREE_DOWN_CLOSES | 20 | 233 | +1.42% | +0.98% | 57.1% | -0.27% |
| THREE_DOWN_CLOSES | 60 | 102 | +4.86% | +3.81% | 59.8% | +0.09% |
| THREE_UP_CLOSES | 1 | 511 | +0.13% | +0.03% | 50.7% | +0.04% |
| THREE_UP_CLOSES | 5 | 483 | +0.17% | +0.12% | 50.9% | -0.25% |
| THREE_UP_CLOSES | 20 | 248 | +0.85% | +0.05% | 50.4% | -0.84% |
| THREE_UP_CLOSES | 60 | 104 | +4.75% | +3.03% | 59.6% | -0.02% |

## Older-source sensitivity

These estimates change when the alternate older CSV replaces overlapping closes. The direction of the main rebound findings remains, but precision is source-dependent.

| Condition / horizon | Current-source n / mean / positive | Alternate-old-source n / mean / positive |
| --- | --- | --- |
| DAILY_FALL_5 / 1 | 105 / +0.77% / 60.0% | 103 / +0.49% / 58.3% |
| DAILY_FALL_5 / 20 | 53 / +4.85% / 69.8% | 52 / +4.29% / 67.3% |
| FIVE_SESSION_FALL_10 / 5 | 63 / +1.35% / 61.9% | 62 / +1.15% / 61.3% |
| FIVE_SESSION_RISE_10 / 5 | 94 / +0.09% / 47.9% | 93 / +0.41% / 48.4% |

## Largest comparable drawdown cycles

| Peak | Trough | Fall | Price-recovery date | Observation |
| --- | --- | --- | --- | --- |
| 2008-01-14 | 2008-10-24 | -68.35% | 2017-07-24 | RECOVERED_WITHIN_SEGMENT |
| 2001-03-01 | 2001-09-25 | -52.85% | 2003-09-30 | RECOVERED_WITHIN_SEGMENT |
| 1998-04-09 | 1998-10-20 | -49.21% | 1999-09-24 | RECOVERED_WITHIN_SEGMENT |
| 2000-02-11 | 2000-03-14 | -45.45% | 2000-04-10 | RECOVERED_WITHIN_SEGMENT |
| 2019-12-19 | 2020-03-23 | -45.09% | Not recovered inside segment | UNRECOVERED_AT_SEGMENT_END |
| 1996-05-02 | 1996-07-12 | -36.11% | 1997-01-27 | RECOVERED_WITHIN_SEGMENT |
| 1995-12-01 | 1996-01-25 | -35.89% | 1996-04-18 | RECOVERED_WITHIN_SEGMENT |
| 2004-02-18 | 2004-05-17 | -33.16% | 2005-06-20 | RECOVERED_WITHIN_SEGMENT |
| 2006-05-10 | 2006-06-08 | -29.42% | 2006-09-26 | RECOVERED_WITHIN_SEGMENT |
| 2024-07-08 | 2026-10-28 | -27.67% | Not recovered inside segment | UNRECOVERED_AT_SEGMENT_END |

Unrecovered at a segment end means that the study stops the comparison at a corporate-action/source boundary or the data end. It does not assert that the stock never recovered subsequently.

## Sampling and interpretation

For each condition and horizon, the non-overlapping sample accepts the first eligible event and then waits until its forward window ends before accepting another event in that segment. It uses the event date, not the outcome, to choose observations. Different horizons therefore have different event counts. All-event results, overlapping windows and every event date remain in the files. Non-overlap reduces repeated return windows but does not make observations independent or control for volatility regimes. Threshold families, eras and alternative-source comparisons overlap with one another and are not separate confirmations.

The baseline is the mean forward price return across all eligible dates for the same horizon and era. It is a descriptive overlapping-date reference, not a matched risk-controlled benchmark. Daily events need one preceding close, five-session moves need five, and the first three-day streak completion needs three price changes. Incomplete forward windows do not receive fabricated outcomes. No model chooses a trough in advance: the peak/trough recovery table is an explicitly hindsight historical description.

Eight fixed price conditions × four horizons form the search matrix. Results also show three eras, full history and both source bases. The analysis retains all512condition/horizon/era/sampling/source rows, including null results. None represents a fitted strategy, trade P&L, calibrated prediction, multiple-testing-adjusted result or fresh out-of-sample finding. Returns begin at the event close, after that close reveals the condition, so these results do not establish that an order could capture that close. No new backtest, orders or website feature was added.

Four known-answer tests passed: bonus neutrality, event segmentation, exact first three-day streak and drawdown/recovery. Independent checks reconciled7,729sourcecloses,7,723dailyreturns,all512summaryrows,16,210individualeventwindows and the maximum drawdown. The initially unnecessary common five-bar eligibility restriction was corrected before publication; the initial outputs/code remain archived. Source prices and existing backtest rules remain unchanged.

[Every conditional result](conditional_results.csv) · [All event dates and outcomes](event_outcomes.csv) · [Price path and source basis](price_path.csv) · [Drawdown cycles](drawdown_cycles.csv) · [Largest daily falls](largest_daily_falls.csv) · [Largest daily rises](largest_daily_rises.csv) · [61 source differences](source_differences.csv) · [Verification](verification.json)

Requested experiment complete. Original four research roadmap items remain conditional, prospective observation inactive. Product milestones remaining:0. Collection milestones remaining:0/4,0%by milestone count, not historical-data cleanliness.
