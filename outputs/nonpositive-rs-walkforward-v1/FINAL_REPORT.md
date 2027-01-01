# Final complete research report - 2026-12-29

Frozen market data through24December2026. Includes all11research stages completed today,with original assumptions,corrected costs,all RS alternatives and the current walk-forward result. This is conditional historical research;no live/paper policy has been activated.

## Executive finding

The nonpositive-RS setup remains unchanged. The new earlier-only exploratory selection produces 55CENTRALclosed trades at 0.296R and 57HEAVYat 0.225R. However,every tested stock has at most four CENTRALor three HEAVYlater closed trades. Strict20-trade qualification selects nobody. The positive mean does not establish stock-specific reliability.

Largest fragility:removing2024entry cohorts from the fixed selected HEAVYledger leaves 43trades at -0.051R and summed closed netPnL INR-1,907.52. This is arithmetic sensitivity,not a changed-strategy rerun.

## Earlier-only stock selection protocol

- Jan1of every year2016-2026:use only same-stock CENTRALnonpositive-shadow trades entered AND exited strictly before the cutoff.
- Primary exploratory condition:at least5earlier closed trades,net PFstrictly>1,and no CENTRALshadow boundary claim with known_on before cutoff. No top-Nranking.
- Preserve the inherited strict20-trade protocol separately. It admits zero names because the full source maximum is13;no-trade is insufficient evidence,not proof of failure.
- CENTRALstock lists are locked identically for HEAVY. Neither HEAVYlater profits nor future exits/claims can select stocks.
- Actually simulate the selected-entry policy;no entries before2016. Carry held positions and unchanged exits across reselection;no annual cash reset or forced deselection exit.
- Underlying stock20/50cross,sector>SMA200,stock>sector20,sectorRS<=0,25kentry/100kindependent episode cash,5%stop10%target,fees,capacity,gaps and exits are unchanged. No NiftySMA200gate.
- Five trades is an explicitly sparse diagnostic protocol introduced after seeing that20was impossible;it is not a statistically validated minimum or an optimized production policy.

## Matched 2016-2026 test-horizon comparison

| Book | Case | Closed | Mean net R | Open | Claims |
|---|---|---:|---:|---:|---:|
| REFERENCE | CENTRAL | 915 | 0.121 | 10 | 4 |
| REFERENCE | HEAVY | 916 | 0.080 | 10 | 4 |
| SELECTED5 | CENTRAL | 55 | 0.296 | 1 | 0 |
| SELECTED5 | HEAVY | 57 | 0.225 | 0 | 0 |
| STRICT20 | CENTRAL | 0 | - | 0 | 0 |
| STRICT20 | HEAVY | 0 | - | 0 | 0 |

REFERENCEhere is the same nonpositive-RS setup without stock selection,restricted to2016-2026entry cohorts. It is not the full2000-2026mean used in earlier reports. MeanR is closed P&L/initial modeled trade risk,not a portfolio return.

## All tests completed today

| Stage | Design | Result |
|---|---|---|
| 1. Original top-down setup | Fresh20/50cross + Nifty>SMA200 + industry-peer strength + stock leadership. | 2720CENTRALclosed;old fee-reserve mean net-0.151R. No stock reached20closed setup trades. This fee result is superseded by the verified-current-fee rerun. |
| 2. Losing-trade diagnostics | Unchanged original trades,exits,durations and later cohorts. | Frequent stop-outs and later instability;old reserve drove substantial charge drag. Holding-duration observations were not used as new entry filters. |
| 3. Fee model verified/corrected | Six Zerodha calculator examples;official NSE charges;itemised fees and same-day CNC handling. | Original trade prices/quantities preserved. CENTRALmean net becomes+0.035R;HEAVY-0.0015R. Current tariff applied historically is a scenario,not actual historical fees. |
| 4. Corrected-cost robustness | Stock-by-stock slippage,later cohorts and best-winner omission. | 195stocks closed-profitable both;159without known boundary claims. Only30also positive in both later cohorts. Samples remain below20perstock. |
| 5. 2024-2026 loss analysis | Fixed2020-2023versus2024-2026comparison;all years retained. | Net winner frequency42.6%to31.5%;mean net+0.191Rto-0.138R. Partial2026weakest;fees were almost unchanged. Outcome-mix identity is descriptive,not causation. |
| 6. Annual market-regime labels | Pre-entry Nifty200SMA slope and fixed20%volatility labels;no new gate. | Dominant rising/low-volatility cell deteriorates from+0.187Rto-0.186R. Favorable latest high-volatility entries all came from2024;not independent confirmation. |
| 7. Actual sector200 setup | Nifty200gate and peer proxy replaced with actual sector200and stock>sector20;engine actually rerun. | 3154CENTRALclosed/+0.031R;3134HEAVY/-0.001R.345stocks map to12indices with200history;135short-history/20unmapped remain.3111cached price disagreements rejected. |
| 8. Sector/year RS diagnostics | Exact pre-entry sector20growth/Niftysame-endpointgrowth;all sectors/years/stocks. | PositiveRSmean net-0.012R/-0.042R;nonpositive+0.106R/+0.068R. Diagnostic subsets were explicitly not called resimulated strategies. |
| 9. Actual positive-RS filter | Sector200setup plus strictRS>0;all other rules fixed. | Actual1996CENTRAL/-0.012R;1974HEAVY/-0.042R.7open each;72/73claims. Baseline replay exact;actual trade economics match prior positive subset. |
| 10. Actual nonpositive-RS filter | Sector200setup plusRS<=0including equality;unknown rejected. | Actual1158CENTRAL/+0.106R;1160HEAVY/+0.068R.10open each;30/31claims.2022and2025still lose;max13trades/stock,not a validated stock-specific edge. |
| 11. Earlier-only selection/WF | Annual expanding CENTRALshadow PF>1/min5exploratory;strict20reference;lists locked under HEAVY. | 49names selected;31with later closed trades.55CENTRAL/+0.296R;57HEAVY/+0.225R. Strict20selects none. At most4/3later trades per stock;removing2024turns HEAVYmean negative. |

Each source stage is linked in session_inventory.json with report/summary/test-log hashes. Fee fixtures recur across stages;stage counts are not unique independent statistical tests. The report inventory includes two early-morning original-fee reports discovered in addition to the eight listed before this run. That expands reporting only;the frozen experiment was not changed.

## Annual later-period results

| Entry year | Selected stocks | CENTRAL n / net R | HEAVY n / net R | Training samples<10 |
|---|---:|---:|---:|---:|
| 2016 | 2 | 1 / -1.076 | 1 / -1.104 | 2 |
| 2017 | 2 | 0 / - | 0 / - | 2 |
| 2018 | 3 | 2 / 0.438 | 2 / 0.424 | 3 |
| 2019 | 2 | 0 / - | 0 / - | 2 |
| 2020 | 4 | 1 / 1.943 | 1 / 1.946 | 4 |
| 2021 | 13 | 4 / 0.434 | 5 / 0.177 | 13 |
| 2022 | 20 | 6 / -0.573 | 5 / -0.495 | 20 |
| 2023 | 20 | 8 / -0.452 | 8 / -0.489 | 20 |
| 2024 | 28 | 14 / 1.082 | 14 / 1.074 | 28 |
| 2025 | 36 | 13 / 0.162 | 14 / 0.016 | 35 |
| 2026 partial | 45 | 6 / 0.433 | 7 / 0.201 | 43 |

2017and2019have no selected closed trades;these are not losses or profitable confirmations.2026is partial. The sole selected CENTRALopen position is GLAXO,entered1December2026;no exit P&L is invented. No selected boundary claim exists,but source/shadow claims remain and known earlier claims constrain selection.

## Every stock with later selected closed trades

All49selected names,including18with no later closed evidence,and all500stock rows remain in the CSVappendices. NLmeans no closed losses;it is not an infinite-edge recommendation.

| Stock | CENTRAL PF/n | HEAVY PF/n | CENTRAL net INR | HEAVY net INR | Latest2024-2026 HEAVY PF/n |
|---|---:|---:|---:|---:|---:|
| BALRAMCHIN | 0.90 / 3 | 0.87 / 3 | -258.13 | -365.50 | - / 0 |
| DIVISLAB | 1.22 / 3 | 0.92 / 3 | 381.78 | -196.46 | 1.97 / 2 |
| FORTIS | 5.38 / 4 | NL / 3 | 5,888.18 | 7,140.60 | NL / 2 |
| MFSL | 1.12 / 3 | 1.07 / 3 | 257.31 | 153.46 | 1.07 / 3 |
| OFSS | 0.69 / 3 | 0.68 / 3 | -769.83 | -837.54 | NL / 1 |
| SUNDARMFIN | 3.43 / 3 | 3.34 / 3 | 3,191.16 | 3,160.14 | 3.34 / 3 |
| TATACONSUM | 0.91 / 3 | 0.89 / 3 | -241.78 | -314.34 | - / 0 |
| BAJAJFINSV | 1.66 / 2 | 0.42 / 3 | 345.68 | -1,072.58 | 0.00 / 1 |
| BANKINDIA | NL / 2 | NL / 2 | 4,852.80 | 4,843.76 | NL / 1 |
| BSE | 1.94 / 2 | 1.89 / 2 | 1,148.65 | 1,117.25 | 1.89 / 2 |
| CANFINHOME | 1.81 / 2 | 1.76 / 2 | 1,070.05 | 1,036.90 | 1.76 / 2 |
| COHANCE | 0.00 / 2 | 0.00 / 2 | -2,642.11 | -2,717.02 | 0.00 / 2 |
| DABUR | 1.77 / 2 | 1.73 / 2 | 1,041.27 | 1,012.32 | 0.00 / 1 |
| EMAMILTD | NL / 2 | NL / 2 | 4,799.94 | 4,805.74 | NL / 1 |
| HDFCBANK | NL / 2 | NL / 2 | 4,667.33 | 4,673.43 | NL / 2 |
| VBL | 1.87 / 2 | 1.82 / 2 | 1,122.62 | 1,089.32 | 1.82 / 2 |
| APOLLOHOSP | 0.00 / 1 | 0.00 / 1 | -1,265.40 | -1,300.80 | 0.00 / 1 |
| AVANTIFEED | 0.00 / 1 | 0.00 / 1 | -1,320.32 | -1,357.73 | 0.00 / 1 |
| BAJAJHLDNG | 0.00 / 1 | 0.00 / 1 | -1,312.06 | -1,348.81 | 0.00 / 1 |
| CAMS | 0.00 / 1 | 0.00 / 1 | -1,262.44 | -1,300.04 | 0.00 / 1 |
| COFORGE | NL / 1 | NL / 1 | 2,022.63 | 2,025.82 | NL / 1 |
| GLAXO | 0.00 / 1 | 0.00 / 2 | -1,261.64 | -2,556.13 | 0.00 / 1 |
| GODFRYPHLP | 0.00 / 1 | 0.00 / 1 | -1,234.00 | -1,270.31 | - / 0 |
| HINDUNILVR | 0.00 / 1 | 0.00 / 1 | -1,296.59 | -1,332.59 | - / 0 |
| IPCALAB | 0.00 / 1 | 0.00 / 1 | -1,329.73 | -1,366.03 | - / 0 |
| M&MFIN | NL / 1 | NL / 1 | 2,415.31 | 2,419.91 | NL / 1 |
| MUTHOOTFIN | 0.00 / 1 | 0.00 / 1 | -1,889.57 | -1,958.87 | - / 0 |
| NH | NL / 1 | NL / 1 | 2,404.71 | 2,408.21 | NL / 1 |
| PETRONET | 0.00 / 1 | 0.00 / 2 | -1,335.38 | -2,352.28 | - / 0 |
| RKFORGE | 0.00 / 1 | 0.00 / 1 | -1,318.26 | -1,356.96 | 0.00 / 1 |
| SUNPHARMA | NL / 1 | NL / 1 | 2,412.21 | 2,415.96 | NL / 1 |

## Robustness findings

- Same annual admission list was actually executed under both original stress cases.14stocks closed-profitable under both;2CENTRALwinners do not remain HEAVYwinners.
- Only5of the14retain positive closed P&L after omitting each case’s largest net winning trade. Five pass the exit-year-omission arithmetic in both cases;these may be just two winners in two years,not strong statistical evidence.
- Best-winner and leave-one-exit-year-out checks operate on fixed saved ledgers,not missed-entry execution simulations or confidence intervals.
- The selected HEAVYmean is dominated by2024:without that entry cohort it becomes negative. Every test-year omission,including zero-trade years,is published;no favorable year was selected for deletion.
- Every stock’s later sample is below5trades. No stock-specific probability,significance or stable PFestimate is established.
- Selection stability,entrants/drops,Jaccard overlap,training best-winner dependence and all no-trade cells are retained. They are not fed back into the entry policy.

## Positive stocks: arithmetic fragility is still visible

| Stock | C/H later n | HEAVY net INR | Positive after best omitted,both? | Positive after every exit-year omission,both? |
|---|---:|---:|---|---|
| FORTIS | 4 / 3 | 7,140.60 | True | True |
| MFSL | 3 / 3 | 153.46 | False | False |
| SUNDARMFIN | 3 / 3 | 3,160.14 | True | True |
| BANKINDIA | 2 / 2 | 4,843.76 | True | True |
| BSE | 2 / 2 | 1,117.25 | False | False |
| CANFINHOME | 2 / 2 | 1,036.90 | False | False |
| DABUR | 2 / 2 | 1,012.32 | False | False |
| EMAMILTD | 2 / 2 | 4,805.74 | True | True |
| HDFCBANK | 2 / 2 | 4,673.43 | True | True |
| VBL | 2 / 2 | 1,089.32 | False | False |
| COFORGE | 1 / 1 | 2,025.82 | False | False |
| M&MFIN | 1 / 1 | 2,419.91 | False | False |
| NH | 1 / 1 | 2,408.21 | False | False |
| SUNPHARMA | 1 / 1 | 2,415.96 | False | False |

## Validation and remaining data limitations

Current run:11000annual stock/protocol decisions independently recomputed;113selected buy clocks checked;14796baseline financial paths reproduced;2446all-path trade accounts and4974fills reconciled;33000stock-year and3000robustness rows checked. All5184manifest pins unchanged.10selection fixtures,4robustness fixtures and10fee/kernel regressions pass. No independent second execution engine is claimed.

- Current sector mapping is retrospective;some index history is backcast and actual historical publication is not certified. Current-universe survivorship remains.
-345stocks map to12indices with200observations;135short-history,20unmapped and3asset-scope exclusions remain. Known future limitations were not used as earlier stock selection outcomes.
- Canonical NSEsector prices are kept separate from3111disagreeing cached sector rows. Stock research closes and raw execution prices retain their original adjustment/identity/action/calendar issues;dividends/shareholder cash distributions are omitted.
- Current verified Zerodha/NSEfees applied historically are a constant-tariff scenario,not actual historical contract notes. CENTRAL0.10%slippage/5-observation cash release and HEAVY0.25%/10remain joint execution assumptions.
- Independent stock/episode accounts are not a shared INR100000portfolio. Summed closed P&L across them is not an investable portfolio return.
- The strategy and both RSsigns were inspected on this same history. Earlier-only selection logic is causal by recorded dates,but the study is not pristineOOS or a post-selection/multiplicity-certified edge.
- Earlier reporting issues were retained and corrected:forkserver startup restriction;Decimal28summary rounding;int-versus-CSV-string comparison. They did not trigger favorable rule or price changes.

## Conclusions and remaining milestone

The setup and exploratory stock selection are economically positive in this conditional sample,but too sparse and year-dependent to identify a reliable stock-specific edge. Strict qualification has no admissions. Do not convert full-history winners or two/three later wins into a high-probability trade claim.

One existing prospective-shadow research milestone remains INACTIVE. Product0remaining;original collection0/4remaining(0%by milestone count,not data cleanliness). No live/paper activation,orders or feature expansion. Any future observation needs a separately frozen protocol before new outcomes;this report does not activate it.

## Complete numerical appendices

- selected_stocks_later_results.csv:all49earlier-selected stocks,including18without later closed trades.
- stock_findings.csv:all500stocks with training-selection years,C/Hlater PF/n,periods,claims/open positions and robustness flags.
- annual_selection.csv:11000stock/protocol/year decisions with training cutoffs/PF/counts and known claims.
- actual_trade_ledger.csv,pending_entries.csv,stock_year_results.csv,stock_period_results.csv:execution detail and every test year.
- stock_robustness.csv,all_test_year_omissions.csv,selection_stability.csv:fixed robustness outputs.
- session_inventory.json:all earlier stages,source IDs,modified timestamps and hashes.
- manifest.json,analysis_plan.json,independent_verification.json,receipt.json,input_capsule:reproducibility and source preservation.
