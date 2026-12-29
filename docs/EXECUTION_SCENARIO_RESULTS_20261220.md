# Execution integration and uncertainty scenarios — 20 December 2026

Package2 is complete for **conditional model input preparation**. The three fixed scenario sets are bound to the frozen RELIANCE2007–2019 native inputs and source-qualified reference terms. No historical orders, fills, strategy signals or strategy profits were generated. Strict historical execution remains uncertified.

**One prerequisite package remains before the first strategy backtest:** the independent admission audit and frozen baseline input contract. Admission is conditional on that audit; completing this package does not authorize a strategy run.

## Frozen model scope

The initial model is one long-only stock with whole-share next-open market entries/exits. No shorts, leverage, pyramiding, partial exits, same-day exits or brackets. Raw OPEN/CLOSE supply model execution quotes/marks; the forward analytical index remains a separate signal-input basis. The2017LOW conflict is retained, and its date is not dropped. It is outside this model's declared required fields, not resolved globally.

| Fixed scenario | Residual unknown-charge reserve per fill | Adverse proportional slippage per side | Purchase stock, bonus units and sale-cash credit delay |
|---|---:|---:|---:|
| LIGHT |0.25%of modeled fill notional|0.05%|3source-observed sessions|
| CENTRAL |0.50%|0.10%|5source-observed sessions|
| HEAVY |1.00%|0.25%|10source-observed sessions|

The [policy](EXECUTION_SCENARIO_POLICY_20261220.md) was fixed before any strategy outcomes. CENTRAL is a declared reference scenario, not a best estimate chosen from returns. All scenarios must be retained and reported; no selection by profitability. These are joint stress examples, not a full factorial uncertainty analysis, calibrated probabilities or proven global P&L bounds. Changing cost/cash constraints may change which trades fill, so whole-strategy P&L need not be monotone.

Unknown historical fees remain named inside the model reserve. Known delivery-STT and applicable retail-delivery brokerage references stay separately identified. Pre-December2015brokerage is not recorded as known zero. Adding a reserve does not certify total historical charges or prove it covers every unknown. Per-fill HALF_UP cents is an explicit rounding hypothesis, not historical contract-note aggregation. The assumed0.05tick is likewise a model term, not a verified historical tick schedule. Slippage changes fill prices and is not deducted again as a fee.

## Capacity, stock and cash discipline

The pre-open quantity proxy uses only **0.1%of the previous observed session's traded quantity**, assumed to represent shares. The order is refused rather than resized above that proxy. The execution day's final volume is never consulted to permit an opening fill. This does not establish actual opening liquidity, bid/ask, queue priority or volume-unit authority.

Purchases create pending stock lots. Sale proceeds increase economic cash but remain unspendable until their explicit model credit ordinal. Dates are source-observed ordinals under a conditional clock, not clearing working days and not sourced T+2 release dates. Credits beyond the frozen horizon remain pending with no invented future date. Pending cash cannot fund orders; pending stock cannot be sold.

Both documented1:1bonuses have their own modeled credit plans in every scenario. For the synthetic ledger, entitlement uses a declared trade-date economic-ownership hypothesis, including economically owned but pending purchase stock. This is not legal eligibility or actual credit proof. Added units are separate pending bonus lots, independent of the original purchase lots. Economic marks include eligible pending units; whole-position exits wait until every economic unit is credited. No same-session re-entry follows an exit. Cash dividends remain excluded under the earlier price/share-value scope.

The ledger remains synthetic-only. Actual native rows were used to prepare scenario terms and counterfactual quote inputs; they were not fed into a historical trading runner. A future actual-data execution adapter/admission remains part of the final audit contract, not an implicit bypass of the existing guards.

## Prepared input counts

| Item | Per scenario | All three |
|---|---:|---:|
| Prepared source-date input records |3,216|9,648|
| Conditionally decision-ready after declared warm-up |3,166|9,498|
| Warm-up records |50|150|
| Bonus credit schedules |2|6|
| Strict historical execution certified |0|0|
| Actual orders /fills generated |0|0|

The earlier summary field `conditional_input_rows` counts all prepared records, including warm-up. The final summary supplies separate prepared, ready and warm-up counts. A ready input record is not a trade or a claim of available historical execution.

The final3/5/10source records respectively have modeled credit ordinals outside the frozen horizon. None is assigned an invented release date or automatically liquidated at the last close. Historical publication/revision assumptions and the2008calendar-authority question remain explicit.

## Parallel checks

**773project tests pass**, including16new scenario tests. Manual known-answer checks independently verify the three fee/slippage examples, older STT boundary behavior and unknown brokerage. These synthetic outcomes are arithmetic fixtures, not evidence of trading edge.

The independent generic oracle passed54checks, and the production comparison passed110checks with deterministic replay. The code/policy production review passed28checks. Separate all-row integration comparison passed70checks, and integration review passed57checks; every prepared quote, prior-volume capacity input, cash/stock credit and bonus schedule was checked. Tests cover pending purchase/bonus units, whole-position sellability, spendable/economic cash, same-session restrictions, lagged volume, source-observed credit clocks, unknown fee scope and hostile caller Decimal settings.

Independent review found a partial-state mutation on invalid bonus batches. The final implementation validates and stages the complete event batch before changing the index, cash releases, lots or event records. Duplicate, unsupported or malformed batches now leave the full ledger unchanged; a valid retry releases due cash exactly once. Initial diagnostic artifacts remain preserved.

Prior source, causal and historical-reference seals were authenticated while frozen database/source-version/ledger preservation was checked in parallel. No prices, ISINs, old profiles or warehouse rows changed. Counts remain4,834,412observation source versions /18,361registered sources. No new data downloads were needed.

## Artifacts

- [LIGHT inputs](../outputs/execution-integration-20261220/combined/light/inputs.json)
- [CENTRAL inputs](../outputs/execution-integration-20261220/combined/central/inputs.json)
- [HEAVY inputs](../outputs/execution-integration-20261220/combined/heavy/inputs.json)
- [Final summary](../outputs/execution-integration-20261220/combined/final_summary.json)
- [Updated fixed prerequisite plan](../outputs/execution-integration-20261220/combined/prerequisite_plan.json)
- [Independent production oracle](../outputs/execution-integration-20261220/oracle/production_comparison.json)
- [Production review](../outputs/execution-integration-20261220/review/production_review.json)
- [All-row integration comparison](../outputs/execution-integration-20261220/oracle/integration_comparison.json)
- [Final verification](../outputs/execution-integration-20261220/final_verification.json)
- [Extended registry](../outputs/execution-integration-20261220/input_registry.json)

## Remaining step and milestones

**1package remains: independent admission audit and a frozen baseline input contract.** It must verify the full chain, supported execution scope and guarded handoff, and report strict versus conditional admission honestly. It must not declare historical fees, calendars, delivery or information availability verified merely because a model is implemented. No strategy testing has started in this run.

**Four research milestones remain**, including the active historical data-readiness milestone, followed by fixed baseline strategy, walk-forward/leakage validation and robustness/reporting. The conditional bounded stock model does not complete whole-universe/full-history readiness.

**Collection:0of4scoped milestones remain,0%by milestone count.** This is not a percentage of missing history or remaining effort.
