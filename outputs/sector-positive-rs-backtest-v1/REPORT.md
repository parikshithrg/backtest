# Actual positive sector-relative-strength entry-filter backtest

One new fixed entry condition has actually been simulated: sector 20 growth factor must exceed Nifty 20 growth factor over identical saved sector-observation endpoints before entry. The sector-SMA200 setup, stock leadership,stock 20/50 cross, risk, sizing, fees, execution and exits are otherwise unchanged. No Nifty SMA200 gate is reinstated.

REFERENCE reproduces the previous sector200 setup without the RS filter; SETUP is the actual RS-filtered execution. Both books were resimulated under CENTRAL and HEAVY. This is not a post-filtered trade list. Baseline financial paths and executions reproduce the frozen previous run exactly.

## Actual result

| Book | Cost | Closed trades | Net winners % | Mean net R | Open | Boundary claims |
|---|---|---:|---:|---:|---:|---:|
| REFERENCE | CENTRAL | 3154 | 37.4 | 0.031 | 17 | 102 |
| REFERENCE | HEAVY | 3134 | 36.8 | -0.001 | 17 | 104 |
| SETUP | CENTRAL | 1996 | 36.3 | -0.012 | 7 | 72 |
| SETUP | HEAVY | 1974 | 35.8 | -0.042 | 7 | 73 |

The positive-RS entry filter does not establish an improvement: closed mean netR is negative in both actual filtered cost cases. These are descriptive closed-trade R averages across independent stock/episode accounts,not pooled PF,shared-capital returns or calibrated probability. Claims and open positions remain unpriced.

Actual simulation versus the earlier diagnostic subset: 0filled-entry differences and0common closed-trade economic differences. The new engine run therefore confirms the earlier subset’s economic outcome in this configuration; equality was checked rather than assumed. The known-answer execution fixture separately demonstrates why skipping earlier positions can matter in general. No forced different result is manufactured.

## Every entry year

Cohorts are based on entry date and follow recorded exits through 24 December 2026. Partial 2026 and open/boundary outcomes are retained. No year-end liquidation or new holding-period exit.

| Entry year | Baseline CENTRAL n / net R | Filtered CENTRAL n / net R | Baseline HEAVY n / net R | Filtered HEAVY n / net R | Filtered CENTRAL open / claims |
|---|---:|---:|---:|---:|---:|
| 2000 | 0 / — | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2001 | 0 / — | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2002 | 0 / — | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2003 | 2 / -1.060 | 1 / -1.044 | 2 / -1.090 | 1 / -1.075 | 0 / 0 |
| 2004 | 1 / -1.075 | 1 / -1.075 | 1 / -1.104 | 1 / -1.104 | 0 / 0 |
| 2005 | 16 / -0.421 | 13 / -0.569 | 17 / -0.660 | 14 / -0.842 | 0 / 3 |
| 2006 | 19 / -0.588 | 8 / -1.082 | 19 / -0.633 | 8 / -1.125 | 0 / 2 |
| 2007 | 77 / 0.195 | 43 / 0.251 | 82 / 0.235 | 45 / 0.379 | 0 / 1 |
| 2008 | 20 / 0.361 | 18 / 0.519 | 18 / 0.426 | 16 / 0.615 | 0 / 0 |
| 2009 | 26 / 0.374 | 15 / -0.066 | 26 / 0.470 | 16 / 0.037 | 0 / 2 |
| 2010 | 90 / 0.301 | 49 / 0.136 | 87 / 0.236 | 49 / 0.053 | 0 / 0 |
| 2011 | 43 / -0.643 | 32 / -0.684 | 41 / -0.653 | 30 / -0.690 | 0 / 1 |
| 2012 | 35 / -0.213 | 25 / -0.224 | 37 / -0.288 | 27 / -0.316 | 0 / 1 |
| 2013 | 46 / -0.061 | 32 / 0.070 | 45 / -0.065 | 31 / 0.084 | 0 / 23 |
| 2014 | 121 / 0.159 | 69 / 0.235 | 120 / 0.132 | 67 / 0.165 | 0 / 17 |
| 2015 | 121 / -0.102 | 68 / -0.058 | 121 / -0.112 | 67 / -0.034 | 0 / 4 |
| 2016 | 65 / 0.297 | 43 / 0.484 | 65 / 0.213 | 42 / 0.403 | 0 / 6 |
| 2017 | 146 / 0.343 | 87 / 0.229 | 148 / 0.312 | 89 / 0.252 | 0 / 10 |
| 2018 | 183 / -0.283 | 115 / -0.334 | 177 / -0.333 | 110 / -0.409 | 0 / 2 |
| 2019 | 147 / -0.302 | 105 / -0.393 | 150 / -0.280 | 106 / -0.384 | 0 / 0 |
| 2020 | 170 / 0.223 | 93 / 0.162 | 170 / 0.182 | 93 / 0.103 | 0 / 0 |
| 2021 | 257 / 0.317 | 134 / 0.357 | 252 / 0.300 | 130 / 0.292 | 0 / 0 |
| 2022 | 264 / -0.332 | 189 / -0.309 | 254 / -0.425 | 179 / -0.401 | 0 / 0 |
| 2023 | 316 / 0.434 | 190 / 0.575 | 319 / 0.403 | 190 / 0.578 | 0 / 0 |
| 2024 | 396 / 0.107 | 256 / 0.038 | 383 / 0.059 | 246 / -0.019 | 0 / 0 |
| 2025 | 292 / -0.062 | 194 / -0.074 | 304 / -0.068 | 205 / -0.076 | 0 / 0 |
| 2026 partial | 301 / -0.247 | 216 / -0.407 | 296 / -0.292 | 212 / -0.427 | 7 / 0 |

## Sector-wise actual results

All mapped sectors,including zero-trade/insufficient-history groups,are retained. Sector net rupee P&L sums independent stock/episode closed outcomes,not an investable portfolio return. AverageR and rupee profit can differ in sign. No pooled sectorPF is used as a headline.

| Sector | Filtered CENTRAL n / net R | Filtered HEAVY n / net R | Filtered HEAVY net₹ | Baseline HEAVY n / net R | Filtered HEAVY open / claims |
|---|---:|---:|---:|---:|---:|
| NIFTY AUTO | 276 / 0.027 | 269 / 0.007 | 3,582.52 | 378 / 0.081 | 2 / 21 |
| NIFTY CAPITAL GOODS | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY CEMENT | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY CHEMICALS | 9 / -1.076 | 9 / -1.105 | -11,956.83 | 19 / -0.303 | 1 / 0 |
| NIFTY CONSTRUCTION | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY CONSUMER DURABLES | 113 / -0.235 | 107 / -0.315 | -40,215.80 | 173 / -0.217 | 0 / 3 |
| NIFTY CONSUMER SERVICES | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY FINANCIAL SERVICES | 677 / -0.033 | 669 / -0.058 | -49,515.94 | 1029 / 0.008 | 3 / 17 |
| NIFTY FMCG | 181 / 0.183 | 180 / 0.087 | 18,166.52 | 340 / 0.036 | 0 / 6 |
| NIFTY HEALTHCARE INDEX | 254 / 0.035 | 252 / 0.008 | -274.86 | 483 / 0.003 | 0 / 11 |
| NIFTY IT | 162 / -0.143 | 162 / -0.220 | -41,866.76 | 248 / -0.079 | 1 / 7 |
| NIFTY MEDIA | 21 / 0.314 | 21 / 0.583 | 15,021.80 | 28 / 0.480 | 0 / 1 |
| NIFTY METAL | 101 / 0.213 | 102 / 0.182 | 23,480.92 | 132 / 0.127 | 0 / 0 |
| NIFTY OIL & GAS | 142 / -0.107 | 147 / -0.074 | -13,157.33 | 217 / -0.043 | 0 / 5 |
| NIFTY POWER | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |
| NIFTY REALTY | 60 / -0.066 | 56 / -0.067 | -4,975.67 | 87 / -0.153 | 0 / 2 |
| NIFTY TELECOMMUNICATIONS | 0 / — | 0 / — | 0.00 | 0 / — | 0 / 0 |

## Sector-by-year, actual filtered higher-stress case

Cells show closed n / net P&L₹;dagger means1–4closed trades;dash means no closed evidence. Both scenarios,all 27 years and the unfiltered comparison are in sector_year_summary.csv.

| Sector | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 partial |
|---|---:|---:|---:|---:|---:|---:|
| NIFTY AUTO | 16 / 1,572 | 12 / 18,430 | 24 / -11,070 | 37 / 17,655 | 30 / 5,403 | 26 / -4,263 | 34 / -17,719 |
| NIFTY CAPITAL GOODS | — | — | — | — | — | — | — |
| NIFTY CEMENT | — | — | — | — | — | — | — |
| NIFTY CHEMICALS | — | — | — | — | — | — | 9 / -11,957 |
| NIFTY CONSTRUCTION | — | — | — | — | — | — | — |
| NIFTY CONSUMER DURABLES | 3† / -311 | 14 / -85 | 10 / -13,327 | 6 / 5,672 | 14 / -3,022 | 8 / -3,954 | 9 / -4,337 |
| NIFTY CONSUMER SERVICES | — | — | — | — | — | — | — |
| NIFTY FINANCIAL SERVICES | 24 / 3,090 | 30 / 20,562 | 68 / -20,185 | 50 / 46,027 | 110 / -26,974 | 104 / -8,993 | 65 / -48,906 |
| NIFTY FMCG | 7 / 1,884 | 15 / 4,050 | 18 / -2,420 | 23 / 7,084 | 13 / 7,862 | 11 / -5,808 | 2† / 862 |
| NIFTY HEALTHCARE INDEX | 25 / 2,384 | 25 / -5,485 | 10 / -5,199 | 28 / 28,960 | 33 / 11,213 | 20 / -7,763 | 39 / -15,671 |
| NIFTY IT | 6 / -3,556 | 12 / -4,992 | 11 / -10,486 | 26 / 11,868 | 17 / 53 | 4† / -1,568 | 11 / -5,689 |
| NIFTY MEDIA | 2† / 1,057 | 2† / 1,034 | 1† / 1,044 | 1† / 2,430 | 1† / -1,375 | — | 1† / 2,381 |
| NIFTY METAL | 4† / 5,847 | 5 / 766 | 10 / -2,347 | 10 / 6,065 | 13 / 1,136 | 18 / 9,537 | 24 / 3,656 |
| NIFTY OIL & GAS | 2† / -2,718 | 11 / 4,771 | 20 / -14,539 | 6 / 2,755 | 4† / 2,086 | 12 / 6,620 | 11 / -10,427 |
| NIFTY POWER | — | — | — | — | — | — | — |
| NIFTY REALTY | 4† / 1,867 | 4† / 5,787 | 7 / -9,364 | 3† / 3,468 | 11 / 31 | 2† / -2,733 | 7 / -2,183 |
| NIFTY TELECOMMUNICATIONS | — | — | — | — | — | — | — |

## Individual-stock examples

Ordered by the smaller CENTRAL/HEAVY filtered closed count,then symbol;not by best PF. All 500 stock rows,including losses,no-trade and excluded names,are exported. Cells are individual-stock PF / closed trades. Latest column is the already-viewed2024–2026entry cohort,not freshOOS.

| Stock | Sector | Baseline HEAVY PF / n | Filtered CENTRAL PF / n | Filtered HEAVY PF / n | Latest filtered HEAVY PF / n | Filtered HEAVY open / claims |
|---|---|---:|---:|---:|---:|---:|
| DRREDDY | NIFTY HEALTHCARE INDEX | 0.78 / 26 | 0.59 / 20 | 0.58 / 20 | 0.00 / 5 | 0 / 0 |
| HINDUNILVR | NIFTY FMCG | 1.98 / 27 | 2.21 / 20 | 2.10 / 20 | 11.37 / 2 | 0 / 1 |
| BANKBARODA | NIFTY FINANCIAL SERVICES | 1.30 / 25 | 1.60 / 19 | 1.56 / 19 | 1.20 / 5 | 0 / 1 |
| MCX | NIFTY FINANCIAL SERVICES | 0.55 / 22 | 0.78 / 18 | 0.60 / 17 | 0.47 / 5 | 0 / 1 |
| CANBK | NIFTY FINANCIAL SERVICES | 1.08 / 21 | 1.08 / 16 | 1.40 / 18 | 0.57 / 4 | 0 / 0 |
| CHOLAFIN | NIFTY FINANCIAL SERVICES | 0.48 / 21 | 0.42 / 16 | 0.41 / 16 | 0.00 / 7 | 0 / 0 |
| M&M | NIFTY AUTO | 2.14 / 20 | 1.79 / 16 | 1.74 / 16 | No losses / 1 | 1 / 2 |
| VOLTAS | NIFTY CONSUMER DURABLES | 0.67 / 21 | 0.39 / 16 | 0.38 / 16 | 0.00 / 2 | 0 / 0 |
| ICICIBANK | NIFTY FINANCIAL SERVICES | 0.38 / 19 | 0.40 / 16 | 0.30 / 15 | 0.00 / 5 | 0 / 1 |
| RELIANCE | NIFTY OIL & GAS | 0.93 / 28 | 1.00 / 15 | 0.96 / 15 | — / 0 | 0 / 0 |
| SHRIRAMFIN | NIFTY FINANCIAL SERVICES | 0.63 / 19 | 0.66 / 15 | 0.64 / 15 | 0.92 / 3 | 0 / 1 |
| BAJAJHLDNG | NIFTY FINANCIAL SERVICES | 1.28 / 21 | 1.64 / 14 | 1.58 / 14 | 2.88 / 3 | 0 / 0 |
| BAJFINANCE | NIFTY FINANCIAL SERVICES | 1.36 / 19 | 1.02 / 14 | 0.99 / 14 | 0.31 / 6 | 0 / 0 |
| SBIN | NIFTY FINANCIAL SERVICES | 1.06 / 21 | 1.61 / 16 | 1.28 / 14 | 0.00 / 3 | 1 / 2 |
| SUNPHARMA | NIFTY HEALTHCARE INDEX | 1.13 / 20 | 0.80 / 14 | 0.79 / 14 | 0.00 / 2 | 0 / 0 |

99stocks are closed-profitable in both filtered cases without known filtered-account boundary claims;0of these retain open positions. Only12have at least10closed filtered trades in both cases,and0have20in both. These are descriptive counts,not significance thresholds or an admitted watchlist. Maximum closed counts across all filtered stock accounts are20CENTRAL/20HEAVY. No-loss PF samples are labelled; a high PF on one or two trades is not a validated edge.

## Unchanged assumptions and limitations

- RS uses the exact saved pre-entry sector20endpoints for both indices;strictly positive only. Missing/conflicted Nifty or sector endpoints block the new filtered book and do not change the baseline. No annual/year-end information is used for entry.
- Sector close>SMA200and stock return>sector return remain;SMA200slope is descriptive only. Next observed open,25kentry,100kindependent episode cash,5%stop,10%target,bearish-crossover exit,STOP_FIRST,original volume/open-gap constraints and no forced liquidation are unchanged.
- CENTRAL0.1%slippage/5observations cash release and HEAVY0.25%/10remain. HEAVYis joint execution stress,not isolated slippage alone. Verified current fees are applied historically;actual historical broker charges are not reconstructed.
- Original345stocks map to12indices with200history;135short-history and20unmapped names remain visible,as do3original asset-scope exclusions. Mapping is current industry exposure,not dated index membership;some histories are backcasts with uncertified historical publication.
- Source/provider adjustment,identity/action/calendar,omitted distributions,correlated stock entry dates and independent cash accounts remain. Closed PF does not settle a held-boundary claim or terminal open position.
- This hypothesis was chosen after inspecting historical RS diagnostics. No freshOOS,calibrated trade probability,multiple-testing-certified edge or optimized threshold is claimed. No automatic promotion of the opposite RS condition.

## Reproducibility

Policy:config/research/sector_positive_rs_v1.json. The config is asserted identical to the prior sector study apart from the new admission predicate. manifest.json and analysis_plan.json are frozen before outcomes. All original source/result/economic-code pins remain unchanged. baseline_parity.csv proves actual financial-path replay;postfilter_vs_actual.csv records entry/outcome comparison. See filter-tests.log,cost-tests.log,independent_verification.json and receipt.json for verification. No independent second execution engine is claimed.

Files:stock_findings.csv(500),stock_year_summary.csv(13500),sector_year_summary.csv(486),yearly_results.csv,sector_results.csv,actual_trade_ledger.csv,pending_entries.csv,stock_results.csv,stock_year_results.csv,stock_period_results.csv,filtered_both_profitable_no_known_claims.csv,postfilter_vs_actual.csv,baseline_parity.csv.

## Remaining

This fixed experiment is complete. One existing prospective-shadow research milestone remains INACTIVE; product 0 remaining; original collection 0/4 remaining (0% by milestone count,not data cleanliness). Coverage gaps,small samples and claims remain. No website expansion,live orders or prospective activation.

## Completed verification

Eight focused entry-filter/clock/execution fixtures and ten verified-fee/kernel regression tests PASS. Independent checks cover 16555 crossover admissions, 6324 baseline trade records, 14796 exact baseline financial paths, 10314 all-path trade accounts, 21027 fills and 4149 filtered buy clocks. All 54000 stock/year rows and 1944 sector/year rows reconcile. All 4087 manifest pins remain unchanged. Actual filtered executions match all 3970 earlier diagnostic closed records.

A report-only integer-versus-CSV-string comparison initially overcounted common-record differences. That invalid report attempt is retained in report-attempt-type-comparison; normalization corrects its difference count to zero. No engine, gate, trade or economic result was altered.
