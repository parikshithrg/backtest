# Unchanged delivery setup: 2024–2026 loss analysis

Read-only diagnostics of the saved corrected-current-cost SETUP ledgers. Fresh 20/50 bullish crossover, completed Nifty above SMA200, positive outperforming leave-one-out current-industry proxy, stock leadership, next observed open, ₹25,000 entry, ₹1 lakh independent episode cash, 5% stop / 10% target and bearish-cross exit remain frozen. No strategy, execution, fee, UI, source or engine change. No optimisation, new parameter trial, proposed outcome-based filter or new backtest.

## Findings

The latest-period deterioration is primarily a change in observed outcome frequency: fewer targets and more stops. The average realized winning and losing trade sizes are similar to earlier periods. Recorded fee drag is also almost unchanged. The 2024–2026 gross result is already negative after modeled fills and before charges. This identifies how the saved setup loses, not the market cause or a new predictive entry filter.

The 2020–2023 comparison window was fixed before this diagnostic run; all annual results, including losing 2022, are shown. Historical results were already inspected, so this is neither a fresh holdout nor an independent discovery/confirmation split.

| CENTRAL diagnostic | 2020–2023 entries | 2024–2026 entries |
|---|---:|---:|
| Closed trades | 908 | 803 |
| Net winners, % | 42.621 | 31.507 |
| Mean gross R after modeled fills | 0.247 | -0.082 |
| Mean corrected fee drag R | 0.056 | 0.056 |
| Mean net R | 0.191 | -0.138 |
| Average net winning trade R | 1.876 | 1.891 |
| Average net losing trade R | -1.060 | -1.072 |
| Stops | 491 | 520 |
| Targets | 371 | 245 |
| Bearish-cross exits | 46 | 38 |
| Opening-gap stops | 23 | 55 |
| Gross winner turned net loser by charges | 5 | 2 |
| Terminal open entries | 0 | 9 |
| Known unresolved boundary entries | 0 | 0 |

R is net or gross trade P&L divided by the modeled initial entry risk. These are closed-trade means across independent stock/episode accounts, not pooled stock PF, shared-capital portfolio returns, calibrated probabilities or causal estimates. Gross already includes modeled fill slippage; do not subtract it a second time. Current verified Zerodha/NSE tariffs are applied uniformly to historical prices and are not actual historical contract-note reconstruction.

## Every recent entry year, with partial 2026 separated

| Entry year | CENTRAL closed | CENTRAL mean gross R | CENTRAL mean net R | HEAVY closed | HEAVY mean net R | CENTRAL open |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 140 | 0.362 | 0.307 | 138 | 0.262 | 0 |
| 2021 | 206 | 0.411 | 0.355 | 206 | 0.310 | 0 |
| 2022 | 247 | -0.403 | -0.458 | 237 | -0.503 | 0 |
| 2023 | 315 | 0.598 | 0.541 | 327 | 0.505 | 0 |
| 2024 | 391 | 0.086 | 0.029 | 376 | -0.002 | 0 |
| 2025 | 275 | 0.020 | -0.037 | 283 | -0.073 | 0 |
| 2026 (partial) | 137 | -0.764 | -0.820 | 139 | -0.827 | 9 |

The 2024–2025 entry cohort has 666 CENTRAL closed trades, mean gross 0.058R, fee drag 0.056R and mean net 0.002R. Its summed closed rupee P&L is ₹-1,504.96 across independent accounts: a slightly positive mean risk-normalized result does not imply positive rupee profit. HEAVY mean net is -0.032R. No terminal open or known boundary outcome remains in those2024–2025 entry cohorts.

The largest deterioration is in partial 2026, but2024–2025 already weakens substantially relative to2020–2023. The 2026 entry cohort has9 CENTRAL / 8 HEAVY terminal open entries and no known held-boundary claims. Unknown exit P&L is never imputed. Cohorts use entry dates and follow saved actual exits through 24 December 2026;2024 or 2025 entries may exit later. They are not calendar-year realized account returns. Recent closure/censoring, observed-calendar gaps and provider/action uncertainty remain; the data do not prove a fully seasoned 2026 expectancy.

## Stop/target mix rather than much larger typical losses

| Exit group | Earlier count / mean net R | Latest count / mean net R |
|---|---:|---:|
| STOP | 491 / -1.102 | 520 / -1.111 |
| TARGET | 371 / 1.948 | 245 / 1.946 |
| TREND | 46 / -0.174 | 38 / -0.265 |

The CENTRAL mean-net-R change is -0.330R. An exact symmetric arithmetic decomposition assigns -0.319R to different stop/target/trend frequencies and -0.011R to different average payoffs within those exit types. The identity is descriptive, not a causal attribution, executable counterfactual, statistical significance result or newly tested strategy.

Opening-gap stops increase from 23 to 55; they are a subset of stop exits, not additional losses. Stops within five observed intervals are 255/491 earlier and 260/520 latest. Their shares are similar, so the evidence does not show a new concentration solely in very fast stop-outs. Holding duration and realized exit type are known after entry; do not turn them into retrospective entry filters.

## Same-stock comparison

The changing available universe is not the only explanation: stocks with at least one closed trade in each fixed period are compared directly. Samples remain unmatched across individual trades, sparse and potentially correlated. This intersection is a descriptive slice, not a new deployable stock selection rule.

| Scenario | Stocks in both periods | Lower stock mean net R | Higher stock mean net R | Earlier profitable → latest nonprofitable | Earlier profitable → latest profitable | Median change in stock mean R |
|---|---:|---:|---:|---:|---:|---:|
| CENTRAL | 312 | 186 | 126 | 95 | 59 | -0.071 |
| HEAVY | 313 | 190 | 123 | 96 | 60 | -0.205 |

Profitability in this transition table means closed net rupee P&L>0, not positive meanR. Net-zero is included in nonprofitable. Names without nonempty evidence in both periods remain in the500-stock findings file and are not counted as passes or losses.

## Stock-wise examples from previously reported names

Cells show PF / closed trades. These examples include deterioration, persistence, improvement and no-trade cases; they are not a PF-ranked candidate list. No-loss samples are not presented as a reliable infinite edge.

| Stock | 2020–2023 CENTRAL | 2024–2026 CENTRAL | 2024–2026 HEAVY | Latest CENTRAL stops / targets / open |
|---|---:|---:|---:|---:|
| JINDALSTEL | 3.69 / 3 | 0.83 / 4 | 0.79 / 4 | 2 / 1 / 0 |
| LT | 4.52 / 5 | 0.00 / 2 | 0.00 / 2 | 1 / 0 / 0 |
| M&M | 1.76 / 4 | 1.75 / 2 | 1.70 / 2 | 1 / 1 / 0 |
| HDFCBANK | 0.24 / 4 | 4.14 / 2 | 3.66 / 2 | 0 / 1 / 0 |
| COFORGE | 0.40 / 5 | 2.89 / 3 | 2.82 / 3 | 1 / 2 / 0 |
| HINDUNILVR | 0.62 / 4 | 0.00 / 1 | 0.00 / 1 | 0 / 0 / 0 |
| ABB | No losses / 1 | No losses / 2 | No losses / 2 | 0 / 2 / 0 |
| RELIANCE | 0.00 / 3 | — / 0 | — / 0 | 0 / 0 / 0 |
| INFY | 0.00 / 2 | — / 0 | — / 0 | 0 / 0 / 0 |
| TCS | 0.81 / 4 | — / 0 | — / 0 | 0 / 0 / 0 |

JINDALSTEL and LT illustrate previously profitable stock histories deteriorating in the latest cohort. M&M remains closed-profitable in both periods and stress cases, but has only two latest closed trades. HDFCBANK and COFORGE improve from weak earlier results with just two/three latest trades. ABB has no closed losses in one/two trades, which does not establish high probability. RELIANCE, INFY and TCS have no latest closed setup trades: absence of evidence must not be described as a latest win or loss.

## Largest latest CENTRAL closed rupee losses by stock

Descriptive loss ordering across independent accounts, not portfolio attribution or a blacklist. Every stock remains in stock_findings.csv; no economic/source flag is removed.

| Stock | Earlier PF / n | Latest PF / n | Latest net P&L ₹ | Latest stops / targets |
|---|---:|---:|---:|---:|
| TIINDIA | 0.57 / 4 | 0.00 / 5 | -6,491.38 | 5 / 0 |
| MAXHEALTH | 0.59 / 4 | 0.00 / 4 | -5,425.58 | 4 / 0 |
| ANANTRAJ | — / 0 | 0.00 / 3 | -5,159.05 | 3 / 0 |
| BAJFINANCE | 1.68 / 6 | 0.00 / 4 | -4,973.76 | 4 / 0 |
| GRASIM | No losses / 2 | 0.00 / 4 | -4,928.00 | 4 / 0 |
| ASTERDM | — / 0 | 0.33 / 3 | -4,898.62 | 2 / 1 |
| NAVA | No losses / 3 | 0.00 / 3 | -4,513.61 | 3 / 0 |
| TARIL | — / 0 | 0.00 / 3 | -4,499.75 | 3 / 0 |
| SONACOMS | 0.00 / 2 | 0.00 / 2 | -4,429.31 | 2 / 0 |
| RECLTD | 1.77 / 4 | 0.00 / 3 | -4,298.26 | 3 / 0 |

## Samples, limitations and interpretation

- Latest CENTRAL has 407 stocks with closed trades ; 404 have fewer than five. HEAVY has 405, 402 with fewer than five. Full-history setup samples remain below 20 for every stock. No count threshold here certifies significance.
- The latest 803 CENTRAL / 798 HEAVY closed trades retain 9/8 open entries. There are zero known held-boundary claims in these latest cohorts;104/107 full-history claims remain at source. Zero known latest claims is not source/action/calendar certification.
- The fixed2020–2023cohort includes losing 2022; showing only2020,2021and2023would conceal regime instability. Periods overlap the already-viewed full history and are not independent confirmations.
- CENTRAL slippage 0.10% and HEAVY 0.25%remain unchanged ; HEAVY also retains its 10-observation cash-release delay versus 5. It is joint execution stress, not an isolated pure-slippage test.
- Current-universe survivorship,current-industry retrospective peer proxy,provider adjustment/identity/calendar/action information,uncertified historical execution,omitted distributions,correlated entries and independent episode cash remain. No real-time regime-failure cause or clean point-in-time information claim is established.
- No p-value,calibrated trade probability,freshOOSclaim or validated stock-specific edge is added. This report identifies failure modes to consider before separately declaring any future experiment; no rule change is implemented.

## Reproducibility

analysis_plan.json was frozen before this diagnostic run; all 531 input/source/prior-result/site pins are preserved. Four bounded worker processes read saved ledgers only. Eight focused known-answer tests pass. Independent checks reconcile all 5432 SETUP native closed trades,27000 previous stock-year rows,6000 stock-period rows and228 pending entries. A forkserver environment startup failure was retained separately; the unchanged calculation then completed using four fork workers. No economic outcome tuning occurred.

Files: stock_findings.csv(500wide stock rows);stock_periods.csv(6000rows); stock_yearly.csv(27000rows);trade_diagnostics.csv;latest_losing_trades.csv;latest_loss_stocks.csv;matched_stock_changes.csv;failure_breakdown.csv;stock_failure_breakdown.csv;period_summary.csv;yearly_summary.csv;independent_verification.json;receipt.json.

## Remaining milestones

One prospective-shadow research milestone remains INACTIVE; product 0 remaining; collection 0/4 remaining (0% by milestone count,not data cleanliness or remaining effort). No features,live orders or prospective activation.
