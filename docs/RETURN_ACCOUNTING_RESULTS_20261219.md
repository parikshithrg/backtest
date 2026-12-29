# Return accounting and annualization — 19 December 2026

The source-bounded RELIANCE daily CLOSE window now has a verified retrospective gross share-value reference calculation. It is a mechanical accounting diagnostic, excluding cash distributions and trading costs. No strategy, signal, order, fill or walk-forward experiment was run.

| Measure | Result |
|---|---:|
| Actual window | 2 January 2007–31 December 2019 |
| Native CLOSE observations / consecutive pairs | 3,216 / 3,215 |
| Actual elapsed calendar days | 4,746 |
| Eligible-unit reference at last CLOSE | 4 per initial unit |
| Exact gross share-value factor | 60562 / 12809 |
| Exact cumulative price/share-value return | 47753 / 12809 |
| Cumulative return, displayed | **372.808181747209%** |
| Annualized growth, ACT/365 Fixed | **12.690656661633%** |

The final eligible-unit share value is four times the final raw CLOSE. Both documented bonuses are applied on their ex-dates. The product of all 3,215 exact pair factors equals the endpoint calculation exactly; no floating-point tolerance is used for this equality. Raw prices and original dates are unchanged.

## Declared conventions

The [policy](RETURN_ACCOUNTING_POLICY_20261219.md) was recorded before applying accounting. Pair returns use exact rational arithmetic: `right raw CLOSE × eligible-unit multiplier / left raw CLOSE − 1`. Compound by multiplying gross factors, never by adding simple returns. Preserve every observed pair, including multi-day gaps and weekend observations.

Annualized growth uses `gross_factor ** (365 / elapsed_calendar_days) − 1`, explicitly labelled ACT/365 Fixed. Leap dates count in actual elapsed days; the denominator is fixed365, not ACT/ACT. This project convention does not require a certified full exchange calendar. No252-session assumption or annualized volatility is introduced.

Exact fractions are authoritative. Fractional-power CAGR uses deterministic Decimal precision60, ROUND_HALF_EVEN, fixed exponent bounds and traps; the saved decimal result has18places. Independent80-digit arithmetic agrees at that display precision. Final review strengthened the full numeric context to prevent caller precision, traps or exponent settings from changing calculation behavior. The earlier packet remains preserved under combined/coordinator; final artifacts are combined_v2/coordinator_v2.

The arithmetic API checks internal consistency. Authentication is performed by the integration layer, which verifies the prior external release seal, candidate bytes, source/metadata bindings and code hashes before calling it. A coherent invented input object is not authenticated market evidence.

## Parallel checks and preservation

- **709 project tests pass**, including20 new accounting tests with nine independent synthetic known answers: flat, gain/loss recovery, bonus, reverse split, compound unit events, irregular dates, leap year, loss and mixed returns. Invalid price/unit/date/event/clock/pair and prepared-input cases are refused.
- Independent synthetic oracle: **52 checks passed**. Independent actual calculation: **16 checks passed**, comparing every pair and unit basis, exact chaining, endpoint growth and80-digit CAGR; deterministic replay passed.
- Independent convention/integration review: **15 checks passed**, including hostile Decimal caller settings and explicit source-authentication boundaries.
- Root verification confirms byte-identical calculation replay, all3,215 CSV records, final code/input hashes and retained parent-release bindings.
- Bounded parallel integration rehashed all **3,236 native source bodies** and preserved the original frozen database, prior inputs, known issue registry and old availability ledgers. Warehouse counts remain **4,834,412 observation source versions /18,361 sources**. No database writes or price revisions occurred.

These checks establish arithmetic and provenance behavior; they do not establish profitable trading.

## Limits retained

Cash dividends and reinvestment are excluded, so this is **not total return**. Fees, taxes, slippage, execution, external flows and actual bonus credit/sellability are not modelled. It is a gross eligible-unit price/share-value reference, not actual investor or net strategy performance. Annual continuity/claim coverage remains source-bounded, not absolute proof that undisclosed events cannot exist.

The27November2008 calendar-authority question remains explicit; complete exchange-session certification is still REVIEW. The10July2017 LOW-source conflict remains globally unresolved, while this calculation uses verified CLOSE only. The1,107 native blank ISINs remain blank. Historical causal information and sample-selection certification are unchanged.

## Artifacts

- [Final return series and exact fractions](../outputs/return-accounting-20261219/combined_v2/returns.json)
- [Summary](../outputs/return-accounting-20261219/combined_v2/summary.json)
- [Pair returns CSV](../outputs/return-accounting-20261219/combined_v2/pair_returns.csv)
- [Final verification](../outputs/return-accounting-20261219/final_verification.json)
- [Independent actual oracle](../outputs/return-accounting-20261219/oracle/actual_report.json)
- [Final convention review](../outputs/return-accounting-20261219/convention_review/final_review.json)
- [Extended registry](../outputs/return-accounting-20261219/input_registry.json)
- [Next requirements](../outputs/return-accounting-20261219/next_review_queue.json)

## Next and remaining

Next prepare the **causal analytical-price and information-availability contract**: specify which verified prices, unit events and transforms a signal may use at each timestamp, including warm-up and sample selection. Reuse this accounting dependency. Actual strategy simulation still needs its applicable execution/fill/cost contract. A total-return profile needs cash-distribution accounting; it does not prevent this explicitly cash-excluded reference calculation.

**Four research milestones remain:** historical data readiness/economic-window release(active), fixed baseline strategy, walk-forward/leakage validation, robustness/reporting. This bounded one-stock accounting result does not complete whole-universe/full-history readiness.

**Collection remaining:0 of4scoped milestones,0%by milestone count.** Missing historical data and remaining effort are not quantified by that percentage.
