# Targeted Kite follow-up

Fresh provider re-requests; no orders, source repairs or full-universe collection.

## HDFCBANK and peer session checks

| Stock | Session | Returned minute bars | Absent regular-template slots |
|---|---|---:|---|
| HDFCBANK | 2019-09-18 | 374 | 13:42 |
| INFY | 2019-09-18 | 374 | 13:42 |
| HDFCBANK | 2019-09-23 | 361 | 15:15 15:16 15:17 15:18 15:19 15:20 15:21 15:22 15:23 15:24 15:25 15:26 15:27 15:28 |
| INFY | 2019-09-23 | 361 | 15:15 15:16 15:17 15:18 15:19 15:20 15:21 15:22 15:23 15:24 15:25 15:26 15:27 15:28 |

## RELIANCE multi-interval highs

| Session | 1-minute aggregate | 5-minute aggregate | 15-minute aggregate | Hour aggregate | Daily candle | Daily vs minute |
|---|---:|---:|---:|---:|---:|---:|
| 2017-08-31 | 377.1 | 377.1 | 377.1 | 377.1 | 380.7 | 0.955% |
| 2017-09-01 | 381.6 | 381.6 | 381.6 | 381.6 | 385.2 | 0.943% |
| 2017-09-04 | 386.2 | 386.2 | 386.2 | 386.2 | 389.9 | 0.958% |
| 2017-09-05 | 385.7 | 385.7 | 385.7 | 385.7 | 389.6 | 1.011% |
| 2017-09-06 | 390.1 | 390.1 | 390.1 | 390.1 | 393.8 | 0.948% |
| 2017-09-07 | 393 | 393 | 393 | 393 | 396.8 | 0.967% |
| 2017-09-08 | 388.7 | 388.7 | 388.7 | 388.7 | 392.35 | 0.939% |
| 2017-09-11 | 390.3 | 390.3 | 390.3 | 390.3 | 394.1 | 0.974% |
| 2017-09-12 | 389.5 | 389.5 | 389.5 | 389.5 | 393.2 | 0.950% |
| 2017-09-13 | 406 | 406 | 406 | 406 | 409.8 | 0.936% |
| 2017-09-14 | 406.7 | 406.7 | 406.7 | 406.7 | 410.6 | 0.959% |

## Findings and proposed handling

- HDFCBANK: all 15 original absent minute slots persist. Narrow requests, repeated narrow requests and full-day requests agree exactly. Original and fresh one-minute candles also agree exactly.
- INFY control: the exact same 15 time slots are absent on the same two dates. This is a cross-symbol provider-response issue, not evidence of a uniquely HDFCBANK trading halt. Exchange-wide closure or vendor outage is not independently established.
- HDFCBANK: every returned 5-, 15- and 60-minute OHLCV bar exactly matches aggregation of the incomplete one-minute response. Having all 25 fifteen-minute bars is therefore not proof of complete underlying one-minute coverage.
- RELIANCE: all four intraday intervals have identical aggregated highs across all 11 sampled 2017 sessions, while daily highs exceed one-minute highs by a median 0.954654% (0.935961% to 1.011149%). Single-session and multi-session responses match. The discrepancy also appears in lows and is not merely a close-price convention.
- RELIANCE 2024 control: daily and aggregated intraday highs/lows match on 25, 28 and 29 October 2024. The older discrepancy is not demonstrated across all history; its start/end and vendor-internal cause remain unresolved.
- Proposal for review: retain the affected HDFCBANK/INFY sessions as incomplete and exclude them, dependent indicator windows and any affected trade paths from claims of complete execution coverage. Do not interpolate prices, assume successful square-off through missing bars, or silently switch to coarser bars.
- Proposal for review: quarantine the sampled RELIANCE 2017 daily/intraday combination from mixed-timeframe or raw-rupee execution studies until its price basis is reconciled with independent evidence. Intraday interval agreement alone does not certify historical tick, fee or sizing correctness.
- The data can be preserved with explicit quality flags; inability to establish vendor-internal root cause does not justify inventing a correction. Any future collection policy needs user review before full-universe collection starts.

## Interpretation and limits

- Exact range re-requests and interval comparisons distinguish reproducible provider output from a local request-window problem. They do not identify a vendor-internal root cause.
- Five-minute/hour bars cannot reconstruct the sequence inside missing one-minute bars. Preserve both source versions; do not insert invented minute fills.
- Agreement between two provider intervals is not independent proof of either one: both can share upstream source/adjustment errors.
- Keep the original and fresh snapshots separate. Retain raw NSE prices and dated event evidence. Do not fit a rescaling factor to force series agreement.
- Main dataset and old backtests remain unchanged. Full NIFTY500 intraday collection remains paused pending review.

All 31 receipt raw hashes verified. See verification.json and the CSV evidence.
