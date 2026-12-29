# RELIANCE fixed SMA bracket baseline — 21 December 2026

The first actual strategy experiment is complete. The predeclared central path earned **INR2,406.39**, net profit factor **1.09**, with **9.38%** maximum account drawdown. The heavy execution-cost model lost money. This is a diagnostic result; robustness and out-of-sample evidence are not established.

## Frozen configuration

- Trial: `RELIANCE_SMA20_50_25K_SL5_TP10_V2`; v1 remains unrun.
- Source-qualified window: **2 January 2007–31 December 2019**, 3,216 actual stored daily observations, 4,746 elapsed calendar days. This is not full history or since-inception coverage.
- True 20/50 SMA crossings on the forward unit-aware close index; 51 completed observations before the first possible decision; next observed opening fill.
- Initial cash INR1,00,000; **INR25,000 maximum entry notional**, whole shares, one long position. Fees are outside that cap but charged to cash. This interprets the user's cash instruction as an entry budget, not INR25,000 stock price.
- Quantity fixed before open from the adverse modeled prior-close quote; opening gap over budget rejects the entire entry without resizing or retrying.
- Static 5% stop and 10% target from modeled entry fill, with tick rounding; SMA cross-down may exit earlier. Stops/targets allowed from entry time under the user-confirmed immediate sellability hypothesis.
- Two 1:1 bonus actions rebase held quantity and bracket prices. Dividends excluded; no forced final liquidation; uninvested cash earns no interest.
- Twelve complete paths frozen before actual signals: three execution cost/slippage/cash-delay cases × stop-first/target-first × native/alternate 10 July 2017 LOW. Primary: `CENTRAL_STOP_FIRST_NATIVE`. No parameter search or post-outcome changes.

## Results

Returns and drawdowns use the full INR1 lakh model account. Profit factor uses net closed-trade P&L. Each row below represents four separately executed branch/LOW combinations, which happened to produce identical results within that execution model.

| Cost model | Trades | Win rate | Net P&L | Account return | ACT/365 CAGR | Net PF | Max drawdown | Modeled costs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| LIGHT | 34 | 41.18% | INR6,895.16 | 6.90% | 0.51% | 1.28 | 7.26% | INR6,016.09 |
| CENTRAL | 34 | 41.18% | INR2,406.39 | 2.41% | 0.18% | 1.09 | 9.38% | INR10,198.21 |
| HEAVY | 36 | 41.67% | INR-6,813.50 | -6.81% | -0.54% | 0.80 | 15.81% | INR19,652.30 |

Central result: 14 wins / 20 losses; **INR70.78 net expectancy per closed trade**. Ending equity **INR1,02,406.39**, no position or cash claim outstanding. Exposure at observed closes **17.07%**. Exits: 14 targets, 15 stops and 5 SMA exits. Worst trade net return **−6.93%**: gaps and modeled charges can exceed the nominal 5% stop. There were no same-day exits in this actual sample.

The exact independent indicator calculation found **40 buy crosses and 40 exit crosses**. Six light/central buy crosses and four heavy buy crosses were rejected for opening gaps exceeding the INR25,000 notional cap. Higher slippage also changes pre-open whole-share quantity and therefore which crosses are admitted; heavy/light results are not simply the same trades with different fee deductions.

No held position encountered a bar touching both brackets; no trade changed under the retained LOW alternative. This makes branch/LOW results identical here, without resolving the source conflict or proving those scenarios globally harmless.

## Execution uncertainty

| Model | Per-fill residual reserve | Adverse market slippage | Sale cash release delay |
|---|---:|---:|---:|
| LIGHT | 0.25% | 0.05% | 3 source-observed sessions |
| CENTRAL | 0.50% | 0.10% | 5 source-observed sessions |
| HEAVY | 1.00% | 0.25% | 10 source-observed sessions |

Additionally, each fill incurs a tax-equivalent reserve anchored to delivery STT reference rates: 0.125% before 1 July 2012, 0.10% thereafter. **These are declared cost stress assumptions, not verified historical Zerodha charges or certified intraday tax calculations, and not profit bounds.** Immediate sale of economic/bonus units, prior-volume capacity, historical publication timing and the observed-session credit clock remain conditional assumptions. Source calendar and historical-universe qualifications are unchanged.

## Validation

- 806 project tests passed before the run.
- Independent pre-run review: 870 synthetic checks, 17 receipt guard checks, 16 focused tests; separate oracle: 14,472 assertions.
- Actual independent replay: **197,585 checks** of fills, cash, spendable balances, pending proceeds, bonus inventory, every equity mark, and independently calculated entry crossings.
- Separate actual pricing/sizing/cost/metric/pin verification: **3,239 checks**.
- All receipt pins and the original v1 capsule preserved; no source prices changed.
- Fixed strategy and every scenario registered before actual outcomes. These checks verify implementation consistency; they do not demonstrate a statistical trading edge.

## All 12 declared paths

| Path | Trades | Net P&L | Net PF | Max drawdown |
|---|---:|---:|---:|---:|
| `LIGHT_STOP_FIRST_NATIVE` | 34 | INR6,895.16 | 1.28 | 7.26% |
| `LIGHT_STOP_FIRST_ALTERNATE` | 34 | INR6,895.16 | 1.28 | 7.26% |
| `LIGHT_TARGET_FIRST_NATIVE` | 34 | INR6,895.16 | 1.28 | 7.26% |
| `LIGHT_TARGET_FIRST_ALTERNATE` | 34 | INR6,895.16 | 1.28 | 7.26% |
| `CENTRAL_STOP_FIRST_NATIVE` | 34 | INR2,406.39 | 1.09 | 9.38% |
| `CENTRAL_STOP_FIRST_ALTERNATE` | 34 | INR2,406.39 | 1.09 | 9.38% |
| `CENTRAL_TARGET_FIRST_NATIVE` | 34 | INR2,406.39 | 1.09 | 9.38% |
| `CENTRAL_TARGET_FIRST_ALTERNATE` | 34 | INR2,406.39 | 1.09 | 9.38% |
| `HEAVY_STOP_FIRST_NATIVE` | 36 | INR-6,813.50 | 0.80 | 15.81% |
| `HEAVY_STOP_FIRST_ALTERNATE` | 36 | INR-6,813.50 | 0.80 | 15.81% |
| `HEAVY_TARGET_FIRST_NATIVE` | 36 | INR-6,813.50 | 0.80 | 15.81% |
| `HEAVY_TARGET_FIRST_ALTERNATE` | 36 | INR-6,813.50 | 0.80 | 15.81% |

## Artifacts and next step

- [Frozen preregistration](../outputs/baseline-brackets-20261220/trial_preregistration.json) and [v2 admission receipt](../outputs/baseline-brackets-20261220/trial_receipt.json).
- [All metrics CSV](../outputs/baseline-brackets-20261220/results/metrics.csv), [complete result JSON](../outputs/baseline-brackets-20261220/results/result.json), [central tradebook](../outputs/baseline-brackets-20261220/results/CENTRAL_STOP_FIRST_NATIVE_trades.csv) and [central equity history](../outputs/baseline-brackets-20261220/results/CENTRAL_STOP_FIRST_NATIVE_equity.csv).
- [Actual ledger verification](../outputs/baseline-brackets-20261220/actual_verification/checks.json) and [metric/pin verification](../outputs/baseline-brackets-20261220/actual_verification/metrics_checks.json).

The fixed pilot baseline milestone is completed. **Two pilot milestones remain:** (1) walk-forward/leakage validation; (2) robustness and final research reporting. Preserve this trial, declare any future variant first, and do not select parameters by optimizing these outcomes. Broader universe/full-history readiness remains open. **Collection: 0 of 4 scoped milestones remain (0% by milestone count); this is not a missing-history or remaining-effort percentage.**
