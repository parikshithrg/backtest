# Actual sector-index SMA200 delivery test

The Nifty 50 SMA200 gate has been removed. This is a new frozen sector-index experiment using actual execution resimulation, not a filter on the previous trade list. No Nifty condition, calendar or return comparison is used in admission. Old experiments remain untouched.

## Frozen setup

- Fresh stock 20/50 SMA bullish crossover at the completed close.
- The mapped actual NSE sector price index must be strictly above its own 200-observation SMA on that exact stock-source date.
- Stock return over 20 sector-index observations must exceed that same sector-index return, using exact endpoints within the same stock episode. This replaces the old peer-relative leadership comparison and removes the old peer-vs-Nifty rule.
- Sector SMA200 rising/nonrising over 20 observations is descriptive only, not another optimized filter.
- Next observed open, ₹25,000 entry, ₹100,000 independent episode cash, 5% stop, 10% target, bearish-crossover exit,STOP_FIRST,volume/open-gap constraints and corrected current Zerodha/NSE fees are unchanged. No sector-deterioration forced exit or time exit.
- Matched control has identical known sector200/stock20endpoint coverage and stock leadership but omits the sector-above-200 gate. It has no Nifty filter. Both books are actually simulated; accepted trades/cash/occupancy can differ.

## Input coverage and unresolved limitations

Canonical source: public NSE historical index archives, with recent NSE daily-index-close files reconciled. Stored Workspace/Kite sector prices were compared and excluded from calculations because they disagree on 3111 overlapping rows; no provider stitching or favorable price choice. NSE-internal versions have zero conflicting sector-date closes in this snapshot. Fourteen capped quarterly queries were replaced by 52 smaller requests before outcomes. Mapping is current broad-industry exposure, not historical index membership. Source dates may include backcast index history; actual launch/publication availability is not certified.

| Sector index | Retained dates | First / last close | At least 200 observations? |
|---|---:|---|---|
| NIFTY AUTO | 5705 | 2004-01-01 / 2026-12-24 | Yes |
| NIFTY CAPITAL GOODS | 28 | 2026-11-16 / 2026-12-24 | No |
| NIFTY CEMENT | 211 | 2026-02-17 / 2026-12-24 | Yes |
| NIFTY CHEMICALS | 443 | 2025-03-11 / 2026-12-24 | Yes |
| NIFTY CONSTRUCTION | 28 | 2026-11-16 / 2026-12-24 | No |
| NIFTY CONSUMER DURABLES | 5387 | 2005-04-01 / 2026-12-24 | Yes |
| NIFTY CONSUMER SERVICES | 28 | 2026-11-16 / 2026-12-24 | No |
| NIFTY FINANCIAL SERVICES | 5705 | 2004-01-01 / 2026-12-24 | Yes |
| NIFTY FMCG | 6708 | 2000-01-03 / 2026-12-24 | Yes |
| NIFTY HEALTHCARE INDEX | 5390 | 2005-04-01 / 2026-12-24 | Yes |
| NIFTY IT | 6708 | 2000-01-03 / 2026-12-24 | Yes |
| NIFTY MEDIA | 5201 | 2005-12-30 / 2026-12-24 | Yes |
| NIFTY METAL | 3829 | 2011-07-12 / 2026-12-24 | Yes |
| NIFTY OIL & GAS | 5387 | 2005-04-01 / 2026-12-24 | Yes |
| NIFTY POWER | 28 | 2026-11-16 / 2026-12-24 | No |
| NIFTY REALTY | 4951 | 2006-12-29 / 2026-12-24 | Yes |
| NIFTY TELECOMMUNICATIONS | 28 | 2026-11-16 / 2026-12-24 | No |

All 500 stocks remain in the output. 480 have a current sector mapping ; 20 (Services, Textiles, Diversified) are unmapped.345 map to 12 indices with at least 200 observations; 135 map to five indices with only 28 observations. History starts and warmup differ; missing exact dates or stock endpoints block the individual signal. A mapping or200history does not imply eligible or profitable trades. Three original trust exclusions remain where applicable. No proxy or Nifty fallback is substituted.

## Actual execution comparison

These are descriptive closed-trade R averages across independent accounts, not pooled stock PF or shared-capital returns. Pending economic claims and open positions remain unpriced.

| Book | Cost | Closed | Net winners % | Mean net R | Open | Boundary claims |
|---|---|---:|---:|---:|---:|---:|
| REFERENCE | CENTRAL | 4824 | 37.0 | 0.022 | 23 | 128 |
| REFERENCE | HEAVY | 4811 | 36.2 | -0.016 | 23 | 132 |
| SETUP | CENTRAL | 3154 | 37.4 | 0.031 | 17 | 102 |
| SETUP | HEAVY | 3134 | 36.8 | -0.001 | 17 | 104 |

REFERENCE means the matched sector-agnostic control, not the old Nifty baseline. The old Nifty/peer setup is not a matched comparator because this experiment changes benchmark coverage, removes its market/proxy filters and compares stock leadership with the actual sector. Positive slices do not certify an edge.

## Every entry year

Entry-year cohorts follow saved exits through 24 December 2026, not calendar-year realized portfolio returns. 2026 is partial. All stock/year/book/cost rows are exported, including no-trade years.

| Entry year | Sector gate CENTRAL n / net R | Sector gate HEAVY n / net R | Control CENTRAL n / net R | Setup CENTRAL open / claims |
|---|---:|---:|---:|---:|
| 2000 | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2001 | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2002 | 0 / — | 0 / — | 0 / — | 0 / 0 |
| 2003 | 2 / -1.060 | 2 / -1.090 | 9 / 0.611 | 0 / 0 |
| 2004 | 1 / -1.075 | 1 / -1.104 | 1 / -1.075 | 0 / 0 |
| 2005 | 16 / -0.421 | 17 / -0.660 | 22 / -0.145 | 0 / 9 |
| 2006 | 19 / -0.588 | 19 / -0.633 | 19 / -0.588 | 0 / 3 |
| 2007 | 77 / 0.195 | 82 / 0.235 | 100 / 0.174 | 0 / 1 |
| 2008 | 20 / 0.361 | 18 / 0.426 | 87 / -0.127 | 0 / 0 |
| 2009 | 26 / 0.374 | 26 / 0.470 | 66 / 0.451 | 0 / 3 |
| 2010 | 90 / 0.301 | 87 / 0.236 | 94 / 0.371 | 0 / 0 |
| 2011 | 43 / -0.643 | 41 / -0.653 | 124 / 0.011 | 0 / 1 |
| 2012 | 35 / -0.213 | 37 / -0.288 | 51 / 0.012 | 0 / 4 |
| 2013 | 46 / -0.061 | 45 / -0.065 | 81 / 0.230 | 0 / 31 |
| 2014 | 121 / 0.159 | 120 / 0.132 | 132 / 0.200 | 0 / 22 |
| 2015 | 121 / -0.102 | 121 / -0.112 | 226 / -0.207 | 0 / 6 |
| 2016 | 65 / 0.297 | 65 / 0.213 | 159 / 0.215 | 0 / 7 |
| 2017 | 146 / 0.343 | 148 / 0.312 | 174 / 0.262 | 0 / 13 |
| 2018 | 183 / -0.283 | 177 / -0.333 | 254 / -0.270 | 0 / 2 |
| 2019 | 147 / -0.302 | 150 / -0.280 | 288 / -0.195 | 0 / 0 |
| 2020 | 170 / 0.223 | 170 / 0.182 | 262 / 0.329 | 0 / 0 |
| 2021 | 257 / 0.317 | 252 / 0.300 | 267 / 0.314 | 0 / 0 |
| 2022 | 264 / -0.332 | 254 / -0.425 | 450 / -0.210 | 0 / 0 |
| 2023 | 316 / 0.434 | 319 / 0.403 | 393 / 0.413 | 0 / 0 |
| 2024 | 396 / 0.107 | 383 / 0.059 | 439 / 0.055 | 0 / 0 |
| 2025 | 292 / -0.062 | 304 / -0.068 | 516 / -0.067 | 0 / 0 |
| 2026 (partial) | 301 / -0.247 | 296 / -0.292 | 610 / -0.223 | 17 / 0 |

## Sector-wise results

All mapped sectors retained, including no-trade sectors and insufficient-history exclusions.

| Sector | Setup CENTRAL closed / mean net R | Setup HEAVY closed / mean net R | Control CENTRAL closed / mean net R | CENTRAL profitable stocks / active stocks |
|---|---:|---:|---:|---:|
| NIFTY AUTO | 381 / 0.081 | 378 / 0.081 | 585 / 0.022 | 24 / 39 |
| NIFTY CAPITAL GOODS | 0 / — | 0 / — | 0 / — | 0 / 0 |
| NIFTY CEMENT | 0 / — | 0 / — | 0 / — | 0 / 0 |
| NIFTY CHEMICALS | 19 / -0.282 | 19 / -0.303 | 49 / -0.154 | 4 / 18 |
| NIFTY CONSTRUCTION | 0 / — | 0 / — | 0 / — | 0 / 0 |
| NIFTY CONSUMER DURABLES | 177 / -0.155 | 173 / -0.217 | 280 / 0.117 | 5 / 16 |
| NIFTY CONSUMER SERVICES | 0 / — | 0 / — | 0 / — | 0 / 0 |
| NIFTY FINANCIAL SERVICES | 1035 / 0.038 | 1029 / 0.008 | 1399 / 0.019 | 43 / 92 |
| NIFTY FMCG | 344 / 0.115 | 340 / 0.036 | 519 / 0.023 | 18 / 27 |
| NIFTY HEALTHCARE INDEX | 483 / 0.048 | 483 / 0.003 | 743 / -0.025 | 25 / 44 |
| NIFTY IT | 248 / -0.036 | 248 / -0.079 | 464 / 0.066 | 12 / 23 |
| NIFTY MEDIA | 31 / 0.260 | 28 / 0.480 | 77 / 0.118 | 3 / 4 |
| NIFTY METAL | 134 / 0.163 | 132 / 0.127 | 225 / 0.077 | 9 / 18 |
| NIFTY OIL & GAS | 213 / -0.047 | 217 / -0.043 | 334 / 0.020 | 9 / 17 |
| NIFTY POWER | 0 / — | 0 / — | 0 / — | 0 / 0 |
| NIFTY REALTY | 89 / -0.142 | 87 / -0.153 | 149 / -0.092 | 4 / 11 |
| NIFTY TELECOMMUNICATIONS | 0 / — | 0 / — | 0 / — | 0 / 0 |

## Stock-wise examples

Examples are ordered by the smaller of  CENTRAL / HEAVY setup closed counts, then symbol; not best-PF selection. All500stock comparisons are in stock_findings.csv. Cells show individual PF / n.

| Stock | Sector | Setup CENTRAL PF / n | Setup HEAVY PF / n | Control CENTRAL PF / n | Latest2024–2026 setup CENTRAL PF / n | CENTRAL open / claims |
|---|---|---:|---:|---:|---:|---:|
| HINDUNILVR | NIFTY FMCG | 2.08 / 27 | 1.98 / 27 | 1.57 / 41 | 17.25 / 2 | 0 / 1 |
| RELIANCE | NIFTY OIL & GAS | 0.92 / 26 | 0.93 / 28 | 1.07 / 41 | 1.85 / 2 | 0 / 0 |
| BANKBARODA | NIFTY FINANCIAL SERVICES | 1.34 / 25 | 1.30 / 25 | 1.26 / 26 | 1.17 / 7 | 0 / 1 |
| DRREDDY | NIFTY HEALTHCARE INDEX | 0.70 / 25 | 0.78 / 26 | 0.76 / 37 | 0.24 / 7 | 0 / 1 |
| GLENMARK | NIFTY HEALTHCARE INDEX | 1.46 / 23 | 1.17 / 23 | 1.03 / 35 | 2.36 / 6 | 0 / 2 |
| MCX | NIFTY FINANCIAL SERVICES | 0.69 / 23 | 0.55 / 22 | 0.53 / 28 | 0.48 / 5 | 0 / 0 |
| UNITDSPR | NIFTY FMCG | 1.31 / 23 | 1.12 / 22 | 1.39 / 35 | 0.00 / 1 | 0 / 0 |
| BAJAJHLDNG | NIFTY FINANCIAL SERVICES | 1.33 / 21 | 1.28 / 21 | 1.05 / 24 | 1.44 / 4 | 0 / 0 |
| CHOLAFIN | NIFTY FINANCIAL SERVICES | 0.50 / 21 | 0.48 / 21 | 0.55 / 24 | 0.08 / 9 | 0 / 0 |
| LUPIN | NIFTY HEALTHCARE INDEX | 0.75 / 23 | 0.77 / 21 | 0.55 / 33 | 0.75 / 8 | 0 / 1 |
| MFSL | NIFTY FINANCIAL SERVICES | 1.15 / 21 | 1.39 / 23 | 0.97 / 29 | 0.98 / 6 | 0 / 0 |
| SBIN | NIFTY FINANCIAL SERVICES | 1.27 / 23 | 1.06 / 21 | 1.16 / 30 | 0.00 / 3 | 1 / 3 |
| WOCKPHARMA | NIFTY HEALTHCARE INDEX | 1.33 / 21 | 1.28 / 21 | 1.05 / 32 | 1.35 / 7 | 0 / 0 |
| APOLLOHOSP | NIFTY HEALTHCARE INDEX | 1.05 / 21 | 0.89 / 20 | 0.62 / 35 | 0.61 / 8 | 0 / 1 |
| NESTLEIND | NIFTY FMCG | 1.52 / 20 | 1.45 / 20 | 1.21 / 28 | 0.00 / 4 | 0 / 3 |

100stocks have positive closed rupee P&L under both setup cost scenarios without known held-boundary claims. This is descriptive and includes small samples/open positions; it is not an admitted watchlist. Maximum stock setup closed counts are27 CENTRAL / 28 HEAVY;19stocks reach 20 CENTRAL closed trades, which is not a statistical qualification threshold.

## Limits and interpretation

- This is one declared new hypothesis; no sector, stock, threshold or exit has been selected to maximize results. Previously viewed history and multiple earlier project trials remain; no freshOOS or corrected significance claim is added.
- Current-sector mapping can retrospectively misclassify earlier business exposure. The stock need not be an actual index constituent. Broad financial services is used for that current industry; no result-driven bank/NBFC/insurance remapping. Cement is an exposure benchmark for current Construction Materials, not a claim that every mapped stock was a cement-index member.
- Sector histories can be backcast before index launch. Close-source consistency does not certify when the index was publicly available. Observed calendars and raw-stock/Kite-adjusted feature continuity/action/dividend flags remain.
- Current published fees applied to all historical prices are not actual historical charges. HEAVY combines0.25%slippage and10-observation credit delay versus CENTRAL0.1%/5.
- Open and known economic boundary claims are separately reported; closed PF does not complete an unresolved account. Empty sectors/years are missing trading evidence, not demonstrated loss or success.
- Funds are independent stock/episode accounts, not shared portfolio cash. No actual live trade identification, orders or prospective paper activation.

## Reproducibility

Policy:config/research/sector_index_sma200_v1.json; canonical raw responses:data/sector_index_sma200_v1/nse_history; input_freeze.json and manifest.json frozen before actual outcomes. All prior results and economic code remain unchanged. See gate-tests.log,cost-tests.log,independent_verification.json and receipt.json for checks; original per-path cash audits are retained.

Files:stock_findings.csv(500wide rows),stock_results.csv,stock_yearly_results.csv,stock_period_results.csv,yearly_results.csv,sector_results.csv,slope_descriptive.csv,trade_diagnostics.csv,pending_entries.csv,crossover_admissions.csv,execution_decisions.csv,sector_coverage.json,sector_source_conflicts.json,discarded_provider_disagreements.json.

## Remaining

This sector experiment is complete. One existing prospective-shadow research milestone remains INACTIVE; product 0 remaining; collection 0/4 remaining (0% by milestone count,not data cleanliness). Missing sector history and mapping exceptions remain visible and are not silently counted as complete histories.

## Completed verification

Nine focused sector-gate tests and ten existing verified-fee/kernel tests pass. Independent checks cover 55765 sector dates,16555fresh stock crossover/gate opportunities,16017all-path closed trades,32580fills and16563buy-source clocks. All54000stock/year rows reconcile;all per-path cash audits pass. All3509manifest pins are unchanged. No independent second execution engine is claimed.
