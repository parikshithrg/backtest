# Sector-by-year results, higher execution stress and relative strength

Rules, fees, executions and the existing sector-index SMA200 setup are unchanged. This is read-only analysis of saved SETUP native CENTRAL/HEAVY ledgers. No new Nifty gate, RS filter, strategy rerun, optimized stock list or website feature.

## Main findings

Five sectors have positive summed closed net rupee P&L in both full-history cost cases: Auto, Financial Services, FMCG, Media, Metal. On entries where the sector’s pre-entry relative strength against Nifty is positive, four sectors remain closed-profitable in both cases: Auto, FMCG, Media, Metal. Financial Services loses money in that positive-RS slice. All historical claims and open accounts remain; closed profitability is not a complete economic or portfolio result.

The positive-RS slice does not improve the broad saved trade set: CENTRAL mean net −0.012R and HEAVY−0.042R, versus+0.106R/+0.068R for nonpositive RS. These are descriptive conditional means, not filtered-strategy simulations or proof that negativeRS should be traded. Stock samples, overlapping dates, changing coverage and known claims remain. No favorable regime is selected for deployment.

## Exact relative-strength definition

For each saved entry source close, use the same 20 sector observations and identical start/end dates for both indices:

`RS = (sector_end / sector_start) / (Nifty_end / Nifty_start) − 1`

RS>0 means the sector outperformed Nifty over that window; it does not necessarily mean the sector rose in absolute terms. Equality belongs to nonpositiveRS. Missing/conflicted exact endpoints are UNKNOWN, never forward-filled. The source date must strictly precede entry. The unchanged stock-leadership rule already requires stock return>sector return; every positive-sector-RS closed trade also has positive stock-relative-strength versus Nifty over those same endpoints.

Annual calendar-year sector RS is reported separately, using the previous year’s final Nifty session and the year’s final retained Nifty session, with sector closes on exactly those dates. It is year-end descriptive context and NEVER an entry label. First-year/prior-close gaps remain blank; 2026 ends 24 December and is partial.

## Full-history sector results under higher stress

All values below are sums of closed stock/episode P&L, not shared-capital returns or pooled PF. A positive amount can coexist with open/unresolved positions; these are separately shown. Positive-RS columns use the pre-entry label, not a positive year-end return.

| Sector | ALL CENTRAL ₹ | ALL HEAVY n / ₹ | Positive-RS HEAVY n / ₹ | Positive-RS profitable in both? | HEAVY positive-RS open / claims |
|---|---:|---:|---:|---|---:|
| NIFTY AUTO | 35,404.75 | 378 / 36,707.33 | 269 / 3,582.52 | Yes | 2 / 21 |
| NIFTY CHEMICALS | -7,051.24 | 19 / -7,498.03 | 9 / -11,956.83 | No | 1 / 0 |
| NIFTY CONSUMER DURABLES | -31,385.84 | 173 / -43,697.91 | 107 / -40,215.80 | No | 0 / 3 |
| NIFTY FINANCIAL SERVICES | 46,570.82 | 1029 / 8,431.08 | 669 / -49,515.94 | No | 3 / 17 |
| NIFTY FMCG | 47,050.09 | 340 / 13,332.47 | 180 / 18,166.52 | Yes | 0 / 6 |
| NIFTY HEALTHCARE INDEX | 23,876.90 | 483 / -1,003.16 | 252 / -274.86 | No | 0 / 11 |
| NIFTY IT | -9,727.41 | 248 / -22,729.83 | 162 / -41,866.76 | No | 1 / 7 |
| NIFTY MEDIA | 9,587.62 | 28 / 16,257.96 | 21 / 15,021.80 | Yes | 0 / 1 |
| NIFTY METAL | 27,471.73 | 132 / 21,215.02 | 102 / 23,480.92 | Yes | 0 / 0 |
| NIFTY OIL & GAS | -12,094.18 | 217 / -11,217.93 | 147 / -13,157.33 | No | 0 / 5 |
| NIFTY REALTY | -15,495.56 | 87 / -16,385.12 | 56 / -4,975.67 | No | 0 / 2 |

Healthcare illustrates the distinction between return metrics: its positive-RS HEAVY mean is slightly positive(+0.008R), but summed net rupee P&L is negative(−₹274.86). Profitability flags use rupees, not the meanR sign. Media has only 4 active stocks and 21 positive-RS HEAVY closed trades; do not infer broad-sector reliability from that sample. Positive-RS Auto/FMCG/Media still contain held-boundary claims. Metal’s positive-RS slice has no known open/boundary outcome, but full-history Metal still has a claim outside that slice. No-known-claim does not certify clean source data.

## Sector-by-year: higher-stress full setup

Cells show closed n / net P&L₹. A dagger marks1–4closed trades. A dash means no closed evidence, not an observed loss or a complete account. Both cost cases and every year 2000–2026 are in sector_year_summary.csv.

| Sector | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 partial |
|---|---:|---:|---:|---:|---:|---:|
| NIFTY AUTO | 28 / 4,104 | 25 / 17,196 | 42 / -12,675 | 42 / 25,879 | 39 / 15,669 | 30 / -5,370 | 45 / -15,418 |
| NIFTY CHEMICALS | — | — | — | — | — | — | 19 / -7,498 |
| NIFTY CONSUMER DURABLES | 6 / -4,403 | 21 / 2,664 | 20 / -22,993 | 10 / 365 | 19 / 82 | 13 / -2,437 | 18 / -8,050 |
| NIFTY FINANCIAL SERVICES | 33 / -1,309 | 81 / 48,423 | 73 / -25,687 | 124 / 53,740 | 147 / -24,519 | 132 / -5,367 | 76 / -52,887 |
| NIFTY FMCG | 25 / 9,029 | 33 / 19,946 | 31 / -12,407 | 38 / 1,194 | 33 / 9,077 | 18 / -10,297 | 3† / -515 |
| NIFTY HEALTHCARE INDEX | 42 / 17,421 | 40 / -10,954 | 21 / -16,046 | 42 / 34,960 | 69 / 18,530 | 65 / -12,259 | 65 / -9,875 |
| NIFTY IT | 10 / -1,411 | 16 / -2,906 | 17 / -18,304 | 34 / 23,426 | 28 / 13,977 | 5 / -2,770 | 15 / -7,307 |
| NIFTY MEDIA | 3† / 3,433 | 2† / 1,034 | 2† / 3,262 | 1† / 2,430 | 1† / -1,375 | — | 2† / 4,728 |
| NIFTY METAL | 5 / 4,484 | 9 / 6,934 | 12 / -1,309 | 14 / 9,498 | 21 / 1,197 | 20 / 10,568 | 28 / -2,104 |
| NIFTY OIL & GAS | 13 / 870 | 15 / 1,441 | 24 / -12,448 | 10 / 1,052 | 9 / 4,004 | 16 / 9,961 | 16 / -9,688 |
| NIFTY REALTY | 5 / 4,237 | 10 / 7,057 | 12 / -12,313 | 4† / 3,247 | 17 / -7,940 | 5 / -6,787 | 9 / 2,550 |

## Sector-by-year: only pre-entry positive sector RS

Same unchanged trades, diagnostic subset only. No skipped-entry/cash/occupancy simulation has been performed.

| Sector | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 partial |
|---|---:|---:|---:|---:|---:|---:|
| NIFTY AUTO | 16 / 1,572 | 12 / 18,430 | 24 / -11,070 | 37 / 17,655 | 30 / 5,403 | 26 / -4,263 | 34 / -17,719 |
| NIFTY CHEMICALS | — | — | — | — | — | — | 9 / -11,957 |
| NIFTY CONSUMER DURABLES | 3† / -311 | 14 / -85 | 10 / -13,327 | 6 / 5,672 | 14 / -3,022 | 8 / -3,954 | 9 / -4,337 |
| NIFTY FINANCIAL SERVICES | 24 / 3,090 | 30 / 20,562 | 68 / -20,185 | 50 / 46,027 | 110 / -26,974 | 104 / -8,993 | 65 / -48,906 |
| NIFTY FMCG | 7 / 1,884 | 15 / 4,050 | 18 / -2,420 | 23 / 7,084 | 13 / 7,862 | 11 / -5,808 | 2† / 862 |
| NIFTY HEALTHCARE INDEX | 25 / 2,384 | 25 / -5,485 | 10 / -5,199 | 28 / 28,960 | 33 / 11,213 | 20 / -7,763 | 39 / -15,671 |
| NIFTY IT | 6 / -3,556 | 12 / -4,992 | 11 / -10,486 | 26 / 11,868 | 17 / 53 | 4† / -1,568 | 11 / -5,689 |
| NIFTY MEDIA | 2† / 1,057 | 2† / 1,034 | 1† / 1,044 | 1† / 2,430 | 1† / -1,375 | — | 1† / 2,381 |
| NIFTY METAL | 4† / 5,847 | 5 / 766 | 10 / -2,347 | 10 / 6,065 | 13 / 1,136 | 18 / 9,537 | 24 / 3,656 |
| NIFTY OIL & GAS | 2† / -2,718 | 11 / 4,771 | 20 / -14,539 | 6 / 2,755 | 4† / 2,086 | 12 / 6,620 | 11 / -10,427 |
| NIFTY REALTY | 4† / 1,867 | 4† / 5,787 | 7 / -9,364 | 3† / 3,468 | 11 / 31 | 2† / -2,733 | 7 / -2,183 |

## Annual sector performance relative to Nifty: context only

Cells are the sector/Nifty growth-factor ratio change in percent over exact shared calendar-year endpoints. These future year-end values are not used to admit, reject or classify an earlier entry. The values should not be confused with a stock’s strategy P&L in the preceding tables.

| Sector | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 partial |
|---|---:|---:|---:|---:|---:|---:|
| NIFTY AUTO | -3.00% | -4.15% | 10.53% | 22.99% | 12.72% | 11.71% | 2.37% |
| NIFTY CHEMICALS | — | — | — | — | — | — | 2.24% |
| NIFTY CONSUMER DURABLES | 8.40% | 17.71% | -16.79% | 2.53% | 23.42% | -20.44% | 4.84% |
| NIFTY FINANCIAL SERVICES | -9.08% | -8.19% | 4.98% | -5.69% | 0.57% | 6.27% | 5.83% |
| NIFTY FMCG | -1.25% | -11.41% | 12.66% | 7.49% | -8.39% | -11.62% | -11.36% |
| NIFTY HEALTHCARE INDEX | 36.23% | -4.68% | -14.49% | 10.77% | 29.18% | -11.40% | 34.74% |
| NIFTY IT | 34.84% | 28.57% | -29.11% | 3.38% | 12.15% | -20.90% | -13.83% |
| NIFTY MEDIA | -20.43% | 8.41% | -13.94% | -0.12% | -30.04% | -28.08% | 13.65% |
| NIFTY METAL | 1.12% | 36.69% | 16.71% | -1.14% | -0.35% | 16.83% | 5.61% |
| NIFTY OIL & GAS | -7.08% | 7.18% | 10.06% | -6.24% | 3.99% | 3.01% | -7.44% |
| NIFTY REALTY | -8.51% | 24.28% | -14.51% | 51.09% | 23.52% | -24.51% | 7.81% |

For example,Healthcare outperforms Nifty over partial2026 by34.74%, yet that does not imply its stock setup trades are profitable. Relative performance, entry timing and the actual stop/target path are different quantities. These tables describe those distinctions; they do not establish their cause or an optimized rule.

## Stocks profitable under both cases, including their positive-sector-RS trades

The main intersection has 72 names: full setup closed-profitable in CENTRAL and HEAVY without known full-account boundary claims, and positive-RS slice also closed-profitable in both. The full-history no-claim list remains exactly 100 names. The positive-RS slice alone has 99 closed-profit names without slice claims; 9 of those have full-account claims elsewhere. Keep full-account and slice-account flags separate.

Examples are ordered by the smaller CENTRAL/HEAVY positive-RS trade count, then symbol—not by maximumPF. Cells show PF / closed n. The latest column is entry2024–2026, partial/censored.

| Stock | Sector | Full HEAVY PF / n | Positive-RS CENTRAL PF / n | Positive-RS HEAVY PF / n | Latest positive-RS HEAVY PF / n | Full HEAVY open / claims |
|---|---|---:|---:|---:|---:|---:|
| BAJAJHLDNG | NIFTY FINANCIAL SERVICES | 1.28 / 21 | 1.64 / 14 | 1.58 / 14 | 2.88 / 3 | 0 / 0 |
| UNITDSPR | NIFTY FMCG | 1.12 / 22 | 1.97 / 15 | 1.61 / 14 | — / 0 | 0 / 0 |
| BHARATFORG | NIFTY AUTO | 1.57 / 17 | 1.56 / 13 | 1.10 / 13 | 1.80 / 2 | 1 / 0 |
| MFSL | NIFTY FINANCIAL SERVICES | 1.39 / 23 | 1.12 / 13 | 1.54 / 15 | 0.84 / 3 | 0 / 0 |
| BAJAJFINSV | NIFTY FINANCIAL SERVICES | 2.84 / 20 | 2.57 / 12 | 2.49 / 12 | 1.75 / 4 | 0 / 0 |
| TITAN | NIFTY CONSUMER DURABLES | 1.67 / 17 | 1.09 / 13 | 1.22 / 12 | 0.00 / 3 | 0 / 0 |
| WOCKPHARMA | NIFTY HEALTHCARE INDEX | 1.28 / 21 | 1.31 / 12 | 1.28 / 12 | 0.00 / 3 | 0 / 0 |
| COFORGE | NIFTY IT | 1.95 / 15 | 1.77 / 10 | 1.36 / 9 | — / 0 | 0 / 0 |
| EMAMILTD | NIFTY FMCG | 1.67 / 17 | 1.16 / 9 | 1.13 / 9 | — / 0 | 0 / 0 |
| RADICO | NIFTY FMCG | 1.33 / 14 | 3.61 / 9 | 2.18 / 9 | No losses / 1 | 0 / 0 |
| BSE | NIFTY FINANCIAL SERVICES | 1.56 / 15 | 1.66 / 8 | 1.61 / 8 | 1.70 / 4 | 0 / 0 |
| FORCEMOT | NIFTY AUTO | 13.25 / 9 | 11.76 / 8 | 11.45 / 8 | No losses / 2 | 0 / 0 |

Only 12 of the 99 positive-RS survivors have at least 10 closed slice trades in both cases;none has 20 in both. None of those 99 has a positive-RS terminal open entry, but3of the72intersection names have a full-account open position outside the positive-RS slice. These remain incomplete account outcomes. No-loss PF samples are labelled; missing latest trades are not passes or losses.

BAJAJHLDNG has profitable full and positive-RS histories, but latest positive-RS HEAVY evidence is only 3 trades. TITAN and WOCKPHARMA retain full-positive-RS profitability but each has 3 latest positive-RS HEAVY losses. MFSL’s latest positive-RS HEAVY PF is below 1 over 3 trades. UNITDSPR, COFORGE and EMAMILTD have no latest positive-RS HEAVY closed trades. The report keeps these negative/absent later observations instead of promoting only full-history winners.

## Data, samples and interpretation

- Original coverage remains:all500stockrows;345stocksmap to12indices with200history;135short-index-history stocks and20unmapped remain explicit. Canonical NSE sector closes are used; the original rejected cached price overlaps are not reintroduced.
- Full SETUP3154/3134closed CENTRAL/HEAVYand17open in each remain unchanged;102/104known full boundary claims remain. Positive-RS slices have7open in each and72/73claims. Claims are never given zero/assumed profit. No fresh data pull or engine rerun.
- The4000stock/scenario/scope rows retain zero-trade names. Dense sector-year rows include every sector/year/cost/scope; sparse stock-yearRS rows omit only cells without filled entries. ALL overlaps POSITIVE/NONPOSITIVE/UNKNOWN;do not add ALLto its component slices.
- Sector sums involve independent episode cash and correlated stocks sharing market dates, not an investable portfolio. Distinct-date counts and maximum same-date clusters are included; trade counts are not assumed independent observations.
- PositiveRS is predeclared at>0over the existing20-sector-observation horizon; no return horizon/threshold/sector/stock parameter search. This is inspected history with no freshOOS,calibrated probability,multiple-testing-controlled edge or new live selection rule.
- A strategy that actually rejects nonpositiveRS entries can have different later occupancy,quantities,cash and accepted trades. The present positiveRS subset must not be labelled that strategy’s backtest.
- Current broad-industry mapping,retrospective/backcast index history,uncertified historical publication,provider adjustment/identity/action/calendar information and omitted distributions remain. The canonical Nifty price index and sectors are price-return indices, not total-return reinvestment models.
- HEAVY retains0.25%modeled slippage plus10-observation cash release versus0.1%/5CENTRAL. It is joint execution stress. Current verified fees applied historically are not actual historical charges.

## Verification and files

Eight targeted known-answer tests PASS. Independent checks cover55765sectorRSdates,all6288unchanged SETUPclosed trades,240pending source clocks,4000stockRSrows,27000stockyearrows,3888sector-yearRSrows and459separate calendar-context rows. Exact Fraction RS and all stock/year/sector partition sums reconcile. All4049source/result/policy/site pins remain unchanged. Year-end information is not used for entry labels.

- sector_year_summary.csv:486compact sector/year rows, both costs, full/positiveRS, netPnL/n/claims and separate annual relative strength.
- stock_overview.csv:500compact stock rows with full-account/slice PF,n,netPnL,samples,source status and latest results.
- stock_year_overview.csv:13500compact stock/year rows, both costs and positiveRS slices.
- full_both_profitable_no_full_claims.csv:100unchanged full-period descriptive survivors.
- positive_RS_both_profitable_no_slice_claims.csv:99slice survivors; retain their full-account flags.
- full_and_positive_RS_both_profitable_no_full_claims.csv:72intersection names with all samples/later results.
- sector_year_results.csv and sector_year_with_relative_strength.csv:3888dense detailed cells.
- stock_year_results.csv and stock_year_RS_results.csv:27000dense ALLrows and5239nonempty RSrows.
- labelled_trades.csv,labelled_pending.csv,sector_RS_observations.csv,calendar_year_sector_vs_nifty.csv:exact source clocks and calculations.
- analysis_plan.json,execution_manifest.json,independent_verification.json,receipt.json,input_capsule:reproducibility.

## Remaining

One existing prospective-shadow research milestone remains INACTIVE. Product 0 remaining; original collection 0/4 remaining (0% by milestone count,not data cleanliness). Sector mapping/history gaps and economic claims remain. No live orders,website expansion or prospective activation.
