# Stock-selection repeatability and matched random comparisons

Frozen history through **24 December 2026**. Annual selection years **2016–2026**. This extends the unchanged nonpositive-sector-RS setup; no strategy, cost, exit, parameter or website feature was added.

**Conclusion: earlier PF > 1 has not demonstrated reliable stock-selection value.** The selected book is near the matched-random middle, loses its advantage without the 2024 entry cohort, and still offers only 1–4 later trades per active stock. This is insufficient evidence, not a proof that the underlying setup can never work.

## 1. Question and frozen design

Question: does a stock’s earlier profitability improve later outcomes compared with equally sized selections from the same eligible sector/year pool?

- Keep the prior annual expanding CENTRAL-shadow PF > 1 screen, at least five trades whose entry AND exit are strictly before January 1, and no boundary claim known before that date. Five is explicitly exploratory. The inherited strict20 screen remains empty; it was not lowered silently.
- Control eligibility has the identical minimum-five/known-claim rules, but ignores PF. Random pools include the selected names; excluding winners from the control pool would change the question. No future closed trades, later claims or future profitability determines eligibility.
- Sample the same number of stocks without replacement within every selected sector/year cell, using 199 predetermined SHA256-derived seeds. Match sector, year and selection count, not training PF, exact training sample count, turnover or history of admission. Annual random draws are independent; the real screen’s persistence is not matched.
- Lock each entire selection schedule identically for CENTRAL and HEAVY. Actually execute entry permissions through the unchanged engine, retain carried positions and normal exits after deselection, and do not reset cash annually.
- Primary diagnostic fixed before random outcomes: total closed net R divided by assigned stock-years, including zero-trade slots. Every selected/random book has 175 slots. This is an exposure/opportunity-normalized research score, not a portfolio return. R is closed net P&L divided by initial modeled trade risk.
- Secondary diagnostics: equal active-stock mean net R, trade counts/expectancy, individual PF and all calendar-year omissions. No pooled PF ranking, no threshold search and no winner chosen from random replicas.

Setup unchanged: fresh stock SMA20/50 bullish cross; actual mapped sector close > SMA200; stock20 > sector20; sector20/Nifty same-endpoint growth ratio <= 1. Next observed open; ₹25,000 entry budget; ₹1 lakh independent stock/episode account; 5% stop, 10% target, bearish-cross exit, STOP_FIRST. No Nifty SMA200 gate.

CENTRAL: 0.10% slippage/5-observation cash release. HEAVY: 0.25%/10 observations. HEAVY is a joint execution stress, not slippage alone. Verified current fee rules remain unchanged and are applied historically as a scenario, not reconstructed historical broker bills.

## 2. Matched random results

| Case | Selected net R / slot | Random median | Random groups ≥ selected | Conditional +1 tail rank |
|---|---|---|---|---|
| CENTRAL | 0.093 | 0.085 | 84/199 | 0.425 |
| HEAVY | 0.073 | 0.065 | 77/199 | 0.390 |

The +1 rank is (1 + random scores at least selected) / 200. **It is not a calibrated significance p-value or project-wide multiple-testing correction.** The hypothesis and entire history were previously inspected. These are 199 selections on the same market path, not 199 independent market histories. Under this conditional comparison, selection performance is ordinary.

| Case | Selected closed | Selected mean net R | Closed net ₹ | Open / claims |
|---|---|---|---|---|
| CENTRAL | 55 | 0.296 | 19,284.39 | 1 / 0 |
| HEAVY | 57 | 0.225 | 15,298.83 | 0 / 0 |

49 stocks were selected at least once; 31 have later closed trades, 18 have none. Fourteen stocks are closed-profitable in both cases. Maximum stock sample: 4 CENTRAL / 3 HEAVY; all fewer than five. One CENTRAL GLAXO position remains open (entry 1 December 2026); its exit P&L is not invented. No selected or random native boundary claim occurred; other frozen source claims/coverage flags remain.

Random CENTRAL books have 48–72 closed trades (median61), HEAVY47–72 (median60). Some controls retain open positions: 66/199 CENTRAL books and93/199 HEAVY books. Closed scores are not complete marked-total-return accounts; outcome censoring and different stock histories remain limitations.

| Secondary equal-active-stock metric | Selected | Random median | Random ≥ selected |
|---|---|---|---|
| CENTRAL | 0.136 | 0.205 | 140/199 |
| HEAVY | 0.128 | 0.148 | 108/199 |

This secondary metric gives each stock with closed trades equal weight and conditions on having outcomes; it does not replace the predeclared primary statistic. It also provides no convincing superiority.

## 3. Dependence on 2024 and every other year

| Case excluding2024 | Selected R/slot | Random median | Random ≥ selected |
|---|---|---|---|
| CENTRAL | 0.008 | 0.035 | 145/199 |
| HEAVY | -0.015 | 0.007 | 148/199 |

Without2024, selected CENTRAL has41 closed trades/+0.02754 mean netR/₹1,967.82; HEAVY has43/−0.05076R/−₹1,907.52. The normalized opportunity score uses147 remaining stock-year slots. These are fixed-ledger entry-cohort omissions, not counterfactual executions without2024, new entry rules or confidence intervals. Existing trade paths and selection lists are retained.

| Omitted entry year | C selected R/slot | C random ≥ selected | H selected R/slot | H random ≥ selected |
|---|---|---|---|---|
| 2016 | 0.100 | 84/199 | 0.081 | 77/199 |
| 2017 | 0.094 | 90/199 | 0.074 | 85/199 |
| 2018 | 0.090 | 73/199 | 0.070 | 71/199 |
| 2019 | 0.094 | 84/199 | 0.074 | 77/199 |
| 2020 | 0.084 | 84/199 | 0.064 | 77/199 |
| 2021 | 0.090 | 76/199 | 0.074 | 65/199 |
| 2022 | 0.127 | 85/199 | 0.099 | 81/199 |
| 2023 | 0.128 | 49/199 | 0.108 | 50/199 |
| 2024 | 0.008 | 145/199 | -0.015 | 148/199 |
| 2025 | 0.102 | 85/199 | 0.091 | 71/199 |
| 2026 | 0.105 | 78/199 | 0.088 | 79/199 |

Whole calendar cohorts are retained in each comparison, preserving common market shocks across stocks. Zero-trade years are retained. No trade-IID confidence interval or claim that eleven correlated/partial years are eleven independent regimes is made. The sensitivity to2024 remains the economically important failure.

## 4. Selected versus eligible, unselected stocks

The complement book actually executes stocks that met minimum-history/no-prior-claim eligibility but failed PF > 1 within the same active sector/year cells. Standardize its cell mean R per assigned stock-year using the selected cell counts as weights; this prevents unequal sector/year counts from deciding the comparison. No contemporaneous or future PF is used.

| Scope | Case | Selected R/slot | Unselected standardized | Difference |
|---|---|---|---|---|
| All years | CENTRAL | 0.093 | 0.070 | 0.023 |
| Without2024 | CENTRAL | 0.008 | 0.042 | -0.034 |
| All years | HEAVY | 0.073 | 0.035 | 0.039 |
| Without2024 | HEAVY | -0.015 | 0.001 | -0.016 |

The positive full-period difference reverses when2024 is omitted in both cost cases. Therefore the earlier-PF screen has not shown dependable persistence outside that cohort. Sector/year matching does not remove size, liquidity, current-universe survivorship, stock-history-length or turnover differences.

## 5. Every selected stock with later closed trades

PF uses closed net rupee gains/losses. “No losses” means no closed losing trades in this tiny sample; it does not imply an infinite reliable edge. Every row below is SMALL SAMPLE (<5 trades per cost case).

| Stock | Central PF / n | Higher-cost PF / n | Central net ₹ | Higher-cost net ₹ |
|---|---|---|---|---|
| APOLLOHOSP | 0.00 / 1 | 0.00 / 1 | -1,265.40 | -1,300.80 |
| AVANTIFEED | 0.00 / 1 | 0.00 / 1 | -1,320.32 | -1,357.73 |
| BAJAJFINSV | 1.66 / 2 | 0.42 / 3 | 345.68 | -1,072.58 |
| BAJAJHLDNG | 0.00 / 1 | 0.00 / 1 | -1,312.06 | -1,348.81 |
| BALRAMCHIN | 0.90 / 3 | 0.87 / 3 | -258.13 | -365.50 |
| BANKINDIA | No losses / 2 | No losses / 2 | 4,852.80 | 4,843.76 |
| BSE | 1.94 / 2 | 1.89 / 2 | 1,148.65 | 1,117.25 |
| CAMS | 0.00 / 1 | 0.00 / 1 | -1,262.44 | -1,300.04 |
| CANFINHOME | 1.81 / 2 | 1.76 / 2 | 1,070.05 | 1,036.90 |
| COFORGE | No losses / 1 | No losses / 1 | 2,022.63 | 2,025.82 |
| COHANCE | 0.00 / 2 | 0.00 / 2 | -2,642.11 | -2,717.02 |
| DABUR | 1.77 / 2 | 1.73 / 2 | 1,041.27 | 1,012.32 |
| DIVISLAB | 1.22 / 3 | 0.92 / 3 | 381.78 | -196.46 |
| EMAMILTD | No losses / 2 | No losses / 2 | 4,799.94 | 4,805.74 |
| FORTIS | 5.38 / 4 | No losses / 3 | 5,888.18 | 7,140.60 |
| GLAXO | 0.00 / 1 | 0.00 / 2 | -1,261.64 | -2,556.13 |
| GODFRYPHLP | 0.00 / 1 | 0.00 / 1 | -1,234.00 | -1,270.31 |
| HDFCBANK | No losses / 2 | No losses / 2 | 4,667.33 | 4,673.43 |
| HINDUNILVR | 0.00 / 1 | 0.00 / 1 | -1,296.59 | -1,332.59 |
| IPCALAB | 0.00 / 1 | 0.00 / 1 | -1,329.73 | -1,366.03 |
| M&MFIN | No losses / 1 | No losses / 1 | 2,415.31 | 2,419.91 |
| MFSL | 1.12 / 3 | 1.07 / 3 | 257.31 | 153.46 |
| MUTHOOTFIN | 0.00 / 1 | 0.00 / 1 | -1,889.57 | -1,958.87 |
| NH | No losses / 1 | No losses / 1 | 2,404.71 | 2,408.21 |
| OFSS | 0.69 / 3 | 0.68 / 3 | -769.83 | -837.54 |
| PETRONET | 0.00 / 1 | 0.00 / 2 | -1,335.38 | -2,352.28 |
| RKFORGE | 0.00 / 1 | 0.00 / 1 | -1,318.26 | -1,356.96 |
| SUNDARMFIN | 3.43 / 3 | 3.34 / 3 | 3,191.16 | 3,160.14 |
| SUNPHARMA | No losses / 1 | No losses / 1 | 2,412.21 | 2,415.96 |
| TATACONSUM | 0.91 / 3 | 0.89 / 3 | -241.78 | -314.34 |
| VBL | 1.87 / 2 | 1.82 / 2 | 1,122.62 | 1,089.32 |

Selected names with no later closed evidence: AAVAS, ANGELONE, BAJFINANCE, BIOCON, CASTROLIND, CEATLTD, CHENNPETRO, ICICILIFE, IDFCFIRSTB, MOTILALOFS, NEULANDLAB, POONAWALLA, RECLTD, SAMMAANCAP, UTIAMC, WIPRO, YESBANK, ZENSARTECH. These are unresolved evidence, not zero expectancy or losses.

Stock-wise PF/counts for all500 names under selected, unselected and eligible books are in stock_wise_later_results.csv and all500_stock_findings.csv. All49 selected-name rows include earlier selection years and both-cost outcomes in selected_stock_findings.csv. Earlier training PF/counts and claim dates are published separately in annual_training.csv. No stock is promoted as a validated trading candidate.

## 6. Every annual result

| Entry year | Names selected | Central closed / meanR | Heavy closed / meanR |
|---|---|---|---|
| 2016 | 2 | 1 / -1.076 | 1 / -1.104 |
| 2017 | 2 | 0 / — | 0 / — |
| 2018 | 3 | 2 / 0.438 | 2 / 0.424 |
| 2019 | 2 | 0 / — | 0 / — |
| 2020 | 4 | 1 / 1.943 | 1 / 1.946 |
| 2021 | 13 | 4 / 0.434 | 5 / 0.177 |
| 2022 | 20 | 6 / -0.573 | 5 / -0.495 |
| 2023 | 20 | 8 / -0.452 | 8 / -0.489 |
| 2024 | 28 | 14 / 1.082 | 14 / 1.074 |
| 2025 | 36 | 13 / 0.162 | 14 / 0.016 |
| 2026 | 45 | 6 / 0.433 | 7 / 0.201 |

2026 is partial through24December, with right-censored outcomes. Years refer to entry dates; these are not calendar realized portfolio returns.

## 7. Functional verification and reproducibility

Four worker processes completed500 stocks in 16.0 seconds. Exactly778 distinct effective stock admission schedules were actually replayed, with reuse only where annual permissions were identical at every qualified underlying BUY year. All35,497 annual assignments remain explicit, including no-signal slots. Caching shares calculations, not economic assumptions or independent observations. Both cost lists are locked identically.

| Independent check | Count |
|---|---|
| source_pins_preserved | 6244 |
| independent_training_checks | 5500 |
| random_sector_year_draw_checks | 11741 |
| assignment_cache_checks | 101000 |
| actual_unique_schedule_fills | 1998 |
| actual_unique_schedule_closed_trades | 996 |
| actual_buy_clocks | 1002 |
| expanded_closed_permission_checks | 24509 |
| selected_exact_financial_paths | 14796 |
| book_totals | 404 |
| yearly_rows | 4444 |
| year_omission_rows | 4444 |
| stock_PF_rows | 3000 |
| random_ranks | 24 |
| standardized_comparisons | 24 |

Eight new matched-draw/eligibility/no-future-dependence fixtures, ten existing annual-selection fixtures and ten existing verified-fee regressions pass (28 functional fixtures, not28 statistical tests). Raw source training decisions, random assignment quotas/seeds, source clocks, event-adjusted quantities, trade fees/P&L, stock PF, annual totals, all year omissions and conditional ranks are independently reconciled. Every old source/code/result preservation pin remains unchanged. Selected daily financial-path hashes exactly reproduce the prior walk-forward book. This is not a second independently implemented economic engine.

A first attempt stopped at a duplicate cost keyword in the parity receipt; its files are retained under outputs/stock-selection-repeatability-v1-attempt1. Rules, seeds and policy stayed fixed. An initial verifier wrongly assumed fill quantities could not change across a bonus/split; CAMS showed6 purchased units becoming30 before sale under the existing factor5 event. The corrected verifier replays stored unit events before fills; no economic engine or outcomes changed. The failed audit log remains preserved.

## 8. Data limitations and decision

The historical universe and sector mapping are current, not reconstructed point-in-time membership. Sector backcasts/publication clocks, provider price adjustment basis, identity and corporate-action continuity, calendars, omitted dividends/distributions, exclusions and unsupported economic boundaries retain their original flags.345 stocks map to12 sector indices with200-history;135 short-sector histories,20 unmapped and3 underlying asset-scope exclusions remain as recorded (categories are not additive qualification counts). Future claim dates are not used to screen earlier stocks. No new gap repair, source collection, retrospective favorable admission or feature expansion occurred.

**Decision:** retain this setup as an exploratory historical result, but do not use its earlier PF screen as a validated stock-identification edge. It does not clearly beat matched random selection, its relative advantage reverses without2024, and individual later samples cannot support reliable stock-level estimates. Do not optimize the PF threshold, minimum trades, chosen sectors or random seed to rescue this result. If pursued, the next useful evidence is a separately frozen genuinely unseen observation period, requiring explicit authorization; prospective observation remains inactive.

**Remaining:** one existing prospective-shadow research milestone INACTIVE. Product0; original collection0/4 remaining (0% by milestone count, not historical-data cleanliness). No live orders, UI edits, deployment or Git push/commit.

## Numerical appendices and replay

- analysis_plan.json, manifest.json, policy config/research/stock_selection_repeatability_v1.json: frozen design/source pins.
- assignments.csv, matched_cells.csv, annual_training.csv: all annual decisions, eligible pools and random assignments.
- stock_wise_later_results.csv, selected_stock_findings.csv, all500_stock_findings.csv: individual PF/counts and limitations.
- actual_trade_ledger.csv, pending_entries.csv, stocks/*.json.gz: actual unique execution schedules/fills/events and expanded attribution.
- book_results.csv, yearly_results.csv, all_year_omissions.csv: selected/control counts and closed outcomes.
- matched_random_comparisons.csv, secondary_equal_stock_comparison.csv, selected_unselected_standardized.csv: every predeclared comparison.
- independent_verification.json, selected_replay_parity.csv, test logs, input_capsule and receipt.json: reproducibility and audit evidence.

Replay scripts: scripts/run_stock_selection_repeatability.py (refuses overwrite); scripts/analyse_stock_selection_repeatability.py; scripts/verify_stock_selection_repeatability.py; scripts/report_stock_selection_repeatability.py. Retain original absolute source paths/hashes and use a separate output directory for a new execution.
