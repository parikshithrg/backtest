# Actual nonpositive sector-relative-strength entry-filter backtest

One new fixed entry condition has actually been simulated: sector 20 growth factor must be at or below Nifty 20 growth factor over identical saved sector-observation endpoints before entry. The sector-SMA200 setup, stock leadership,stock 20/50 cross, risk, sizing, fees, execution and exits are otherwise unchanged. No Nifty SMA200 gate is reinstated.

REFERENCE reproduces the previous sector200 setup without the RS filter; SETUP is the actual RS-filtered execution. Both books were resimulated under CENTRAL and HEAVY. This is not a post-filtered trade list. Baseline financial paths and executions reproduce the frozen previous run exactly.

## Actual result

| Book | Cost | Closed trades | Net winners % | Mean net R | Open | Boundary claims |
|---|---|---:|---:|---:|---:|---:|
| REFERENCE | CENTRAL | 3154 | 37.4 | 0.031 | 17 | 102 |
| REFERENCE | HEAVY | 3134 | 36.8 | -0.001 | 17 | 104 |
| SETUP | CENTRAL | 1158 | 39.4 | 0.106 | 10 | 30 |
| SETUP | HEAVY | 1160 | 38.4 | 0.068 | 10 | 31 |

The nonpositive-RS entry filter is evaluated against the unchanged unfiltered setup. The sign, magnitude, annual stability and stock samples are reported without selecting a new live policy. These are descriptive closed-trade R averages across independent stock/episode accounts,not pooled PF,shared-capital returns or calibrated probability. Claims and open positions remain unpriced.

Actual simulation versus the earlier diagnostic subset: 0filled-entry differences and0common closed-trade economic differences. The new engine run therefore confirms the earlier subset’s economic outcome in this configuration; equality was checked rather than assumed. The prior positive-filter study’s known-answer execution fixture separately demonstrates why skipping earlier positions can matter in general. No forced different result is manufactured.

## Every entry year

Cohorts are based on entry date and follow recorded exits through 24 December 2026. Partial 2026 and open/boundary outcomes are retained. No year-end liquidation or new holding-period exit.

| Entry year | Baseline CENTRAL n / net R | Filtered CENTRAL n / net R | Baseline HEAVY n / net R | Filtered HEAVY n / net R | Filtered CENTRAL open / claims |
|---|---:|---:|---:|---:|---:|
| 2000 | 0 / — | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2001 | 0 / — | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2002 | 0 / — | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2003 | 2 / -1.060 | 1 / -1.076 | 2 / -1.090 | 1 / -1.106 | 0 / 0 |
| 2004 | 1 / -1.075 | 0 / — | 1 / -1.104 | 0 / — | 0 / 0 |
| 2005 | 16 / -0.421 | 3 / 0.218 | 17 / -0.660 | 3 / 0.188 | 0 / 6 |
| 2006 | 19 / -0.588 | 11 / -0.229 | 19 / -0.633 | 11 / -0.274 | 0 / 1 |
| 2007 | 77 / 0.195 | 34 / 0.123 | 82 / 0.235 | 37 / 0.060 | 0 / 0 |
| 2008 | 20 / 0.361 | 2 / -1.059 | 18 / 0.426 | 2 / -1.087 | 0 / 0 |
| 2009 | 26 / 0.374 | 11 / 0.973 | 26 / 0.470 | 10 / 1.161 | 0 / 1 |
| 2010 | 90 / 0.301 | 41 / 0.497 | 87 / 0.236 | 38 / 0.471 | 0 / 0 |
| 2011 | 43 / -0.643 | 11 / -0.526 | 41 / -0.653 | 11 / -0.552 | 0 / 0 |
| 2012 | 35 / -0.213 | 10 / -0.188 | 37 / -0.288 | 10 / -0.215 | 0 / 3 |
| 2013 | 46 / -0.061 | 14 / -0.362 | 45 / -0.065 | 14 / -0.394 | 0 / 8 |
| 2014 | 121 / 0.159 | 52 / 0.059 | 120 / 0.132 | 53 / 0.090 | 0 / 5 |
| 2015 | 121 / -0.102 | 53 / -0.160 | 121 / -0.112 | 54 / -0.209 | 0 / 2 |
| 2016 | 65 / 0.297 | 22 / -0.068 | 65 / 0.213 | 23 / -0.134 | 0 / 1 |
| 2017 | 146 / 0.343 | 59 / 0.511 | 148 / 0.312 | 59 / 0.404 | 0 / 3 |
| 2018 | 183 / -0.283 | 68 / -0.196 | 177 / -0.333 | 67 / -0.208 | 0 / 0 |
| 2019 | 147 / -0.302 | 42 / -0.072 | 150 / -0.280 | 44 / -0.029 | 0 / 0 |
| 2020 | 170 / 0.223 | 77 / 0.297 | 170 / 0.182 | 77 / 0.278 | 0 / 0 |
| 2021 | 257 / 0.317 | 123 / 0.274 | 252 / 0.300 | 122 / 0.310 | 0 / 0 |
| 2022 | 264 / -0.332 | 75 / -0.392 | 254 / -0.425 | 75 / -0.484 | 0 / 0 |
| 2023 | 316 / 0.434 | 126 / 0.221 | 319 / 0.403 | 129 / 0.145 | 0 / 0 |
| 2024 | 396 / 0.107 | 140 / 0.234 | 383 / 0.059 | 137 / 0.200 | 0 / 0 |
| 2025 | 292 / -0.062 | 98 / -0.037 | 304 / -0.068 | 99 / -0.054 | 0 / 0 |
| 2026 partial | 301 / -0.247 | 85 / 0.162 | 296 / -0.292 | 84 / 0.050 | 10 / 0 |

## Sector-wise actual results

All mapped sectors,including zero-trade/insufficient-history groups,are retained. Sector net rupee P&L sums independent stock/episode closed outcomes,not an investable portfolio return. AverageR and rupee profit can differ in sign. No pooled sectorPF is used as a headline.

| Sector | Filtered CENTRAL n / net R | Filtered HEAVY n / net R | Filtered HEAVY net₹ | Baseline HEAVY n / net R | Filtered HEAVY open / claims |
|---|---:|---:|---:|---:|---:|
| NIFTY AUTO | 105 / 0.222 | 109 / 0.263 | 33,124.81 | 378 / 0.081 | 4 / 4 |
| NIFTY CAPITAL GOODS | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY CEMENT | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY CHEMICALS | 10 / 0.433 | 10 / 0.418 | 4,458.80 | 19 / -0.303 | 2 / 0 |
| NIFTY CONSTRUCTION | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY CONSUMER DURABLES | 64 / -0.013 | 66 / -0.058 | -3,482.11 | 173 / -0.217 | 0 / 5 |
| NIFTY CONSUMER SERVICES | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY FINANCIAL SERVICES | 358 / 0.173 | 360 / 0.129 | 57,947.02 | 1029 / 0.008 | 0 / 6 |
| NIFTY FMCG | 163 / 0.040 | 160 / -0.022 | -4,834.05 | 340 / 0.036 | 0 / 7 |
| NIFTY HEALTHCARE INDEX | 229 / 0.062 | 231 / -0.002 | -728.30 | 483 / 0.003 | 3 / 2 |
| NIFTY IT | 86 / 0.167 | 86 / 0.185 | 19,136.93 | 248 / -0.079 | 1 / 2 |
| NIFTY MEDIA | 10 / 0.148 | 7 / 0.169 | 1,236.16 | 28 / 0.480 | 0 / 2 |
| NIFTY METAL | 33 / 0.010 | 30 / -0.059 | -2,265.90 | 132 / 0.127 | 0 / 1 |
| NIFTY OIL & GAS | 71 / 0.074 | 70 / 0.023 | 1,939.40 | 217 / -0.043 | 0 / 1 |
| NIFTY POWER | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY REALTY | 29 / -0.298 | 31 / -0.308 | -11,409.45 | 87 / -0.153 | 0 / 1 |
| NIFTY TELECOMMUNICATIONS | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |

## Sector-by-year, actual filtered higher-stress case

Cells show closed n / net P&L₹;dagger means1–4closed trades;dash means no closed evidence. Both scenarios,all 27 years and the unfiltered comparison are in sector_year_summary.csv.

| Sector | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 partial |
|---|---:|---:|---:|---:|---:|---:|
| NIFTY AUTO | 12 / 2,532 | 13 / -1,233 | 18 / -1,605 | 5 / 8,224 | 9 / 10,267 | 4† / -1,106 | 11 / 2,301 |
| NIFTY CAPITAL GOODS | — | — | — | — | — | — | — |
| NIFTY CEMENT | — | — | — | — | — | — | — |
| NIFTY CHEMICALS | — | — | — | — | — | — | 10 / 4,459 |
| NIFTY CONSTRUCTION | — | — | — | — | — | — | — |
| NIFTY CONSUMER DURABLES | 3† / -4,091 | 7 / 2,749 | 10 / -9,665 | 4† / -5,307 | 5 / 3,104 | 5 / 1,518 | 9 / -3,712 |
| NIFTY CONSUMER SERVICES | — | — | — | — | — | — | — |
| NIFTY FINANCIAL SERVICES | 9 / -4,398 | 51 / 27,861 | 5 / -5,501 | 74 / 7,714 | 37 / 2,455 | 28 / 3,625 | 11 / -3,981 |
| NIFTY FMCG | 18 / 7,144 | 18 / 15,896 | 13 / -9,988 | 15 / -5,890 | 20 / 1,216 | 7 / -4,489 | 1† / -1,377 |
| NIFTY HEALTHCARE INDEX | 17 / 15,037 | 15 / -5,469 | 11 / -10,847 | 14 / 6,000 | 36 / 7,317 | 45 / -4,495 | 26 / 5,796 |
| NIFTY IT | 4† / 2,146 | 4† / 2,086 | 6 / -7,818 | 8 / 11,558 | 11 / 13,924 | 1† / -1,202 | 4† / -1,618 |
| NIFTY MEDIA | 1† / 2,376 | — | 1† / 2,218 | — | — | — | 1† / 2,347 |
| NIFTY METAL | 1† / -1,363 | 4† / 6,168 | 2† / 1,038 | 4† / 3,433 | 8 / 61 | 2† / 1,032 | 4† / -5,760 |
| NIFTY OIL & GAS | 11 / 3,588 | 4† / -3,330 | 4† / 2,091 | 4† / -1,703 | 5 / 1,918 | 4† / 3,341 | 5 / 740 |
| NIFTY POWER | — | — | — | — | — | — | — |
| NIFTY REALTY | 1† / 2,370 | 6 / 1,270 | 5 / -2,949 | 1† / -221 | 6 / -7,971 | 3† / -4,054 | 2† / 4,732 |
| NIFTY TELECOMMUNICATIONS | — | — | — | — | — | — | — |

## Individual-stock examples

Ordered by the smaller CENTRAL/HEAVY filtered closed count,then symbol;not by best PF. All 500 stock rows,including losses,no-trade and excluded names,are exported. Cells are individual-stock PF / closed trades. Latest column is the already-viewed2024–2026entry cohort,not freshOOS.

| Stock | Sector | Baseline HEAVY PF / n | Filtered CENTRAL PF / n | Filtered HEAVY PF / n | Latest filtered HEAVY PF / n | Filtered HEAVY open / claims |
|---|---|---:|---:|---:|---:|---:|
| ASIANPAINT | NIFTY CONSUMER DURABLES | 0.73 / 15 | 0.71 / 12 | 0.68 / 12 | 0.00 / 1 | 0 / 1 |
| BALRAMCHIN | NIFTY FMCG | 0.57 / 18 | 1.10 / 12 | 1.06 / 12 | 1.75 / 2 | 0 / 0 |
| EIDPARRY | NIFTY FMCG | 0.36 / 18 | 0.82 / 13 | 0.69 / 12 | No losses / 1 | 0 / 0 |
| NESTLEIND | NIFTY FMCG | 1.45 / 20 | 1.49 / 12 | 1.43 / 12 | 0.00 / 3 | 0 / 2 |
| IPCALAB | NIFTY HEALTHCARE INDEX | 0.70 / 19 | 1.11 / 11 | 0.81 / 11 | No losses / 1 | 0 / 0 |
| RELIANCE | NIFTY OIL & GAS | 0.93 / 28 | 0.81 / 11 | 0.90 / 13 | 1.80 / 2 | 0 / 0 |
| DIVISLAB | NIFTY HEALTHCARE INDEX | 1.75 / 16 | 1.31 / 10 | 1.19 / 10 | 1.97 / 2 | 0 / 0 |
| GLENMARK | NIFTY HEALTHCARE INDEX | 1.17 / 23 | 2.08 / 10 | 1.28 / 10 | 11.82 / 3 | 0 / 1 |
| TECHM | NIFTY IT | 0.60 / 20 | 0.47 / 10 | 0.45 / 10 | — / 0 | 0 / 0 |
| UBL | NIFTY FMCG | 1.21 / 18 | 1.05 / 11 | 1.21 / 10 | No losses / 1 | 0 / 1 |
| COLPAL | NIFTY FMCG | 1.16 / 17 | 1.09 / 10 | 0.69 / 9 | 0.00 / 1 | 0 / 2 |
| WOCKPHARMA | NIFTY HEALTHCARE INDEX | 1.28 / 21 | 1.35 / 9 | 1.29 / 9 | 5.14 / 4 | 0 / 0 |
| APOLLOHOSP | NIFTY HEALTHCARE INDEX | 0.89 / 20 | 1.21 / 9 | 0.83 / 8 | 0.68 / 4 | 1 / 0 |
| BATAINDIA | NIFTY CONSUMER DURABLES | 0.55 / 17 | 1.84 / 8 | 1.07 / 8 | — / 0 | 0 / 1 |
| BIOCON | NIFTY HEALTHCARE INDEX | 0.39 / 17 | 1.39 / 8 | 1.23 / 8 | 3.55 / 3 | 0 / 0 |

121stocks are closed-profitable in both filtered cases without known filtered-account boundary claims;4of these retain open positions. Only2have at least10closed filtered trades in both cases,and0have20in both. These are descriptive counts,not significance thresholds or an admitted watchlist. Maximum closed counts across all filtered stock accounts are13CENTRAL/13HEAVY. No-loss PF samples are labelled; a high PF on one or two trades is not a validated edge.

## Unchanged assumptions and limitations

- RS uses the exact saved pre-entry sector20endpoints for both indices;nonpositive (RS<=0, including equality); UNKNOWN is rejected. Missing/conflicted Nifty or sector endpoints block the new filtered book and do not change the baseline. No annual/year-end information is used for entry.
- Sector close>SMA200and stock return>sector return remain;SMA200slope is descriptive only. Next observed open,25kentry,100kindependent episode cash,5%stop,10%target,bearish-crossover exit,STOP_FIRST,original volume/open-gap constraints and no forced liquidation are unchanged.
- CENTRAL0.1%slippage/5observations cash release and HEAVY0.25%/10remain. HEAVYis joint execution stress,not isolated slippage alone. Verified current fees are applied historically;actual historical broker charges are not reconstructed.
- Original345stocks map to12indices with200history;135short-history and20unmapped names remain visible,as do3original asset-scope exclusions. Mapping is current industry exposure,not dated index membership;some histories are backcasts with uncertified historical publication.
- Source/provider adjustment,identity/action/calendar,omitted distributions,correlated stock entry dates and independent cash accounts remain. Closed PF does not settle a held-boundary claim or terminal open position.
- This hypothesis was chosen after inspecting historical RS diagnostics. No freshOOS,calibrated trade probability,multiple-testing-certified edge or optimized threshold is claimed. No automatic promotion of the opposite RS condition.

## Reproducibility

Policy:config/research/sector_nonpositive_rs_v1.json. The config is asserted identical to the prior sector study apart from the new admission predicate. manifest.json and analysis_plan.json are frozen before outcomes. All original source/result/economic-code pins remain unchanged. baseline_parity.csv proves actual financial-path replay;postfilter_vs_actual.csv records entry/outcome comparison. See filter-tests.log,cost-tests.log,independent_verification.json and receipt.json for verification. No independent second execution engine is claimed.

Files:stock_findings.csv(500),stock_year_summary.csv(13500),sector_year_summary.csv(486),yearly_results.csv,sector_results.csv,actual_trade_ledger.csv,pending_entries.csv,stock_results.csv,stock_year_results.csv,stock_period_results.csv,filtered_both_profitable_no_known_claims.csv,postfilter_vs_actual.csv,baseline_parity.csv.

## Remaining

This fixed experiment is complete. One existing prospective-shadow research milestone remains INACTIVE; product 0 remaining; original collection 0/4 remaining (0% by milestone count,not data cleanliness). Coverage gaps,small samples and claims remain. No website expansion,live orders or prospective activation.

## Completed verification

Nine focused entry-filter/clock fixtures and ten verified-fee/kernel regression tests PASS. Independent checks cover 16555 crossover admissions, 6324 baseline trade records, 14796 exact baseline financial paths, 8658 all-path trade accounts, 17637 fills and 2415 filtered buy clocks. All 54000 stock/year rows and 1944 sector/year rows reconcile. All 4626 manifest pins remain unchanged. Actual filtered executions match all 2318 earlier diagnostic closed records.

## Comparison with both previously viewed alternatives

| Entry condition | Cost | Closed trades | Mean net R | Open | Boundary claims |
|---|---|---:|---:|---:|---:|
| NO_RS | CENTRAL | 3154 | 0.031 | 17 | 102 |
| NO_RS | HEAVY | 3134 | -0.001 | 17 | 104 |
| POSITIVE_RS | CENTRAL | 1996 | -0.012 | 7 | 72 |
| POSITIVE_RS | HEAVY | 1974 | -0.042 | 7 | 73 |
| NONPOSITIVE_RS | CENTRAL | 1158 | 0.106 | 10 | 30 |
| NONPOSITIVE_RS | HEAVY | 1160 | 0.068 | 10 | 31 |

The nonpositive condition has a larger positive full-history closed mean than both alternatives in this inspected sample. This is a user-requested test after viewing the same RS diagnostics, not an untouched holdout or evidence that a new threshold has been discovered prospectively. The prior positive result and its failures remain recorded. No automatically selected live/paper policy is activated.
