# Top market-cap stocks: fixed strategy batch

**Completed: seven daily books and two five-minute methods with long-only, short-only and combined books, under both cost cases.** These cover six of the ten earlier strategy families. Pullback and mean reversion use the same RSI2 rule once. Four families remain unsupported; no fictional substitutes were used.

## Universe and dates

Selection is a static current-size cohort, not historical top-ten membership. The secondary [Dhan snapshot](https://dhan.co/stocks/market/top-10-stocks-by-market-cap/) is dated 29 December 2026, 15:59 IST, sorted on total market capitalization for NSE-listed stocks. NSE official archive retrieval was unavailable in this session; the ranking is not independently exchange-certified. BSE-only stocks are outside this NSE cohort. Selection after the price-history end introduces retrospective membership/size bias.

| Rank | Symbol / company | Market cap ₹ crore | Study scope |
|---|---|---|---|
| 1 | RELIANCE | 1,652,323 | PRIMARY_NSE_TOP10 |
| 2 | HDFCBANK | 1,311,576 | PRIMARY_NSE_TOP10 |
| 3 | Jio Platforms | 1,263,387 | Missing from frozen data |
| 4 | BHARTIARTL | 1,219,394 | PRIMARY_NSE_TOP10 |
| 5 | ICICIBANK | 1,178,775 | PRIMARY_NSE_TOP10 |
| 6 | SBIN | 1,001,631 | PRIMARY_NSE_TOP10 |
| 7 | TCS | 893,921 | PRIMARY_NSE_TOP10 |
| 8 | BAJFINANCE | 678,816 | PRIMARY_NSE_TOP10 |
| 9 | LT | 576,087 | PRIMARY_NSE_TOP10 |
| 10 | SUNPHARMA | 520,056 | PRIMARY_NSE_TOP10 |
| 11 | KOTAKBANK | 513,299 | SUPPLEMENTAL_NEXT_AVAILABLE_NOT_REPLACEMENT |

**Nine of the actual NSE top ten were testable. Jio Platforms is absent; JIOFIN is a different issuer and was not substituted. Kotak Bank is rank eleven and a labelled supplement, not silently promoted to the top ten.** All ten ranked slots remain in all_ranked_slot_results.csv with blank metrics for missing history.

Daily requested range: 1 January 2000–24 December 2026, or later observed episode start. Five-minute requested range: 1 January 2015–24 December 2026. Both are bounded by usable source windows; they are not complete-history certifications. Each stock/strategy has independent ₹1 lakh cash and ₹25,000 entry notional, 5% stop, 10% target, STOP_FIRST. Daily cash resets at unsupported episode boundaries; intraday cash carries across admitted sessions. No cross-stock shared portfolio return is reported.

## Rules frozen before outcomes

| Daily method | Definition |
|---|---|
| SMA20_50 | Existing fresh bullish stock20/50 cross, bearish cross exit |
| LEADER_REFERENCE | Existing leadership reference with common known sector endpoints, no sector200 gate |
| SECTOR200_LEADER | Existing stock20>sector20 plus sector close>SMA200 on stock20/50 cross |
| POSITIVE_RS | Existing sector200 leadership plus sector20/Nifty RS>0 |
| NONPOSITIVE_RS | Existing sector200 leadership plus sector20/Nifty RS<=0 |
| RSI2_PULLBACK | Existing RSI2 crosses from>=10 to<10, close>SMA200; exit close>SMA5. One identical pullback/mean-reversion implementation, not two trials. |
| CLOSE_CHANNEL20_10 | NEW one fixed close-channel interpretation: close>max(previous20 adjusted closes) => BUY, close<min(previous10 adjusted closes)=>EXIT. Strict comparisons, next observed open, inherited50close warmup. Not original Turtle system: no ATR sizing, pyramiding, skip rule, high-low channel, or futures. |

| Five-minute method | Definition |
|---|---|
| SMA20_50_5MIN | Existing same-day reset completed5min20/50 cross; nextbar open |
| OPENING_RANGE15 | NEW fixed first3 completed5min bar high/low09:15-09:30; fresh close crosses strictly above upper=>LONG/below lower=>SHORT; nextbar open; existing opposite-direction exit, no samebar reversal, no entry after14:55, flatten15:10; thresholds fixed entire session |

Close-channel is a new close-only Turtle-inspired interpretation, not a replication of the original Turtle system. Only adjusted closes are used for daily signals; raw NSE OHLCV is used for fills. It has no ATR sizing, pyramiding or original Turtle filters. Opening-range is one fixed interpretation of short-term breakout trading, not a reconstruction of a named trader’s full method. Repeated channel highs can issue repeated flat-entry opportunities; opening-range entries require a fresh threshold crossing. No lookback, threshold, stop or target search occurred.

CENTRAL daily: 0.10% adverse slippage / five-observation cash release. HEAVY daily: 0.25% / ten observations. Intraday CENTRAL/HEAVY use 0.10%/0.25% with the same intraday cash clock. Verified delivery tariff and the existing intraday tariff are current-fee historical scenarios, not reconstructed historical contract notes. The new RSI2 cases now use the verified delivery fee kernel; old RSI releases used their original kernel and should not be compared as fee-identical.

## Daily stock-wise matrix

**Cell = CENTRAL PF (closed trades) / HEAVY PF (closed trades). † means at least one known unresolved entry under either cost case. Blank PF is not zero profitability.** Tables retain independent strategy coverage; they are not a matched-opportunity test of incremental edge.

| Stock | SMA20_50 | LEADER_REFERENCE | SECTOR200_LEADER | POSITIVE_RS |
|---|---|---|---|---|
| RELIANCE | 1.26 (71) / 1.26 (72) | 1.07 (41) / 1.06 (43) | 0.92 (26) / 0.93 (28) | 1.00 (15) / 0.96 (15) |
| HDFCBANK | 1.70 (45) / 1.52 (46) † | 2.24 (26) / 1.93 (27) † | 1.80 (15) / 1.73 (15) † | 0.53 (7) / 0.50 (7) † |
| BHARTIARTL | 1.34 (36) / 1.08 (37) † | Excluded: sector history | Excluded: sector history | Excluded: sector history |
| ICICIBANK | 0.96 (39) / 0.96 (39) † | 0.77 (27) / 0.68 (26) † | 0.47 (20) / 0.38 (19) † | 0.40 (16) / 0.30 (15) † |
| SBIN | 1.11 (37) / 0.97 (35) † | 1.16 (30) / 1.00 (28) † | 1.27 (23) / 1.06 (21) † | 1.61 (16) / 1.28 (14) † |
| TCS | 0.78 (51) / 0.66 (51) † | 0.47 (36) / 0.44 (36) | 0.59 (19) / 0.54 (19) | 0.66 (13) / 0.60 (13) |
| BAJFINANCE | 1.30 (29) / 1.28 (29) † | 1.58 (26) / 1.56 (26) | 1.37 (19) / 1.36 (19) | 1.02 (14) / 0.99 (14) |
| LT | 1.26 (44) / 1.07 (43) † | Excluded: sector history | Excluded: sector history | Excluded: sector history |
| SUNPHARMA | 1.83 (49) / 1.55 (52) † | 1.38 (29) / 1.18 (31) † | 1.16 (20) / 1.13 (20) | 0.80 (14) / 0.79 (14) |
| KOTAKBANK [supplement] | 1.17 (47) / 1.24 (47) † | 0.84 (29) / 0.95 (29) † | 0.51 (16) / 0.71 (16) † | 0.61 (10) / 0.68 (9) † |

| Stock | NONPOSITIVE_RS | RSI2_PULLBACK | CLOSE_CHANNEL20_10 |
|---|---|---|---|
| RELIANCE | 0.81 (11) / 0.90 (13) | 0.87 (165) / 0.67 (163) † | 0.88 (206) / 0.80 (208) † |
| HDFCBANK | 4.60 (8) / 4.45 (8) | 0.76 (73) / 0.63 (74) † | 0.77 (142) / 0.64 (143) † |
| BHARTIARTL | Excluded: sector history | 0.70 (78) / 0.56 (75) | 0.89 (142) / 0.72 (141) † |
| ICICIBANK | 0.79 (4) / 0.75 (4) † | 1.00 (73) / 0.81 (71) † | 0.95 (156) / 0.91 (154) † |
| SBIN | 0.72 (7) / 0.70 (7) † | 0.51 (58) / 0.43 (62) † | 1.02 (166) / 0.90 (165) † |
| TCS | 0.44 (6) / 0.43 (6) | 0.60 (66) / 0.48 (68) | 0.84 (141) / 0.83 (142) † |
| BAJFINANCE | 2.73 (5) / 3.05 (5) | 0.98 (61) / 0.74 (61) † | 1.50 (129) / 1.33 (126) † |
| LT | Excluded: sector history | 0.86 (77) / 0.67 (76) † | 1.06 (146) / 0.95 (145) † |
| SUNPHARMA | 2.81 (6) / 2.71 (6) | 0.80 (75) / 0.58 (75) † | 1.05 (153) / 0.98 (152) † |
| KOTAKBANK [supplement] | 0.39 (6) / 0.75 (7) † | 0.44 (69) / 0.32 (70) | 1.23 (157) / 1.05 (158) † |

BHARTIARTL and LT sector books are excluded because their retained sector series lack 200 valid observations. This is a coverage exclusion, not a zero-return strategy. The published CSV overlays the original source admission status and flags on raw execution summaries. Economic metrics and ledgers are unchanged; the status overlay is recorded separately.

## Recent daily closed cohorts: 2024–2026

The latest partial cohort is right-censored and excludes still-open positions. PF and counts cannot certify complete account profit.

| Stock | SMA20_50 | LEADER_REFERENCE | SECTOR200_LEADER | POSITIVE_RS | NONPOSITIVE_RS | RSI2_PULLBACK | CLOSE_CHANNEL20_10 |
|---|---|---|---|---|---|---|---|
| RELIANCE | 0.35 (8) / 0.33 (8) | 0.58 (5) / 0.56 (5) | 1.85 (2) / 1.80 (2) | — (0) / — (0) | 1.85 (2) / 1.80 (2) | 0.46 (13) / 0.32 (13) | 0.28 (18) / 0.23 (19) |
| HDFCBANK | 3.36 (8) / 3.06 (8) | 4.01 (5) / 3.52 (5) | 8.52 (3) / 7.54 (3) | 0.00 (1) / 0.00 (1) | No losses (2) / No losses (2) | 1.01 (18) / 0.74 (18) | 0.56 (21) / 0.44 (22) |
| BHARTIARTL | 3.07 (6) / 2.76 (6) | — (0) / — (0) | — (0) / — (0) | — (0) / — (0) | — (0) / — (0) | 0.86 (25) / 0.61 (25) | 0.50 (25) / 0.46 (25) |
| ICICIBANK | 0.63 (8) / 0.59 (8) | 0.73 (7) / 0.69 (7) | 0.00 (5) / 0.00 (5) | 0.00 (5) / 0.00 (5) | — (0) / — (0) | 1.34 (19) / 0.99 (19) | 0.80 (25) / 0.71 (25) |
| SBIN | 0.00 (3) / 0.00 (3) | 0.00 (3) / 0.00 (3) | 0.00 (3) / 0.00 (3) | 0.00 (3) / 0.00 (3) | — (0) / — (0) | 0.77 (24) / 0.54 (24) | 1.18 (27) / 0.92 (26) |
| TCS | 0.38 (8) / 0.36 (8) | 0.03 (5) / 0.02 (5) | 0.00 (1) / 0.00 (1) | 0.00 (1) / 0.00 (1) | — (0) / — (0) | 0.66 (15) / 0.55 (16) | 0.49 (19) / 0.46 (19) |
| BAJFINANCE | 0.75 (10) / 0.73 (10) | 0.87 (9) / 0.85 (9) | 0.69 (7) / 0.67 (7) | 0.32 (6) / 0.31 (6) | No losses (1) / No losses (1) | 1.44 (13) / 0.92 (13) | 1.18 (23) / 1.04 (22) |
| LT | 0.17 (10) / 0.19 (10) | — (0) / — (0) | — (0) / — (0) | — (0) / — (0) | — (0) / — (0) | 0.48 (26) / 0.37 (26) | 0.36 (20) / 0.33 (20) |
| SUNPHARMA | 1.71 (8) / 1.66 (8) | 1.59 (4) / 1.54 (4) | 0.83 (3) / 0.80 (3) | 0.00 (2) / 0.00 (2) | No losses (1) / No losses (1) | 0.55 (18) / 0.41 (18) | 2.01 (21) / 1.62 (21) |
| KOTAKBANK | 0.85 (9) / 0.80 (9) | 0.46 (6) / 0.44 (6) | 0.00 (4) / 0.00 (4) | 0.00 (2) / 0.00 (2) | 0.00 (2) / 0.00 (2) | 1.60 (17) / 1.09 (17) | 0.51 (25) / 0.36 (25) |

## Five-minute stock-wise results

Same cell convention: CENTRAL PF (closed trades) / HEAVY PF (closed trades). Long/short books are independent alternatives, not positions to sum together.

### SMA20_50_5MIN

| Stock | Long only | Short only | Long and short |
|---|---|---|---|
| RELIANCE | 0.18 (22) / 0.00 (1) | 0.64 (28) / 1.18 (4) | 0.39 (50) / 0.59 (5) |
| HDFCBANK | 0.57 (5) / 0.00 (1) | 1.23 (14) / 0.92 (3) | 0.85 (19) / 0.47 (4) |
| BHARTIARTL | 0.21 (56) / 0.00 (10) | 0.19 (60) / 0.23 (10) | 0.20 (114) / 0.11 (20) |
| ICICIBANK | 0.58 (102) / 0.77 (21) | 0.43 (107) / 0.44 (18) | 0.52 (202) / 0.60 (39) |
| SBIN | 0.50 (122) / 0.29 (37) | 0.45 (116) / 0.56 (25) | 0.49 (231) / 0.39 (62) |
| TCS | 0.19 (50) / 0.03 (10) | 0.44 (75) / 0.43 (12) | 0.33 (123) / 0.17 (22) |
| BAJFINANCE | 0.03 (16) / 0.00 (2) | 0.31 (20) / 0.63 (3) | 0.12 (35) / 0.30 (5) |
| LT | 0.41 (81) / 0.25 (13) | 0.39 (91) / 0.33 (21) | 0.40 (169) / 0.29 (34) |
| SUNPHARMA | 0.27 (97) / 0.07 (23) | 0.42 (96) / 0.19 (27) | 0.36 (186) / 0.14 (50) |
| KOTAKBANK | 0.44 (11) / 0.00 (3) | 0.28 (15) / 0.00 (2) | 0.35 (26) / 0.00 (5) |

### OPENING_RANGE15

| Stock | Long only | Short only | Long and short |
|---|---|---|---|
| RELIANCE | 0.40 (171) / 0.48 (46) | 0.64 (185) / 0.36 (39) | 0.52 (337) / 0.43 (84) |
| HDFCBANK | 0.55 (88) / 0.89 (21) | 0.40 (70) / 0.35 (10) | 0.41 (151) / 0.65 (30) |
| BHARTIARTL | 0.58 (384) / 0.43 (114) | 0.42 (401) / 0.23 (103) | 0.50 (737) / 0.33 (211) |
| ICICIBANK | 0.59 (499) / 0.52 (171) | 0.47 (566) / 0.33 (181) | 0.51 (991) / 0.42 (338) |
| SBIN | 0.64 (660) / 0.47 (295) | 0.70 (724) / 0.53 (297) | 0.66 (1266) / 0.50 (560) |
| TCS | 0.55 (415) / 0.42 (126) | 0.52 (425) / 0.59 (107) | 0.55 (797) / 0.50 (227) |
| BAJFINANCE | 0.53 (125) / 0.39 (44) | 0.60 (105) / 0.39 (36) | 0.55 (216) / 0.40 (79) |
| LT | 0.43 (513) / 0.34 (188) | 0.58 (563) / 0.58 (166) | 0.52 (1016) / 0.46 (345) |
| SUNPHARMA | 0.53 (540) / 0.34 (210) | 0.40 (618) / 0.29 (211) | 0.46 (1097) / 0.33 (413) |
| KOTAKBANK | 0.61 (59) / 0.65 (19) | 0.36 (64) / 0.00 (13) | 0.48 (115) / 0.27 (31) |

## What survives both costs?

Counts below concern the nine available primary names; Kotak is excluded from these counts. These are retrospective closed-trade descriptions, not a historical admission screen or multiple-testing correction. Twenty trades is a sample label, not statistical validation.

| Method / book | Positive closed P&L, both costs | Also no known claims | Also ≥20 closed trades in each |
|---|---|---|---|
| SMA20_50 / LONG_ONLY | 6 | RELIANCE | RELIANCE |
| LEADER_REFERENCE / LONG_ONLY | 4 | RELIANCE, BAJFINANCE | RELIANCE, BAJFINANCE |
| SECTOR200_LEADER / LONG_ONLY | 4 | BAJFINANCE, SUNPHARMA | SUNPHARMA |
| POSITIVE_RS / LONG_ONLY | 1 | None | None |
| NONPOSITIVE_RS / LONG_ONLY | 3 | HDFCBANK, BAJFINANCE, SUNPHARMA | None |
| RSI2_PULLBACK / LONG_ONLY | 0 | None | None |
| CLOSE_CHANNEL20_10 / LONG_ONLY | 1 | None | None |
| SMA20_50_5MIN / LONG_ONLY | 0 | None | None |
| SMA20_50_5MIN / SHORT_ONLY | 0 | None | None |
| SMA20_50_5MIN / LONG_SHORT | 0 | None | None |
| OPENING_RANGE15 / LONG_ONLY | 0 | None | None |
| OPENING_RANGE15 / SHORT_ONLY | 0 | None | None |
| OPENING_RANGE15 / LONG_SHORT | 0 | None | None |

## Interpretation and research decision

- The plain daily crossover remains closed-profitable for RELIANCE under both costs, with 71/72 closed trades and no known boundary claims. This is a useful simpler comparator, not proof of a future stock-specific edge.
- RELIANCE plain-crossover 2024–2026 closes are negative: PF 0.35/0.33 on eight trades per cost, versus its positive full-history PF. A positive long-history result does not establish current persistence.
- HDFCBANK, BAJFINANCE and SUNPHARMA have positive nonpositive-RS closed results, but only 8/8, 5/5 and 6/6 closed trades respectively. Do not turn those PFs into an approved stock list.
- The RSI2 pullback has no primary stock with positive closed net P&L under both costs. The new close-channel rule has only BAJFINANCE among primary names positive under both, and its seven known unresolved entries per cost prevent complete-account interpretation.
- Neither intraday method has a primary stock/book profitable under both costs. Isolated one-cost positives have very small samples. Keep the adverse results; do not tighten stops or change thresholds in this batch to rescue them.
- The batch does not overturn the earlier universe-wide candidate assessment. Continue the frozen candidate/comparator research contract if authorized. Avoid selecting each stock’s best method from this same inspected history; all methods and outcomes belong to the trial family.

## Coverage and unresolved limitations

| Stock | Conditional five-minute sessions | Excluded sessions | First / last admitted |
|---|---|---|---|
| RELIANCE | 446 | 2392 | 2024-10-28 / 2026-12-24 |
| HDFCBANK | 241 | 2595 | 2025-08-26 / 2026-12-24 |
| BHARTIARTL | 984 | 1853 | 2021-09-27 / 2026-12-24 |
| ICICIBANK | 1328 | 1499 | 2017-07-04 / 2026-12-24 |
| SBIN | 1534 | 1303 | 2015-02-09 / 2026-12-24 |
| TCS | 1156 | 1682 | 2018-06-06 / 2026-12-24 |
| BAJFINANCE | 291 | 2547 | 2025-06-16 / 2026-12-24 |
| LT | 1324 | 1516 | 2017-07-26 / 2026-12-24 |
| SUNPHARMA | 1389 | 1451 | 2015-03-18 / 2026-12-23 |
| KOTAKBANK | 148 | 2690 | 2026-01-14 / 2026-12-24 |

Intraday source completeness and same-day OHL reconciliation gates use end-of-session evidence. They define a retrospective conditional sample, not a causal tradable-session selector. Higher slippage changes which modeled prices fit inside candle ranges and which entries fit budget; HEAVY is not CENTRAL trades with an extra fee deducted. Historical shortability/eligibility is unverified. Native provider adjustments remain uncertain; no range rescaling or filled gaps were introduced.

Current-universe/sector classification, index backcasts, source/calendar gaps, retrospective price adjustments, corporate-action completeness, excluded cash dividends and non-cash claims remain visible flags. Daily episode resets preclude reading summed stock profits as one funded portfolio. Closed PF excludes open and unresolved positions. Different strategy warmups and sector availability mean the cross-method cells do not share a common opportunity denominator. All historical outcomes have been viewed; no fresh OOS or statistically established edge is claimed.

## Unsupported families

- RELATIVE_VALUE: no paired-account/spread execution
- EVENT_MOMENTUM: no qualified historical event-surprise timestamps
- MARKET_MAKING: no orderbook/queue/inventory
- DISCRETIONARY_MACRO: no complete frozen executable thesis rule

## Verification and reproduction

Independent audit PASS: {'close_channel_source_checks': 14829, 'daily_cash_path_audits': 3388, 'daily_closed_trade_arithmetic': 7335, 'daily_signal_clock_checks': 37212, 'daily_stock_path_rows': 154, 'intraday_closed_trade_arithmetic': 21444, 'intraday_complete_account_checks': 120, 'intraday_sma_source_checks': 4843, 'intraday_stock_rows': 120, 'missing_slots_not_zero_results': 26, 'opening_range_source_checks': 27409, 'published_financial_rows_unchanged': 260, 'published_intraday_source_flag_checks': 120, 'published_source_admission_checks': 80, 'sector_financial_replays': 80, 'stocks': 10}. All 9,062 input/core/prior-result pins preserved. New signal known-answer tests and existing fee, RSI and intraday execution fixtures pass. Eighty sector/cost/stock financial paths exactly replay existing results. This is not a second independent execution engine.

Run from the project root (runner intentionally refuses to overwrite an existing manifest):

```bash
PYTHONPATH=src python3 scripts/run_top10_marketcap.py
PYTHONPATH=src python3 scripts/verify_top10_marketcap.py
PYTHONPATH=src python3 scripts/report_top10_marketcap.py
```

Files: published_stock_wise_results.csv (260 enriched stock rows), all_ranked_slot_results.csv (286 including 26 missing-history slots), daily_stock_matrix.csv, daily_stock_year_results.csv, daily_recent_results.csv, daily_closed_trades.csv, intraday_coverage.csv, daily_unresolved_claims.csv, admission_status_overlay.csv, source shards, frozen plan, manifest, tests and audit. Original execution-only stock_wise_results.csv remains intact; use published_stock_wise_results.csv for admission status and full source flags.

This requested comparison batch is complete. No UI, live order or prospective activation occurred. Seven steps remain in the previously proposed edge-research sequence; this side comparison does not complete Step 2. Product 0; original collection 0/4 remaining (0% by milestone count, not clean-history percentage). The existing prospective reservation remains inactive.
