# Where the unchanged delivery setup is failing

Read-only analysis of the frozen delivery-leadership-v1 results. No strategy, risk, cost, gate or exit changed. No engine rerun, new data pull, website feature, strategy search or prospective activation. All500stocks retained; primary NATIVE path only.

## Main finding

The setup has a small positive average price result after modeled fills but before recorded charges. The CENTRAL charge reserve is larger than this gross edge. Separately, frequent early stop-outs and weak later cohorts show inadequate price discrimination; costs are not the only weakness. Stock-level evidence is very sparse, so no high-probability stock recommendation is established.

| CENTRAL closed-trade diagnostic | Leadership setup | Matched reference |
|---|---:|---:|
| Closed trades | 2720 | 4437 |
| Mean gross R, after modeled fills/before recorded charges | 0.091 | 0.120 |
| Mean recorded charges in R | 0.242 | 0.242 |
| Mean net R | -0.151 | -0.123 |
| Net winners | 36.91% | 37.14% |
| Open / unresolved entry outcomes | 9 / 104 | 12 / 169 |

These means are descriptive averages over saved closed trades, not pooled PF or investable portfolio returns. Each stock remains a separate modeled episode account. Censoring and correlated entries prevent treating these frequencies as calibrated probabilities.

## 1. Charges erase a weak gross edge

CENTRAL includes a residual reserve of0.5%of notional on each fill, a tax-equivalent reserve of0.1%or0.125%depending on the model date, and0.1%modeled buy/sell price slippage with rounding. These are frozen exploratory assumptions, not audited Zerodha bills or certified historical charges. HEAVY is an execution/cost stress, not fee-only sensitivity.

For the leadership book: mean gross 0.091R minus recorded charges 0.242R = mean net -0.151R. Only 27 of 1716 net losses were positive gross trades turned negative by charges. Charges also reduce every winner and deepen every price loss; this explains why the aggregate effect is large despite few sign flips.

The quote-to-fill shortfall is separate from these recorded charges and includes rounding, modeled slippage and foregone opening-gap improvement under target-limit rules. It must not all be labeled observed market slippage. Gross results already include this fill treatment. Positive gross expectancy does not certify a real executable edge; historical dividends, market impact, source and continuity assumptions remain unresolved.

## 2. Failure frequently occurs soon after entry

859 of 1638 stop exits (52.4%) occur within five observed-session intervals. There are 1716 net losing trades. Duration0-5 accounts for879losses, about51.2%of all net losses.

| Realized holding intervals | Closed trades | Net losers | Mean gross R | Mean net R |
|---|---:|---:|---:|---:|
| 0-5 | 1194 | 879 | -0.226 | -0.466 |
| 21+ | 417 | 222 | 0.412 | 0.169 |
| 6-20 | 1109 | 615 | 0.311 | 0.068 |

Holding duration is known only after entry. The profitable longer-held groups are survivor-selected; this is not an admissible entry filter or evidence that simply forcing a longer hold would improve results.

| Exit type | Closed trades | Mean gross R | Mean net R |
|---|---:|---:|---:|
| SMA_sticky_exit | 111 | -0.144 | -0.384 |
| intraday_stop | 1456 | -1.021 | -1.256 |
| intraday_target_limit | 904 | 2.006 | 1.752 |
| opening_gap_stop | 105 | -1.325 | -1.558 |
| opening_gap_target_limit | 67 | 2.006 | 1.753 |
| pending_stop_market | 77 | -0.753 | -0.991 |

## 3. The stock-leadership gate has not added consistent discrimination

All 2833 CENTRAL setup entries match the reference book on symbol,episode and entry session, with identical exits and netPnL. No CENTRAL setup entry lacks a reference match. In this run, the difference therefore reflects which reference entries the leadership gate retained, not different execution of those common entries. This remains an observational historical comparison, not causal or forward evidence.

| Reference entry classification | Closed trades | Target exits | Stop exits | Trend exits | Mean gross R | Mean net R |
|---|---:|---:|---:|---:|---:|---:|
| LEADER | 2720 | 971 | 1638 | 111 | 0.091 | -0.151 |
| NONLEADER | 1717 | 592 | 855 | 270 | 0.165 | -0.078 |

Leader entries have a60.2%stop-exit share versus49.8%for non-leaders, and far fewer smaller trend exits. Their target share is slightly higher, illustrating why target-hit rate alone is a poor objective. Trade-weighted mean netR is worse for leaders. However, across comparable individual stocks, results are mixed:
- 395 stocks have closed reference trades in both entry groups; leadership is better in 202 and worse in 193.
- Median within-stock mean-R difference is 0.012R, a small descriptive value with sparse unequal samples.
- No pooled PF, statistical significance or universal stock-level inferiority is inferred.

## 4. Later-period weakness persists

Cohorts are assigned by entry date. Exits are followed through the frozen24December2026dataset even when they cross a cohort boundary. Open/unresolved entries stay attached to their entry cohort. This differs from the earlier within-bucket report, which required both entry and exit inside each bucket. No history is treated as fresh OOS.

| Entry cohort | Closed trades | Mean gross R | Mean charge R | Mean net R | Open / unresolved |
|---|---:|---:|---:|---:|---:|
| EARLY_2000_2015 | 481 | 0.216 | 0.247 | -0.032 | 0 / 73 |
| LATER_2016_2019 | 528 | -0.028 | 0.240 | -0.268 | 0 / 31 |
| RECENT_2020_2026 | 1711 | 0.093 | 0.241 | -0.148 | 9 / 0 |

The2016-2019entry cohort is negative even before recorded charges. The2020-2026cohort has a small positive gross mean but remains net negative; it has nine open entries and no known held-boundary claim in this saved CENTRAL book. Thus old unresolved claims alone do not explain the recent closed-trade weakness. Zero known claims does not certify clean source data. The early cohort retains73unresolved outcomes, so its closed result is not a complete economic return.

| Entry year | Closed trades | Mean gross R | Mean net R | Open |
|---|---:|---:|---:|---:|
| 2020 | 140 | 0.362 | 0.119 | 0 |
| 2021 | 206 | 0.411 | 0.168 | 0 |
| 2022 | 247 | -0.403 | -0.641 | 0 |
| 2023 | 315 | 0.598 | 0.355 | 0 |
| 2024 | 391 | 0.086 | -0.155 | 0 |
| 2025 | 275 | 0.020 | -0.221 | 0 |
| 2026 | 137 | -0.764 | -0.999 | 9 |

Positive and negative years alternate. A bullish entry-time Nifty/SMA200 condition and positive peer return have not isolated uniformly favorable cohorts.2026is incomplete and has less follow-through with nine open positions; fast-closing losses and still-open positions can bias comparisons. No new market or exit filter is being proposed from these observed years.

## 5. Stock-wise findings and the sample problem

The maximum is only 17 closed setup trades for any stock. No stock reaches20. Therefore the earlier zero PF>1/min20 result is partly a sample-availability constraint, not proof that all500stocks lose. 457 stocks have closed setup trades; 454 have recent closed trades, and 304 of those have fewer than five recent trades. High PF or no-loss outcomes on a few trades cannot support calibrated per-stock probabilities.

| Stock | Full closed PF / n | 2020-2026 entry-cohort PF / n | Recent mean net R | Full unresolved entries |
|---|---:|---:|---:|---:|
| RELIANCE | 0.00 / 4 | 0.00 / 3 | -1.253 | 0 |
| HDFCBANK | 0.59 / 9 | 0.54 / 6 | -0.309 | 2 |
| INFY | 0.69 / 6 | 0.00 / 2 | -1.253 | 2 |
| TCS | 0.90 / 11 | 0.60 / 4 | -0.298 | 1 |
| ICICIBANK | 0.24 / 7 | 0.71 / 3 | -0.264 | 1 |
| ABB | 2.38 / 11 | No losses / 3 | 1.748 | 0 |
| LT | 1.02 / 8 | 1.35 / 7 | 0.160 | 0 |
| HINDUNILVR | 1.58 / 12 | 0.44 / 5 | -0.461 | 0 |

ABBhas three recent winners and no closed loss; this is not an infinite edge. HINDUNILVRshows why full-history positive PF can coexist with recent weakness. Rows with unresolved entries show closed-trade descriptions only, not complete account outcomes. PF uses rupee gains/losses; meanR normalizes each trade by its own initial stop risk, so unequal risk sizes can make their signs differ. All500stocks, including no-trade and excluded names, are in stock_findings.csv. Examples are diagnostic, not a watchlist.

## 6. Execution and economic evidence limits

The frozen setup qualified4720CENTRALopportunities. Funnel counts: {'OPENING_GAP_ALLOCATION_CAP': 1170, 'ENTRY_PRIOR_VOLUME_PROXY_CAP': 692, 'FILLED': 2833, 'ALLOCATION_BELOW_ONE_SHARE': 24, 'EXIT_PRIOR_VOLUME_PROXY_CAP': 1}. Only2833filled;1170were rejected by the strict opening-notional budget and692by the prior-volume proxy. The single EXIT_PRIOR_VOLUME_PROXY_CAP is an exit-blockage decision while an earlier position was still held, not another entry-fee rejection. Unfilled opportunities have no assumed tradePnL, and we do not claim rejected entries would have won.

Among losing trades with at least one complete pre-exit bar, 410 of 1611 reached at least+1Rgross on those bars. Exit-day high/low is excluded because its ordering relative to the exit is unknown; same-day exits have missing excursions, not zero. These mark excursions are not executable trailing-stop returns or grounds to optimize a new exit.

Predeclared distance-to-SMA50 and leadership-margin bands are in failure_breakdown.csv. Distance results are not monotonic, so the analysis does not establish a general overextension/late-entry explanation. Larger-than10pp leadership margins are weak in this sample, but no threshold was changed. All bands, including favorable-looking ones, remain descriptive post-outcome slices.

## What to conclude and what stays unchanged

The price edge is too small and unstable to survive the recorded charge model; early stop-outs are common; stock leadership has mixed stock-wise benefit and weak trade-weighted results; individual stocks have insufficient samples for robust probability estimates. The next focused decision is to verify whether the existing conservative cost assumptions match the intended real delivery execution, using actual fee/fill evidence. No cost or strategy is changed by this analysis. Even removing recorded charges would not resolve the negative2016-2019gross cohort or the sample problem.

Do not add filters, change targets/stops or pick favorable historical gap/holding-period bands from this report. First retain these diagnoses as hypotheses and evidence limits. No frontend feature, raw source, old result, signal or economic engine was altered.

## Files and verification

- stock_findings.csv:500symbol-ordered findings with full/later results, costs and source flags.
- stock_entry_cohorts.csv:all stock/book/cost entry-cohort rows; censored entries retained.
- stock_yearly_setup_central.csv and yearly_summary.csv:year-by-year evidence.
- losing_trades_setup_central.csv:all1716net losing CENTRAL setup trades.
- trade_diagnostics.csv:all14882native filled entries, including592open/unresolved across fourbooks/costs.
- failure_breakdown.csv:all predeclared descriptive slices; not entry-filter recommendations.
- execution_funnel.csv:all eligible signal dispositions.
- reference_leadership_split.csv and stock_reference_pairwise.csv:matched-process diagnostics.
- open_unresolved_entries.csv:all censored entries, never assigned a fabricated finalPnL.

Six known-answer diagnostic tests passed, including entry-cohort handling, integer bonus units and exclusion of exit-day extrema. All original500source result files and four policy/report artifacts remain hash-identical; every raw source packet hash was checked before use. Worker assertions reconcile stock counts, netPnL and unresolved counts to original results and every common-entry outcome. No second backtest or calibrated inference is claimed.

One separate prospective-shadow research milestone remains inactive. Product milestones0remaining;collection0/4remaining(0%by milestone count),not historical-data cleanliness. No live orders or prospective activation.
