# Robustness, stock selection stability and shared capital — 22 December 2026

## Actual outcome

The unchanged SMA20/50, ₹25,000 entry budget, 5% stop and 10% target were evaluated using saved stock-level trade paths and a new true shared-cash simulator. No parameter search or favorable outcome deletion was performed. The historical PF screen has not demonstrated a stable, deployable positive edge.

## Stock-wise robustness

All500labels remain represented (497ordinary stocks and3excludedtrusts), giving1,000stock/arm rows and11,000annual selection rows. Individual-stock PF includes modeled charges; no universe-pooled PF is used to identify stocks.

| Frozen filtered research screen | Stocks |
|---|---:|
| Full-history PF >1 and at least20closed trades | 49 |
| Also PF >1 across all6nativecost/intrabar paths | 15 |
| PF >1 in both later periods (2016–19 and2020–26) | 9 |
| PF >1 and at least20trades in EACH later period | 0 |

These flags are separate diagnostics, not a post-hoc optimized trading rule. The complete stock-wise table contains all periods, costs, intervals, sample counts and actual shared-capital admission status.

| Stock | Central PF / trades | Heavy PF | 2016–19 PF / trades | 2020–26 PF / trades |
|---|---:|---:|---:|---:|
| JINDALSTEL | 2.29 / 25 | 1.52 | 2.11 / 4 | 1.94 / 11 |
| PNB | 2.19 / 25 | 1.58 | 4.70 / 4 | 58.18 / 3 |
| ASIANPAINT | 1.68 / 33 | 1.03 | 2.26 / 9 | 1.04 / 10 |
| COFORGE | 1.66 / 31 | 1.05 | 7.16 / 6 | 0.55 / 13 |
| BOSCHLTD | 1.64 / 25 | 0.92 | 0.64 / 7 | 1.09 / 8 |
| SHREECEM | 1.63 / 22 | 1.20 | 0.78 / 8 | 2.73 / 3 |
| UNITDSPR | 1.60 / 38 | 1.06 | 0.51 / 11 | 5.54 / 10 |
| OIL | 1.58 / 23 | 1.38 | 0.33 / 6 | 4.16 / 8 |
| TITAN | 1.53 / 27 | 1.05 | 0.81 / 3 | 1.20 / 15 |
| BAJAJFINSV | 1.49 / 25 | 0.97 | 1.55 / 8 | 0.98 / 13 |

Cost-robust research names: ASIANPAINT, BANKINDIA, COFORGE, CUMMINSIND, HAVELLS, HINDZINC, INFY, JINDALSAW, JINDALSTEL, OIL, PNB, SHREECEM, TATACOMM, TITAN, UNITDSPR. These use already-viewed full history and are candidates for prospective investigation, not a demonstrated historical selection policy.

## Dependence-aware descriptive uncertainty

A fixed500calendar-year cluster resamples per stock/arm keeps trades from each sampled exit year together and includes observed zero-trade years. It reports undefined/no-loss resamples separately. Three filtered full-history candidates have pointwise lowerPF quantiles above1: ASIANPAINT, JINDALSTEL andPNB. These are descriptive marginal intervals conditional on observed data; they do not adjust for selecting among500stocks, all cross-stock dependence, or multi-year persistence. They are not simultaneous confidence guarantees or proof of future edge. Small trade samples and source jumps remain material.

## Stock-selection stability

Annual screens use expanding trades entered and exited BEFOREJanuary1, with PF>1 and at least20closedtrades. Later-year results never determine the earlier selected list. This diagnostic does not reset or re-optimize the fixed strategy.

| Year | Regime stocks selected from earlier history | Added / removed | Selected with same-year closed trades | Same-year PF >1 |
|---|---:|---:|---:|---:|
| 2016 | 7 | 7 / 0 | 4 | 2 |
| 2017 | 11 | 4 / 0 | 11 | 7 |
| 2018 | 14 | 4 / 1 | 14 | 5 |
| 2019 | 18 | 9 / 5 | 18 | 8 |
| 2020 | 25 | 10 / 3 | 20 | 12 |
| 2021 | 25 | 3 / 3 | 22 | 16 |
| 2022 | 34 | 10 / 1 | 27 | 7 |
| 2023 | 34 | 6 / 6 | 28 | 19 |
| 2024 | 44 | 12 / 2 | 39 | 21 |
| 2025 | 51 | 12 / 5 | 46 | 22 |
| 2026 | 52 | 5 / 4 | 30 | 7 |

In2026the screen selects52stocks;30have closed trades during the available year and only7ofthose have PF>1. The other22selectedstocks have no closed trades and are not called profitable. Annual PF often rests on very few trades; see the exact stock/year counts. Membership persistence alone does not imply profit persistence.

## Shared capital: actual portfolio ledger

Evaluation2016-01-01..2026-11-30, initiallyflat, ₹1,00,000TOTALcash, ₹25,000perentry and at most4economicpositions. Fees are paid from the same cash outside entry notional, so4entries are not always affordable. No leverage, fresh episode cash or forced final liquidation. Prior indicators use available pre2016warm-up.

The control admits its20stocks selected using2000–2015PF only; the regime arm admits its7earlier-selectedstocks. These are **different end-to-end selection policies**, so portfolio differences combine regime gating, selection and capital competition; they do not isolate one causal regime benefit. The49full-history retrospective candidates are NOT used to choose the2016portfolio.

All36combinations run in parallel:2policies×3costcases×2intrabarbranches×3fixedpriorities. Primary competing-entry priority is earlier-developmentPFdescending; alphabetical and reversealphabetical orders are frozen sensitivities. Global opening exits precede opening entries; intraday exits cannot finance an earlier open. Skipped BUY crosses need a new cross before retry.

| Primary CENTRAL/STOP_FIRST, earlier-PF priority | Control policy | Regime policy |
|---|---:|---:|
| Earlier-selected stocks | 20 | 7 |
| Closed trades | 251 | 120 |
| Final model account value (₹) | 67747.83 | 73138.75 |
| Change from ₹1lakh (₹) | -32252.17 | -26861.25 |
| Maximum model drawdown (%) | 40.65 | 34.33 |
| Capital/slot rejections | 243 | 21 |
| Open positions at end | 1 | 2 |
| Frozen-claim reference (₹) | 0.00 | 0.00 |

No claims happened to freeze in any of these36realized paths. The engine nevertheless locks any held position at an unsupported source boundary at its last valid mark, consuming cash exposure and a slot. Such a reference mark would be unresolved, not current economic value or a proven loss bound. Open positions remain marked without final-sale charges.

## Actual regime stock results under shared capital

These are only accepted trades in the primary shared account, not the independent-account PFs used for the earlier full-history screen.

| Stock | Closed trades | Actual shared-account stock PF | Closed netP&L (₹) |
|---|---:|---:|---:|
| SUNPHARMA | 18 | 1.42 | 5796.43 |
| INFY | 18 | 1.31 | 4009.88 |
| HINDUNILVR | 16 | 0.73 | -3371.46 |
| SBIN | 13 | 0.73 | -3422.42 |
| M&M | 17 | 0.52 | -8008.97 |
| BPCL | 14 | 0.39 | -10142.05 |
| TCS | 24 | 0.39 | -13867.54 |

Stock closedP&L does not include unrealized ending positions; final portfolio value does. All20control stocks and allcost/priority paths are saved in shared/shared_stock_metrics.csv. A stock absent from a selected portfolio is labeled NOT_SELECTED, not assigned a fictional zeroPF.

## Cost, ambiguity and entry-order sensitivity

| Policy | Cost | Final model value range across branches and priorities (₹) |
|---|---|---:|
| control | LIGHT | 87940.32 – 91768.59 |
| control | CENTRAL | 65892.68 – 68294.51 |
| control | HEAVY | 22664.22 – 30434.45 |
| filtered | LIGHT | 88335.90 – 88335.90 |
| filtered | CENTRAL | 73138.75 – 73138.75 |
| filtered | HEAVY | 48373.31 – 49380.12 |

Everydeclaredportfolio path ends below its initial₹1lakh under these assumptions. No favorable ordering, cost case or intrabar branch was selected as the strategy.

## Data limitations and verification

- Current membership applied historically remains survivorship-biased. Prices cover available observations, not certified complete listing histories. Corporate-action completeness/timing, blankISINs, cash-dividend and noncash-claim exclusions remain unresolved. Existing source-shock/large-trade markers are retained.
- Index inputs end2026-11-20; stocks end2026-11-30. UNKNOWN blocks new entries; no index values are filled. Historical publication timing and prior-stock-session staleness remain uncertain.
- Independent-stock robustness uses separated episodes. Shared capital never resets cash at those boundaries; unsupported holdings would remain locked claims. This difference is deliberate and disclosed.
- Slippage, prior-volume capacity, immediate sellability and costs are model hypotheses. Shared cash credit uses the same3/5/10observed-stock-session delay across concatenated retained episode dates, not verified historical settlement. A5%stop is not a hard realized-loss cap.
- The20trade threshold is a practical frozen screen, not proof of statistical adequacy. Year-cluster resampling does not solve economic source errors or post-selection/multiple-testing bias. No freshOOS, market-impact capacity, live fills, or forward edge is established.
- Historical data and prior results were already inspected. All hypotheses/configuration were frozen before these new outcomes; no parameters were tuned in this run.

899projecttests passed. Independent reviews reconcile stock/period/PF statistics, annual selection timestamps and cluster draws, plus all shared account paths. Original baseline/strict admission artifacts remain intact; all code/data pins are checked before and after execution.

## Remaining milestone

Historical research milestone4is complete as an exploratory study, with a negative/unstable result rather than a deployment approval. **One milestone remains: preregistered prospective observation**. The2027–2028reservation is still inactive; it must be configured before observation starts and cannot turn previously viewed historical data into unseen evidence. No real-money orders are authorized. Scoped collection0/4remaining(0%by milestone count), not a claim of complete history.
