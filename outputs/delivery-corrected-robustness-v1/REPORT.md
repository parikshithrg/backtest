# Corrected-cost delivery setup: stock-wise robustness and later periods

The market/sector/stock-leadership setup, fees, stops/targets, risk allocation and execution rules remain frozen. This is read-only analysis of the saved corrected-cost simulations across all500stocks. No new engine run, data pull, optimization or feature expansion. All named lists are retrospective diagnostics, not trade recommendations or an earlier-only stock admission policy.

## What remains profitable under higher slippage?

| Descriptive count | Stocks |
|---|---:|
| Positive closed-trade net profit under CENTRAL | 224 |
| Positive closed-trade net profit under HEAVY | 212 |
| Positive in both | 195 |
| Positive in both, no known held-boundary claim in either | 159 |
| Above, with no terminal open position either | 155 |
| Both-positive but held-boundary claims retained separately | 36 |
| CENTRAL profit lost under HEAVY | 29 |

Profitability here means positive recorded net rupeePnL over at least one closed trade. It is not a calibrated probability or a statistical pass. PF and meanR are reported separately. Current tariffs applied to historical prices are a constant-fee scenario, not an actual historical contract-note reconstruction.

CENTRAL market-fill slippage is0.1%;HEAVY0.25%. HEAVYalso retains the original10-observation cash-release delay versus5forCENTRAL. This is the existing execution-stress case,not a new isolated slippage parameter experiment. Saved paths show zero insufficient-spendable-cash rejections for this setup. Higher slippage can alter quantities,opening-budget rejections,entry/exit paths and threshold outcomes; stockPFneed not decrease monotonically. All those original outcomes are retained.

## Most-sampled both-positive stocks without known held-boundary claims

Examples are ordered by the smaller of the two full-history closed-trade counts, then alphabetically, not by maximumPF. The full159-stock list is in profitable_both_slippage.csv. All examples remain below20trades; current membership, retrospective sector proxy, source/action/calendar and independent-episode assumptions still apply.

| Stock | CENTRAL PF / n | HEAVY PF / n | 2020-2026 HEAVY PF / n | 2024-2026 HEAVY PF / n | Positive after best winner omitted in both? |
|---|---:|---:|---:|---:|---|
| COFORGE | 1.41 / 13 | 1.37 / 13 | 0.85 / 8 | 2.82 / 3 | Yes |
| BAJAJHLDNG | 1.06 / 12 | 1.03 / 12 | 3.03 / 6 | 1.31 / 2 | No |
| HINDUNILVR | 2.11 / 12 | 2.04 / 12 | 0.57 / 5 | 0.00 / 1 | Yes |
| JSWSTEEL | 2.11 / 12 | 2.37 / 13 | 1.10 / 6 | 3.49 / 3 | Yes |
| COLPAL | 1.19 / 11 | 1.15 / 11 | 0.00 / 3 | 0.00 / 2 | No |
| HEGAM | 1.07 / 11 | 1.04 / 11 | 1.21 / 10 | 3.47 / 3 | No |
| JINDALSTEL | 2.44 / 13 | 1.67 / 11 | 1.09 / 6 | 0.79 / 4 | Yes |
| JKTYRE | 1.40 / 11 | 1.18 / 12 | 1.19 / 5 | 1.79 / 2 | No |
| ABB | 3.11 / 11 | 2.58 / 10 | No loss / 3 | No loss / 2 | Yes |
| APOLLOHOSP | 1.33 / 10 | 1.29 / 10 | 2.20 / 8 | 0.68 / 4 | No |
| BAJAJFINSV | 1.84 / 10 | 2.16 / 11 | 1.20 / 5 | 0.87 / 3 | Yes |
| BANKINDIA | 1.68 / 11 | 3.11 / 10 | 4.59 / 2 | 4.59 / 2 | Yes |

COFORGEandHINDUNILVRillustrate full-history profitability alongside losses in the broader recent cohort. BAJAJHLDNGhas a small full-history margin underHEAVYand loses that profit when its largest winner is omitted. These are reasons to retain the time/sample warnings,not to optimize new filters. No-loss samples are shown as such rather than promoted through an infinitePFrank.

## Later-period and largest-winner checks

These counts overlap; they are not independent statistical tests or a sequential validation funnel. Every later cohort must have at least one closed trade in both cases to count as positive. A cohort with no trades is missing evidence,not a demonstrated loss.

| Condition among the159 no-boundary full-period survivors | Stocks |
|---|---:|
| Positive even after omitting the largest net winner in each full-period ledger | 78 |
| Positive in both2016-2019and2020-2026entry cohorts under bothcases | 30 |
| Positive in latest2024-2026entry cohort under bothcases | 95 |
| Full period,both later cohorts,latest cohort and best-winner omission all positive | 11 |
| At least10full-period closed trades in bothcases | 22 |

Largest-winner omission is arithmetic on a fixed closed ledger. It does not simulate a missed entry, changed occupancy or subsequent trade sequence, and is not a bootstrap interval or proof of robustness. A remaining profit of one rupee still counts as positive here; magnitude and sample warnings are in the CSV. No targets,stops or holding periods were changed.

## Names positive across all descriptive checks, with small samples exposed

The following11names pass those fixed retrospective conditions. Each remains too sparse to establish a reliable stock-specific edge. Later cohorts overlap the full-history sample; the latest cohort is part of2020-2026,so this is not multiple independent confirmations.

| Stock | CENTRAL PF / n | HEAVY PF / n | 2016-2019 CENTRAL n | 2020-2026 CENTRAL n | Latest2024-2026 CENTRAL n |
|---|---:|---:|---:|---:|---:|
| IOC | 4.28 / 10 | 2.78 / 11 | 1 | 2 | 1 |
| M&M | 1.77 / 10 | 2.08 / 11 | 2 | 6 | 2 |
| APLAPOLLO | 3.07 / 9 | 2.97 / 9 | 2 | 7 | 1 |
| CEATLTD | 6.33 / 9 | 6.17 / 9 | 1 | 4 | 1 |
| MOTILALOFS | 3.61 / 9 | 3.52 / 9 | 2 | 7 | 2 |
| GMRAIRPORT | 1.78 / 8 | 1.75 / 8 | 3 | 2 | 1 |
| GODFRYPHLP | 1.66 / 8 | 1.61 / 8 | 4 | 4 | 1 |
| PRESTIGE | 1.81 / 8 | 2.36 / 7 | 2 | 5 | 2 |
| HDFCAMC | 2.51 / 5 | 2.66 / 5 | 1 | 4 | 1 |
| IDFCFIRSTB | 2.70 / 5 | 2.64 / 5 | 4 | 1 | 1 |
| ZENSARTECH | 11.14 / 5 | 10.04 / 5 | 1 | 1 | 1 |

No live or paper-observation policy has been activated for these names. They are a reproducible description of this already-viewed history,not an approved watchlist. Their no-boundary flag means no known held-boundary claim in these saved ledgers,not certified economic continuity or clean source data.

## Later entry-cohort results

Assign cohorts by entry date and follow actual recorded exits through24December2026. Open/unresolved entries remain attached to entry cohorts.2026is partial; recent cohorts have shorter follow-through. The2024-2026diagnostic is the fixed final three calendar years,not an optimized cut point. It overlaps2020-2026and must not be added to the original partition totals.

| Entry cohort | CENTRAL closed / mean net R | HEAVY closed / mean net R | CENTRAL open / unresolved | HEAVY open / unresolved |
|---|---:|---:|---:|---:|
| EARLY_2000_2015 | 481 / 0.160 | 482 / 0.114 | 0 / 73 | 0 / 76 |
| LATER_2016_2019 | 528 / -0.084 | 524 / -0.132 | 0 / 31 | 0 / 31 |
| RECENT_2020_2026 | 1711 / 0.037 | 1706 / 0.006 | 9 / 0 | 8 / 0 |
| LATEST_2024_2026 | 803 / -0.138 | 798 / -0.171 | 9 / 0 | 8 / 0 |

These are descriptive trade-levelRmeans,not pooled stockPF or a shared-capital portfolio.2020-2026is slightly positive under the storedHEAVYcase,but the final2024-2026cohort is negative in bothcases. Full-history winners do not automatically imply favorable latest-period behavior. Individual stock and entry-year results remain available for every name.

## Sample and account warnings

- Full setup trade counts reach at most17CENTRAL/16HEAVY;no stock reaches20. The zero20-trade qualification count is a sample constraint,not proof all stocks lose.
- Only22of the159full-period survivors have10or more closed trades in bothcases. The rest have fewer than10in at least one case.
- In the latest2024-2026cohort,only three stocks have at least five closed trades in either case;none has10. Many favorable latestPFvalues come from one or two trades.
- Four of the159no-boundary survivors have a terminal open position in one or bothcases;the fully closed subset has155.
- Thirty-six additionalboth-profitable names have known held-boundary claims. They remain in profitable_both_but_boundary_flagged.csvand are not silently counted as complete outcomes.
- No-lossPFs,incomplete cohorts,entire history contained in a recent bucket,large single-winner dependence and unsettled outcomes are individually flagged.
- Recordedcurrentfees,slippage assumptions,modelcashdelays,raw-NSEexecution/Kitesignals,currentuniverse/currentindustryproxy,omitteddividends and sourceidentity/action/calendar uncertainties remain unchanged.
- These are inspected historical results with no new multiplicity correction,calibrated probability or freshOOSclaim. Prior5000-test corrections do not certify these later descriptive subsets.

## Files

- stock_robustness_summary.csv:500compact stock-wise comparisons,including losing,no-trade and excluded stocks.
- all_stock_robustness.csv:allfull/cohort/omission/sourceflags for500names.
- profitable_both_slippage.csv:159both-positive names with no known held-boundary claim;all small samples.
- profitable_both_but_boundary_flagged.csv:36both-positive but unresolved-account names.
- full_and_later_cohorts_profitable.csv:30full/both-later-positive names.
- full_and_latest_profitable.csv:95full/latest-positive names.
- all_descriptive_checks_positive.csv:11names meetingall retrospectivechecks,withperiod samplecounts.
- stock_entry_cohorts.csv:4000stock/scenario/cohortrows,with overlappinglatestdiagnosticmarked.
- stock_yearly.csv:27000stock/scenario/entry-yearrows,including no-trade years.
- slippage_entry_matching.csv:common/uniqueentries and changedoutcomes in the two savedcases.

## Remaining

No new strategy or feature milestone was introduced. One separate prospective-shadow research milestone remains INACTIVE;product0remaining,collection0/4remaining(0%bycount),not historical-data cleanliness. Rules and original results remain frozen. Further action would require a separately declared research decision; this report does not deploy a historical winner list.
