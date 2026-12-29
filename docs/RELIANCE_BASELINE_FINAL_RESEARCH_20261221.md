# RELIANCE fixed baseline — final pilot research report

Completed 21 December 2026. Trial: `RELIANCE_SMA20_50_25K_SL5_TP10_V2`.

## Research conclusion

**A robust trading edge has not been demonstrated.** Calculation, chronological replay and tested leakage checks passed. The small central profit is sensitive to costs, a few winners and the historical period. Retain this version as the diagnostic reference baseline; the evidence does not support promoting it to an established profitable strategy.

| Research question | Finding |
|---|---|
| Is the scoped account calculation internally consistent? | Passed the declared independent checks |
| Do tested future-data changes alter earlier decisions? | No, at tested boundaries |
| Is the result stable across cost assumptions and periods? | No robust profitability established |
| Do descriptive resampling ranges exclude losses / PF below 1? | No |
| Is there pristine out-of-sample evidence? | No; this historical window was already viewed |
| Is full historical information/execution certified? | REVIEW; original qualifications retained |

## Fixed experiment and original results

Source-qualified window: **2 January 2007–31 December 2019**, 3,216 observed daily bars. This is not full history or since-inception certification. True 20/50 SMA crossings, 51 completed-bar warm-up, next observed open. **₹25,000 maximum entry notional, ₹1 lakh total cash, static 5% stop and 10% target**, one long position and whole shares. User-confirmed immediate protective exit availability is a model hypothesis. Quantity is fixed from the adverse prior-close quote; over-budget opening gaps reject the entire entry. Bonus units/brackets adjust; cash dividends excluded; no forced final liquidation.

All 12 predeclared paths were retained: three execution scenarios × two intrabar orderings × two source LOW alternatives. No strategy parameter search, new execution variant or source-price changes occurred in this milestone.

| Execution model | Closed trades | Net P&L | Account return | Net PF | Max account drawdown |
|---|---:|---:|---:|---:|---:|
| LIGHT | 34 | ₹6,895.16 | 6.90% | 1.279 | 7.26% |
| CENTRAL | 34 | ₹2,406.39 | 2.41% | 1.088 | 9.38% |
| HEAVY | 36 | ₹-6,813.50 | -6.81% | 0.805 | 15.81% |

Each row represents four identical original branch/LOW outcomes in this sample. These are sensitivity paths, not independent strategy replications. LIGHT/CENTRAL/HEAVY jointly change reserve costs, slippage, pre-open whole-share sizing and cash timing; their differences cannot be attributed to fees alone. Costs remain conditional stress reserves, not certified historical Zerodha contract-note charges.

## Walk-forward replay and chronological stability

132 annual prefix replays across all 12 paths reproduced the original earlier economics. The 2009–2019 annual evaluation preserves the portfolio generated during 2007–2008, with no account resets or boundary liquidation. Its central starting equity was ₹1,02,154.13 including 19 carried shares. Central evaluation change: **₹252.26 (+0.247%)**, with 7 positive / 4 negative years. This is chronological replay, not pristine OOS.

The predeclared broader calendar partitions also show uneven performance. Figures are MTM changes in the continuous account, including carried positions.

| Execution model | 2007–2010 | 2011–2014 | 2015–2019 |
|---|---:|---:|---:|
| LIGHT | ₹6,952.69 | ₹-1,254.04 | ₹1,196.51 |
| CENTRAL | ₹5,544.10 | ₹-2,591.69 | ₹-546.02 |
| HEAVY | ₹2,656.04 | ₹-5,284.53 | ₹-4,185.01 |

## Profit concentration

| Central arithmetic diagnostic | Remaining net P&L |
|---|---:|
| Original full sample | ₹2,406.39 |
| Subtract best 1 net trade | ₹228.49 |
| Subtract best 3 net trades | ₹-4,096.23 |
| Subtract best 5 net trades | ₹-8,411.39 |
| Subtract best MTM year (2009) | ₹-1,435.82 |

These are ex-post fragility calculations, not executable strategies or account replays. Skipping a trade could change later position, cash and signals; those interactions are not simulated here.

## Additional cost sensitivity

Central frozen fill turnover: **₹16,72,073**. Additional zero-net cost headroom is approximately **14.39 basis points per fill**, beyond the already modeled costs, holding every saved fill unchanged.

| Extra notional charge on each buy and sell fill | Central net P&L |
|---|---:|
| 5 bps | ₹1,570.35 |
| 10 bps | ₹734.32 |
| 25 bps | ₹-1,773.79 |

These figures deduct a proportional charge from saved fill turnover without per-fill cent rounding. They do not rerun affordability, sizing, triggers, slippage or cash timing; they are sensitivity arithmetic, not broker fee quotations or full execution variants.

## Resampling uncertainty

The frozen diagnostic used **60 sets / 600,000 replicates**: all 12 paths, 10,000 replicates per path/block combination. Circular trade blocks of 1, 3 and 5 resample the original chronological net closed-trade P&Ls; annual MTM blocks of 1 and 2 resample 11 annual P&Ls for 2009–2019. All lengths were declared before these diagnostics, and none was selected for favorable results.

### Central closed-trade resampling

| Trade block length | P&L 2.5th percentile | P&L 97.5th percentile | Net PF 2.5th–97.5th percentile |
|---|---:|---:|---:|
| 1 | ₹-16,873.20 | ₹22,468.65 | 0.522–2.184 |
| 3 | ₹-14,968.62 | ₹19,755.47 | 0.557–1.960 |
| 5 | ₹-13,948.12 | ₹19,272.77 | 0.582–1.926 |

### Central annual MTM resampling

| Annual block length | P&L 2.5th percentile | P&L 97.5th percentile |
|---|---:|---:|
| 1 | ₹-19,847.56 | ₹17,442.16 |
| 2 | ₹-16,901.24 | ₹17,250.50 |

Every tested central range includes losses and gains; every trade PF range includes values below and above 1. **These are descriptive conditional resampling ranges, not calibrated confidence intervals, p-values, forecasts or probabilities of future profit.** Only 34 central closed trades and 11 annual observations underlie them. Resampling does not generate new independent evidence or rerun a feasible model account. Stationarity/effective dependence are unestablished; circular wrapping joins the sample end to its beginning. Small per-path bootstrap differences for identical original inputs arise from deterministic seed differences, not economic differences.

The implementation draws uniform starting positions, joins fixed-length circular blocks and truncates to the original sample size. This construction is described in [Romano and Wolf, Bootstrap B.3](https://www.ssc.wisc.edu/~bhansen/718/RomanoWolf2005.pdf). Its stationary-data context is documented in the [original Politis–Romano report catalog](https://statistics.stanford.edu/technical-reports/circular-block-resampling-procedure-stationary-data). Those references do not certify the assumptions or coverage of this small trading sample.

## Remaining evidence limits

- Historical publication/revision timing, retrospective stock/window selection and exhaustive calendars remain qualified. Archive capture dates do not prove availability at each historical decision time.
- Immediate stock/bonus-unit sellability, ticks, lagged-volume capacity, modeled tax-equivalent/residual reserves and observed-session cash-release delays remain conditional hypotheses.
- The 10 July 2017 LOW disagreement is retained. No held both-touch brackets or affected LOW trade occurred here; equal branch/LOW outcomes do not establish universal insensitivity.
- Cash dividends and reinvestment are excluded; these are not total-return investor results. Full-universe or since-inception study admission is not implied.
- This project’s frozen pilot retains v1 unrun and v2 as its actual baseline. It does not claim to account for every earlier strategy search in the separate Workspace project.
- Any next variant must receive its own trial record before results. Reusing these outcomes to improve a rule cannot create an untouched holdout. Any future predictive/OOS claim requires separately qualified, locked data or prospectively recorded observations.

## Validation and deliverables

Robustness packets: **276 uncertainty checks** and **166 stability checks** passed; independent review: **343 checks**. Serial integration performed **223 additional artifact/arithmetic checks**. All **806 project tests** pass. Check counts describe implementation consistency, not independent observations or statistical evidence of edge.

| Evidence | Location |
|---|---|
| Original baseline, tradebooks and equity | [Baseline report](BASELINE_BRACKETS_V2_RESULTS_20261221.md) |
| Annual prefix and leakage validation | [Walk-forward report](WALKFORWARD_LEAKAGE_20261221.md) |
| All 12 robustness path statistics | [Stability CSV](../outputs/robustness-final-20261221/stability/summary.csv) |
| All block/path resampling statistics | [Uncertainty CSV](../outputs/robustness-final-20261221/uncertainty/all_paths.csv) |
| Independent final audit | [Review results](../outputs/robustness-final-20261221/review/checks.json) |
| Frozen robustness plan | [Policy](../outputs/robustness-final-20261221/policy.json) |
| Consolidated conclusion and hashes | [Summary](../outputs/robustness-final-20261221/summary.json) |

## Milestone status

**0 scoped pilot milestones remain.** The fixed Reliance pilot’s baseline, chronological/leakage checks and robustness/final reporting are complete under the declared conditional input scope. Completion records the research finding; it does not certify a trading edge or complete broader-universe/full-history readiness. Those broader evidence gaps remain open and have no defensible remaining-effort percentage.

**Scoped collection: 0 of 4 milestones remain (0% by milestone count)**. This denominator is the accepted collection scope, not the fraction of all historical prices missing.
