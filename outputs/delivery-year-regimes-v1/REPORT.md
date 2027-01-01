# Year-by-year delivery results and fixed market regime study

The saved delivery setup and corrected cost scenarios are unchanged. This study labels existing trades using pre-entry market information; no filtered strategy has been simulated and no historical winner is deployed. Every original closed trade, pending outcome and data flag remains.

## Fixed classifiers

| Classifier | Definition, fixed before this diagnostic |
|---|---|
| Trend structure | Nifty close strictly above/not above its 200-observation SMA; SMA200 strictly rising/nonrising versus 20observations earlier. Four states, 220observed closes required. Equality is not above/nonrising. |
| Volatility | Sample standard deviation (ddof1) of 20 simple close-to-close returns ×√252; above 20% or at/below 20% annualised. Fixed round threshold, not selected for maximum PF. |
| Joint label | Trend state × volatility state: all 8 possible cells plusUNKNOWN. |
| Information clock | Exact saved setup-source session, strictly before entry. No entry-day close, future rolling window, as-of substitution or backfill. |
| Missing data | Warmup, blocked/conflicted or missing exact source →UNKNOWN. No trade dropped for an unknown label. |

The setup already requires Nifty above SMA200. Hence all actual entries occupy only the four ABOVE cells; bearish cells have zero setup trades. These ledgers cannot compare bullish versus bearish-market strategy performance. A label can change after entry, but no additional exit or gate is introduced. Current observed-close and historical-publication limitations remain; backward-looking formulas do not certify actual historical data availability.

## Every entry year,2000–2026

Cells are closed-trade means after corrected fees and modeled fills. R uses each trade’s original modeled initial risk. These are descriptive trade averages across independent stock/episode accounts, not a shared-capital portfolio, pooled stock PF or calendar-year account return. Entry cohorts follow actual saved exits through 24 December 2026.

| Entry year | CENTRAL closed | CENTRAL net winners % | CENTRAL mean net R | HEAVY closed | HEAVY mean net R | CENTRAL open / boundary |
|---|---:|---:|---:|---:|---:|---:|
| 2000 | 0 | — | — | 0 | — | 0 / 0 |
| 2001 | 0 | — | — | 0 | — | 0 / 0 |
| 2002 | 0 | — | — | 0 | — | 0 / 0 |
| 2003 | 5 | 80.0 | 1.342 | 5 | 1.338 | 0 / 0 |
| 2004 | 7 | 28.6 | -0.192 | 7 | -0.532 | 0 / 3 |
| 2005 | 18 | 44.4 | 0.056 | 19 | -0.350 | 0 / 12 |
| 2006 | 8 | 25.0 | -0.440 | 7 | -0.600 | 0 / 2 |
| 2007 | 82 | 51.2 | 0.491 | 84 | 0.497 | 0 / 1 |
| 2008 | 10 | 30.0 | -0.479 | 9 | -0.604 | 0 / 0 |
| 2009 | 31 | 38.7 | 0.041 | 27 | -0.266 | 0 / 3 |
| 2010 | 60 | 45.0 | 0.281 | 62 | 0.251 | 0 / 0 |
| 2011 | 38 | 23.7 | -0.468 | 36 | -0.416 | 0 / 0 |
| 2012 | 32 | 25.0 | -0.425 | 36 | -0.420 | 0 / 6 |
| 2013 | 28 | 50.0 | 0.463 | 27 | 0.504 | 0 / 23 |
| 2014 | 95 | 48.4 | 0.382 | 93 | 0.298 | 0 / 20 |
| 2015 | 67 | 38.8 | 0.041 | 70 | 0.101 | 0 / 3 |
| 2016 | 58 | 46.6 | 0.337 | 59 | 0.244 | 0 / 9 |
| 2017 | 165 | 46.1 | 0.270 | 170 | 0.205 | 0 / 22 |
| 2018 | 152 | 25.0 | -0.329 | 142 | -0.389 | 0 / 0 |
| 2019 | 153 | 24.2 | -0.381 | 153 | -0.413 | 0 / 0 |
| 2020 | 140 | 45.7 | 0.307 | 138 | 0.262 | 0 / 0 |
| 2021 | 206 | 47.6 | 0.355 | 206 | 0.310 | 0 / 0 |
| 2022 | 247 | 21.5 | -0.458 | 237 | -0.503 | 0 / 0 |
| 2023 | 315 | 54.6 | 0.541 | 327 | 0.505 | 0 / 0 |
| 2024 | 391 | 37.1 | 0.029 | 376 | -0.002 | 0 / 0 |
| 2025 | 275 | 34.2 | -0.037 | 283 | -0.073 | 0 / 0 |
| 2026 (partial) | 137 | 10.2 | -0.820 | 139 | -0.827 | 9 / 0 |

No closed setup trades in2000–2002 is not a statement that no stock prices exist in those years. Early source, peer/market warmup, universe coverage and setup gates condition which trades are possible. Earlier known held-boundary claims are explicitly shown, so their closed means are incomplete economic outcomes. Partial 2026 has 9 CENTRAL / 8 HEAVY open entries. There is no forced liquidation or invented exit P&L.

## Full-history joint regime slices

These sums contain correlated stocks on shared market dates. Counts are not independent sample sizes; all stock-wise PF/n values remain separately available.

| Entry regime | CENTRAL closed / mean net R | HEAVY closed / mean net R | CENTRAL open / boundary |
|---|---:|---:|---:|
| Above200, rising200, vol≤20% | 2284 / 0.005 | 2282 / -0.023 | 9 / 91 |
| Above200, rising200, vol>20% | 250 / 0.223 | 242 / 0.124 | 0 / 13 |
| Above200, nonrising200, vol≤20% | 155 / 0.175 | 155 / 0.130 | 0 / 0 |
| Above200, nonrising200, vol>20% | 31 / 0.017 | 33 / -0.073 | 0 / 0 |

The large rising/≤20%group is near-flat under CENTRAL and negative under HEAVY over full history. The other groups are smaller, and their signs and magnitudes vary by period. A profitable average slice is neither a calibrated trade probability nor stock-specific evidence of a stable edge.

## Earlier versus latest period

Every fixed cohort is exported; the comparison below shows the previously fixed2020–2023and2024–2026windows.

| Entry regime | 2020–2023 CENTRAL n / net R | 2024–2026 CENTRAL n / net R | Latest HEAVY n / net R |
|---|---:|---:|---:|
| Above200, rising200, vol≤20% | 763 / 0.187 | 673 / -0.186 | 672 / -0.207 |
| Above200, rising200, vol>20% | 56 / 0.021 | 54 / 0.435 | 49 / 0.328 |
| Above200, nonrising200, vol≤20% | 85 / 0.300 | 54 / -0.077 | 53 / -0.099 |
| Above200, nonrising200, vol>20% | 4 / 1.187 | 22 / -0.225 | 24 / -0.324 |

The dominant rising-average/≤20%volatility cell changes from profitable earlier to losing latest. Thus the new label does not by itself fix the2024–2026 weakness. The latest rising/>20%cell looks favorable, but every one of its 54 CENTRAL closed trades is from 2024, across only 16 distinct signal dates (maximum 6 stocks on one signal date). There are zero such entries in 2025 or 2026. Calling this a validated high-volatility filter would confuse one-year exposure, correlated entries and market regime.

## Joint regimes in each recent year

Zero means no closed-trade evidence, not an observed loss. All27years and zero-entry cells are available in year_regime_results.csv.

| Year | Entry regime | CENTRAL n / mean net R | HEAVY n / mean net R |
|---|---|---:|---:|
| 2020 | Above200, rising200, vol≤20% | 82 / 0.140 | 79 / 0.121 |
| 2020 | Above200, rising200, vol>20% | 0 / — | 0 / — |
| 2020 | Above200, nonrising200, vol≤20% | 54 / 0.495 | 55 / 0.397 |
| 2020 | Above200, nonrising200, vol>20% | 4 / 1.187 | 4 / 1.181 |
| 2021 | Above200, rising200, vol≤20% | 172 / 0.369 | 172 / 0.318 |
| 2021 | Above200, rising200, vol>20% | 34 / 0.285 | 34 / 0.271 |
| 2021 | Above200, nonrising200, vol≤20% | 0 / — | 0 / — |
| 2021 | Above200, nonrising200, vol>20% | 0 / — | 0 / — |
| 2022 | Above200, rising200, vol≤20% | 194 / -0.532 | 187 / -0.579 |
| 2022 | Above200, rising200, vol>20% | 22 / -0.386 | 21 / -0.376 |
| 2022 | Above200, nonrising200, vol≤20% | 31 / -0.040 | 29 / -0.102 |
| 2022 | Above200, nonrising200, vol>20% | 0 / — | 0 / — |
| 2023 | Above200, rising200, vol≤20% | 315 / 0.541 | 327 / 0.505 |
| 2023 | Above200, rising200, vol>20% | 0 / — | 0 / — |
| 2023 | Above200, nonrising200, vol≤20% | 0 / — | 0 / — |
| 2023 | Above200, nonrising200, vol>20% | 0 / — | 0 / — |
| 2024 | Above200, rising200, vol≤20% | 337 / -0.036 | 327 / -0.051 |
| 2024 | Above200, rising200, vol>20% | 54 / 0.435 | 49 / 0.328 |
| 2024 | Above200, nonrising200, vol≤20% | 0 / — | 0 / — |
| 2024 | Above200, nonrising200, vol>20% | 0 / — | 0 / — |
| 2025 | Above200, rising200, vol≤20% | 201 / -0.016 | 208 / -0.048 |
| 2025 | Above200, rising200, vol>20% | 0 / — | 0 / — |
| 2025 | Above200, nonrising200, vol≤20% | 52 / -0.039 | 51 / -0.059 |
| 2025 | Above200, nonrising200, vol>20% | 22 / -0.225 | 24 / -0.324 |
| 2026 | Above200, rising200, vol≤20% | 135 / -0.816 | 137 / -0.823 |
| 2026 | Above200, rising200, vol>20% | 0 / — | 0 / — |
| 2026 | Above200, nonrising200, vol≤20% | 2 / -1.075 | 2 / -1.104 |
| 2026 | Above200, nonrising200, vol>20% | 0 / — | 0 / — |

In partial 2026,135 of 137 CENTRAL closed trades fall in the rising/≤20%cell and two in the nonrising/≤20%cell. Both lose. That is an important failure observation, but the absent high-volatility cells cannot tell us how this setup would have performed there during 2026.

## Stock-wise PF and sample counts

Previously discussed names are shown without PF ranking. Cells are CENTRAL full-history PF / closed trades within the indicated entry regime. The full17000-row stock_regime_results.csv retains all500stocks, both scenarios, all marginal/joint classes, empty cells and open/boundary counts.

| Stock | Rising / vol≤20% | Rising / vol>20% | Nonrising / vol≤20% | Nonrising / vol>20% |
|---|---:|---:|---:|---:|
| JINDALSTEL | 0.88 / 7 | No losses / 2 | 5.52 / 4 | — / 0 |
| LT | 1.81 / 7 | — / 0 | 0.00 / 1 | — / 0 |
| M&M | 2.21 / 9 | 0.00 / 1 | — / 0 | — / 0 |
| COFORGE | 0.87 / 9 | 3.45 / 3 | No losses / 1 | — / 0 |
| HINDUNILVR | 2.25 / 9 | 1.74 / 2 | 0.00 / 1 | — / 0 |
| ABB | 2.32 / 7 | 5.56 / 4 | — / 0 | — / 0 |

For example,COFORGE’s rising/≤20%sample has PF0.87over 9 closed trades versus 3.45 over 3 rising/>20%trades. M&M has PF 2.21 over 9 rising/≤20%trades but a single losing rising/>20%trade. These differences are sparse, inspected outcomes—not proof that the same regime restriction works for every stock. No-loss samples are labelled rather than promoted via infinite-PF ranking.

## Scope and limitations

- The fixed classifier uses price-index closes only; no supervised targets, outcome-trained model, quantile fitting, parameter grid or optimizer.20%is a predeclared heuristic threshold, not statistically validated.
- Full-history results were already viewed. This is exploratory conditional analysis, not freshOOS, a project-wide multiplicity-controlled claim or a selected live/paper rule. All marginal/joint cells are published; none is chosen as the final filter.
- Subsetting already executed trades is not a filtered-strategy resimulation. Skipped trades can change later occupancy, cash availability, quantities and entry acceptance. Any later execution comparison must actually rerun the engine under a separately frozen filter.
- Each stock still has fewer than 20 full setup closed trades; regime/year splits make samples smaller. Statistical independence is not inferred from the number of correlated stock entries. Partial 2026 and all pending claims remain unpriced.
- CENTRAL slippage 0.1% and HEAVY 0.25% plus 5/10 observed-session cash-release delays remain. HEAVY is joint execution stress. Current fees uniformly applied historically are not actual historical fee reconstruction.
- Current-universe survivorship, retrospective industry/peer labels, provider price adjustments, identity/action/calendar uncertainty, historical information availability and omitted distributions remain. A known pre-entry formula is not a source-data certification.

## Verification and files

Nine known-answer tests PASS, including strict pre-entry source clocks, warmup/equality handling, conflicting inputs, high volatility, missing exact source and append-future invariance. Independent Fraction SMA/independent sample-volatility checks cover 6708 benchmark dates;5432 closed trades are byte-for-field unchanged;5660 closed/pending source-fill clocks match;54 annual rows and every year/axis/stock partition reconcile. All 559 prior source/result/policy/site pins remain unchanged. A decimal28stock-summary rounding mismatch was retained in attempt-default-decimal28; fixed 60-digit diagnostic arithmetic then passes without rule, label or trade changes.

- yearly_results.csv: every entry year2000–2026, both costs, n/wins/returns/open/claims.
- stock_yearly_results.csv: original dense27000stock/year/cost rows, identical to prior verified output.
- benchmark_labels.csv:6708date-level classifier inputs and labels.
- labelled_trades.csv and labelled_pending.csv: exact source-session labels for every closed/open/unresolved entry.
- regime_results.csv and year_regime_results.csv: all marginal/joint labels, including zero-entry cells.
- stock_regime_results.csv:17000dense stock/cost/regime rows with PF/n and flags.
- stock_year_regime_results.csv:14471nonempty stock/year/regime rows; missing rows mean no filled entries, not loss or qualification.
- stock_cohort_regime_results.csv and cohort_regime_results.csv: all fixed historical cohort comparisons.
- regime_sample_concentration.csv: entry-year and distinct-market-date concentration.
- classifier_policy.json,analysis_plan.json,trial_register.json,execution_manifest.json,independent_verification.json,receipt.json and input_capsule: reproducibility.

## Next research decision

The fixed classifier study is complete. The next useful step would be one separately declared regime-filter execution experiment, retaining all annual/stock results and costs, rather than selecting a winning cell from these tables and presenting it as proven. No such execution filter is active. One existing prospective-shadow research milestone remains INACTIVE; product 0 remaining; collection 0/4 remaining (0% by milestone count,not historical-data cleanliness). No live orders.
