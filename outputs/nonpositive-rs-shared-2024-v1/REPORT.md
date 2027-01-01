# 2024-start shared capital: nonpositive sector RS versus sector-200 leadership

**The recent-start account removes the inherited historical locks, but the unchanged candidate fails the frozen absolute-profitability criterion. Decision: RETIRE_SETUP_CANDIDATE under this contract; do not advance it to trading or choose the profitable symbol ordering.** The RS filter improves on the comparator in every matched historical scenario, yet HEAVY/ascending priority loses money. This is a conditional diagnostic, not proof that the RS idea can never work.

## Frozen scope and unchanged rules

Separate flat ₹1,00,000 account at 1 January 2024; no inherited holdings, cash credits or locks. Retain the full pre-2024 indicator history and exactly the saved causal admission flags. This changes the initial account date only, not the trading rules. No cash resets after initialization. Requested end: 24 December 2026; 2026 is partial. The failed 2000-start run remains intact.

Existing 500-stock universe; no PF screen, top-ten selection, sector whitelist or stock ranking. Both methods retain fresh stock 20/50 bullish cross, sector>SMA200, stock 20 return > sector 20 return, next observed open, ₹25,000 entry notional, maximum 4 positions, 5% stop, 10% target, bearish-cross exit, STOP_FIRST, NATIVE. Candidate adds sector 20/Nifty same-endpoint growth ratio<=1; comparator omits only that sign gate. Unknown inputs remain blocked.

CENTRAL: 0.10% adverse slippage and 5 retained-stock-observation cash release. HEAVY: 0.25% and 10 observations. Reuse the same verified current Zerodha/NSE tariff and same-day fee reclassification. These are historical fee scenarios, not reconstructed contract notes. Both symbol priorities are sensitivities, not alternatives from which to pick a historical winner. No parameter/date grid or feature development.

## Actual shared-account results

**Account change includes the saved mark-to-market value of ordinary open positions after entry fees. Future exit fees are not charged until a sale. Closed P&L is shown separately. Prices are conditional research inputs, not certified historical economic values.**

| Setup | Cost | Priority | Closed trades | Closed net₹ | Ending model equity₹ | Account change₹ / return% | Max drawdown% | Open / unresolved |
|---|---|---|---|---|---|---|---|---|
| NONPOSITIVE_RS | CENTRAL | SYMBOL_ASC | 126 | 4,047.72 | 104,179.46 | 4,179.46 / 4.18 | 17.66 | 2 / 0 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_DESC | 128 | 37,747.63 | 138,217.06 | 38,217.06 / 38.22 | 9.59 | 3 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_ASC | 99 | -3,712.13 | 96,224.77 | -3,775.23 / -3.78 | 14.84 | 1 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_DESC | 106 | 13,785.61 | 113,722.51 | 13,722.51 / 13.72 | 9.41 | 1 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_ASC | 126 | -51,644.05 | 48,516.79 | -51,483.21 / -51.48 | 52.59 | 1 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_DESC | 134 | -32,565.04 | 67,365.37 | -32,634.63 / -32.63 | 44.35 | 2 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_ASC | 114 | -15,290.34 | 85,632.08 | -14,367.92 / -14.37 | 17.56 | 3 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_DESC | 136 | -880.20 | 98,541.16 | -1,458.84 / -1.46 | 22.75 | 1 / 0 |

## Matched candidate-minus-comparator comparison

| Cost | Priority | Incremental model account change₹ | Candidate drawdown% | Comparator drawdown% |
|---|---|---|---|---|
| CENTRAL | SYMBOL_ASC | 55,662.67 | 17.66 | 52.59 |
| CENTRAL | SYMBOL_DESC | 70,851.69 | 9.59 | 44.35 |
| HEAVY | SYMBOL_ASC | 10,592.69 | 14.84 | 17.56 |
| HEAVY | SYMBOL_DESC | 15,181.35 | 9.41 | 22.75 |

Beating a losing comparator is not sufficient. Candidate CENTRAL returns differ from +4.18% to +38.22% between priorities; HEAVY differs from −3.78% to +13.72%. Alphabetical ordering has no validated predictive meaning here. Selecting reverse order after seeing these results would add hindsight selection.

## Fees and gross behavior

| Setup | Cost | Priority | Closed gross after slippage₹ | Closed fees₹ | Closed net₹ | Open mark after entry fees₹ |
|---|---|---|---|---|---|---|
| NONPOSITIVE_RS | CENTRAL | SYMBOL_ASC | 12,436.05 | 8,388.33 | 4,047.72 | 131.74 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_DESC | 46,233.25 | 8,485.62 | 37,747.63 | 469.43 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_ASC | 2,798.95 | 6,511.08 | -3,712.13 | -63.10 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_DESC | 20,874.70 | 7,089.09 | 13,785.61 | -63.10 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_ASC | -43,479.20 | 8,164.85 | -51,644.05 | 160.84 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_DESC | -23,739.15 | 8,825.89 | -32,565.04 | -69.59 |
| SECTOR200_LEADER | HEAVY | SYMBOL_ASC | -7,865.70 | 7,424.64 | -15,290.34 | 922.42 |
| SECTOR200_LEADER | HEAVY | SYMBOL_DESC | 8,174.55 | 9,054.75 | -880.20 | -578.64 |

The failing candidate HEAVY/ASC has ₹2,798.95 closed gross after modeled slippage and ₹6,511.08 round-trip charges, leaving −₹3,712.13 closed net. Its open position adds −₹63.10, producing −₹3,775.23 model account change. CENTRAL-minus-HEAVY is not a pure cost estimate: fills, quantity, funding availability and the admitted portfolio differ.

## Calendar-year account changes

Cash and positions carry across years. Annual model account changes differ from exit-year closed-trade P&L because positions can be held across year-end. No annual return is computed by resetting to ₹1 lakh.

| Setup | Cost | Priority | Year | Start equity₹ | End equity₹ | Model change₹ / % | Closed trades | Closed net₹ | Occupied / locked slots |
|---|---|---|---|---|---|---|---|---|---|
| NONPOSITIVE_RS | CENTRAL | SYMBOL_ASC | 2024 | 100,000.00 | 113,269.25 | 13,269.25 / 13.27 | 54 | 12,044.91 | 3 / 0 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_ASC | 2025 | 113,269.25 | 105,636.63 | -7,632.62 / -6.74 | 40 | -6,999.75 | 2 / 0 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_ASC | 2026* | 105,636.63 | 104,179.46 | -1,457.17 / -1.38 | 32 | -997.44 | 2 / 0 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_DESC | 2024 | 100,000.00 | 120,517.57 | 20,517.57 / 20.52 | 55 | 19,293.23 | 3 / 0 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_DESC | 2025 | 120,517.57 | 124,963.92 | 4,446.35 / 3.69 | 37 | 2,070.72 | 3 / 0 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_DESC | 2026* | 124,963.92 | 138,217.06 | 13,253.14 / 10.61 | 36 | 16,383.68 | 3 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_ASC | 2024 | 100,000.00 | 98,424.00 | -1,576.00 / -1.58 | 44 | -1,815.78 | 2 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_ASC | 2025 | 98,424.00 | 97,041.62 | -1,382.38 / -1.40 | 29 | -3,006.42 | 2 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_ASC | 2026* | 97,041.62 | 96,224.77 | -816.85 / -0.84 | 26 | 1,110.07 | 1 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_DESC | 2024 | 100,000.00 | 106,325.45 | 6,325.45 / 6.33 | 44 | 5,793.46 | 2 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_DESC | 2025 | 106,325.45 | 113,053.05 | 6,727.60 / 6.33 | 32 | 4,671.09 | 3 / 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_DESC | 2026* | 113,053.05 | 113,722.51 | 669.46 / 0.59 | 30 | 3,321.06 | 1 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_ASC | 2024 | 100,000.00 | 89,999.64 | -10,000.36 / -10.00 | 56 | -10,215.80 | 3 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_ASC | 2025 | 89,999.64 | 71,616.23 | -18,383.41 / -20.43 | 39 | -18,480.69 | 1 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_ASC | 2026* | 71,616.23 | 48,516.79 | -23,099.44 / -32.25 | 31 | -22,947.56 | 1 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_DESC | 2024 | 100,000.00 | 98,197.41 | -1,802.59 / -1.80 | 57 | -3,812.76 | 3 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_DESC | 2025 | 98,197.41 | 88,777.40 | -9,420.01 / -9.59 | 39 | -10,630.86 | 3 / 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_DESC | 2026* | 88,777.40 | 67,365.37 | -21,412.03 / -24.12 | 38 | -18,121.42 | 2 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_ASC | 2024 | 100,000.00 | 95,572.78 | -4,427.22 / -4.43 | 46 | -4,376.06 | 2 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_ASC | 2025 | 95,572.78 | 90,852.46 | -4,720.32 / -4.94 | 36 | -5,405.15 | 2 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_ASC | 2026* | 90,852.46 | 85,632.08 | -5,220.38 / -5.75 | 32 | -5,509.13 | 3 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_DESC | 2024 | 100,000.00 | 115,235.93 | 15,235.93 / 15.24 | 50 | 13,864.61 | 2 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_DESC | 2025 | 115,235.93 | 110,032.16 | -5,203.77 / -4.52 | 41 | -6,121.28 | 3 / 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_DESC | 2026* | 110,032.16 | 98,541.16 | -11,491.00 / -10.44 | 45 | -8,623.53 | 1 / 0 |

## Individual-stock sample and position flags

| Case | Stocks with closed trades | Maximum closes per stock | Stocks with20+closes | Open / unresolved |
|---|---|---|---|---|
| NONPOSITIVE_RS_CENTRAL_SYMBOL_ASC | 96 | 4 | 0 | 2 / 0 |
| NONPOSITIVE_RS_CENTRAL_SYMBOL_DESC | 99 | 3 | 0 | 3 / 0 |
| NONPOSITIVE_RS_HEAVY_SYMBOL_ASC | 81 | 3 | 0 | 1 / 0 |
| NONPOSITIVE_RS_HEAVY_SYMBOL_DESC | 87 | 4 | 0 | 1 / 0 |
| SECTOR200_LEADER_CENTRAL_SYMBOL_ASC | 97 | 3 | 0 | 1 / 0 |
| SECTOR200_LEADER_CENTRAL_SYMBOL_DESC | 105 | 4 | 0 | 2 / 0 |
| SECTOR200_LEADER_HEAVY_SYMBOL_ASC | 92 | 4 | 0 | 3 / 0 |
| SECTOR200_LEADER_HEAVY_SYMBOL_DESC | 110 | 3 | 0 | 1 / 0 |

**Every individual stock/case has at most four closed trades. All are flagged as small samples; no stock-specific edge or PF shortlist is established.** There are 14 ordinary open-position records across the eight alternative accounts, zero boundary locks and zero stale final active marks. The positions are alternative scenario holdings, not 14 positions in one portfolio.

| Case | Stock | Entry | Units | Mark date | Marked P&L after entry fee₹ |
|---|---|---|---|---|---|
| NONPOSITIVE_RS_CENTRAL_SYMBOL_ASC | EMCURE | 2026-11-11 | 11 | 2026-12-24 | 160.84 |
| NONPOSITIVE_RS_CENTRAL_SYMBOL_ASC | SHRIPISTON | 2026-12-24 | 5 | 2026-12-24 | -29.10 |
| NONPOSITIVE_RS_CENTRAL_SYMBOL_DESC | SCHAEFFLER | 2026-12-11 | 6 | 2026-12-24 | 202.49 |
| NONPOSITIVE_RS_CENTRAL_SYMBOL_DESC | SHRIPISTON | 2026-12-24 | 5 | 2026-12-24 | -29.10 |
| NONPOSITIVE_RS_CENTRAL_SYMBOL_DESC | TORNTPHARM | 2026-11-30 | 4 | 2026-12-24 | 296.04 |
| NONPOSITIVE_RS_HEAVY_SYMBOL_ASC | SHRIPISTON | 2026-12-24 | 5 | 2026-12-24 | -63.10 |
| NONPOSITIVE_RS_HEAVY_SYMBOL_DESC | SHRIPISTON | 2026-12-24 | 5 | 2026-12-24 | -63.10 |
| SECTOR200_LEADER_CENTRAL_SYMBOL_ASC | EMCURE | 2026-11-11 | 11 | 2026-12-24 | 160.84 |
| SECTOR200_LEADER_CENTRAL_SYMBOL_DESC | POLICYBZR | 2026-12-07 | 20 | 2026-12-24 | 479.10 |
| SECTOR200_LEADER_CENTRAL_SYMBOL_DESC | SOLARINDS | 2026-12-11 | 1 | 2026-12-24 | -548.69 |
| SECTOR200_LEADER_HEAVY_SYMBOL_ASC | APOLLOHOSP | 2026-11-20 | 2 | 2026-12-24 | 1,209.24 |
| SECTOR200_LEADER_HEAVY_SYMBOL_ASC | BALKRISIND | 2026-11-12 | 10 | 2026-12-24 | -411.36 |
| SECTOR200_LEADER_HEAVY_SYMBOL_ASC | EMCURE | 2026-11-11 | 11 | 2026-12-24 | 124.54 |
| SECTOR200_LEADER_HEAVY_SYMBOL_DESC | SOLARINDS | 2026-12-11 | 1 | 2026-12-24 | -578.64 |

### Largest stock contribution differences between HEAVY priorities

The next ten rows are sorted by absolute difference in closed contribution, to explain sensitivity. They are not a stock selection policy, and all samples remain small.

| Stock | ASC n / net₹ | DESC n / net₹ | DESC−ASC₹ |
|---|---|---|---|
| GLAND | 0 / 0.00 | 2 / 4,762.17 | 4,762.17 |
| WOCKPHARMA | 0 / 0.00 | 2 / 4,595.60 | 4,595.60 |
| GRANULES | 2 / -2,710.74 | 0 / 0.00 | 2,710.74 |
| VIJAYA | 2 / 1,021.46 | 4 / -1,682.38 | -2,703.84 |
| CASTROLIND | 2 / 1,054.36 | 1 / -1,375.39 | -2,429.75 |
| BANKINDIA | 0 / 0.00 | 1 / 2,428.30 | 2,428.30 |
| ICICILIFE | 0 / 0.00 | 1 / 2,417.61 | 2,417.61 |
| BALRAMCHIN | 1 / 2,412.91 | 0 / 0.00 | -2,412.91 |
| ZENSARTECH | 0 / 0.00 | 1 / 2,411.01 | 2,411.01 |
| HINDZINC | 0 / 0.00 | 1 / 2,408.31 | 2,408.31 |

## Applied continue / retire criteria

| Pre-existing criterion | Result | Evidence |
|---|---|---|
| No unresolved locks or stale final active marks | PASS | 0locks/0stale in all8cases;14ordinary open positions across alternative accounts |
| Positive model account change in every cost/priority case | FAIL | HEAVY/SYMBOL_ASC loses3775.23;do not select DESC because it won |
| Candidate improves matched comparator in every case | PASS | All4matched differences positive |
| Candidate drawdown no worse than comparator in every case | PASS | All4matched drawdowns lower |
| At least20account closes and2active recentyears per candidate case | PASS | 99–128closed across3years;NOT individual-stock validation |

**Retire this unchanged candidate configuration from advancement under the frozen rules.** The absolute-economic gate fails even though the incremental and drawdown comparisons pass. The comparator also loses in all four scenarios. This is not a statistically calibrated rejection of every possible RS strategy, and it does not justify selecting the profitable priority, retuning exits or changing the sample threshold.

## Limitations and retained evidence

- All dates were already inspected. A separate 2024 initialization is an explicitly authorized post-history diagnostic, not fresh OOS or a repair of the old long-history account.
- Current universe and sector mapping, retrospective price adjustments, observed-session rather than certified exchange calendars, incomplete corporate-action/distribution accounting and modeled volume/sellability/funding assumptions persist. Zero new locks does not mean all data issues are cleared.
- Portfolio methods share price paths and many signals. Account trade totals are not independent samples; none of the individual-stock samples qualifies an edge.
- The source_status column preserves the earlier full-history independent-study label as provenance. It is not an inherited position in this flat account; ending_locked_claim describes the actual current scenario. Full-run position flags in stock-period rows are explicitly distinguished from year-end portfolio positions.
- Full PF/count/net/position/source flags for all 500 × 8 case rows are in stock_results.csv. stock_year_results.csv and stock_period_results.csv contain all three years. Ordinary open marks are not realized profit or forced-liquidation proceeds.
- The initial preflight found a missing copy of inherited adapter provenance; it stopped before any economic run. The log is retained. No strategy or outcome was changed.

## Verification and files

Independent audit PASS: {'actual_entry_permissions': 983, 'annual_portfolio_carry_checks': 24, 'case_endings': 8, 'closed_trade_accounts': 969, 'credit_clock_checks': 969, 'ending_open_position_marks': 14, 'exact_post2024_source_opportunity_sets': 2, 'flat_start_and_no_earlier_positions_cash_claims': 8, 'gross_fee_open_account_reconciliations': 8, 'individual_stock_small_sample_flags': 4000, 'paired_case_comparisons': 4, 'shared_daily_cash_inventory_marks': 5928, 'source_admission_flags': 7348, 'source_symbols': 500, 'stock_period_checks': 12000, 'stock_results': 4000, 'stock_year_rows': 12000, 'verified_fee_fills': 1952}. Original long-history artifacts and all 9,150 input/core pins are unchanged. All 26 focused fixtures pass: eight new initial-condition/warmup checks and eighteen existing fee/criteria regressions. The fee adapter and original runner are unchanged. Accounting checks do not certify prices or establish an edge.

- portfolio_cases.csv, paired_comparisons.csv and decision_scorecard.csv: all eight account scenarios and fixed decision.
- portfolio_years.csv: annual account changes with carry-forward capital.
- stock_results.csv, stock_year_results.csv and stock_period_results.csv: individual PF, counts, net contributions and small-sample/position flags.
- ending_positions.csv, locked_positions.csv, execution_fills.csv, execution_rejections.csv and closed_trade_ledger.csv: full execution/position evidence.
- gross_fee_decomposition.csv, sample_flags.csv and priority_stock_contribution_difference.csv: economic attribution and sensitivity.
- analysis_plan.json, manifest.json, runner_derivation.json, verification_derivation.json, tests, audit, input capsule and receipt: reproduction and preservation.

Requested diagnostic complete. Under the predeclared retirement decision, this unchanged candidate has zero mandatory next runs. Steps 1, 2, 5 and 8 of the old sequence now have completed outputs; four other items (3, 4, 6, 7) remain inactive/conditional rather than required work for a retired candidate. Product 0; original collection 0/4 remaining (0% by milestone count, not historical cleanliness). Prospective reservation INACTIVE; no paper/live activation, UI or data-feed expansion.
