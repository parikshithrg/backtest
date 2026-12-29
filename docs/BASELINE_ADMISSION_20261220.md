# Independent admission audit and frozen first baseline

Completed20December2026. **Ready for the first conditional model backtest** of the frozen RELIANCE2007–2019 baseline. Strict historical reconstruction remains REVIEW. **No actual strategy was run in this audit.**

## Frozen user-confirmed contract

| Setting | Fixed value |
|---|---|
| Stock/window | NSE:RELIANCE,2January2007–31December2019 |
| Strategy | True20/50SMA crossover on the forward eligible-unit CLOSE index |
| Entry size | One whole share per new entry |
| Initial model cash | INR100,000; initial position flat |
| Completed-bar warm-up | **51observations** |
| Potential pre-open decision dates | **3,165** across3,216observations |
| Execution | Next source-observed open; whole-position delivery-only model |
| Scenarios | LIGHT,CENTRAL,HEAVY—all required |
| End boundary | Mark open economic units; no forced liquidation |

The user explicitly confirmed20/50,one share andINR100000before any actual SMA signals or trading results. These are diagnostic research settings, not parameters chosen to improve performance. Fixed one-share sizing is part of the experiment; capital returns will reflect that exposure rather than full-cash deployment.

An entry requires previousfast<=previousslow and currentfast>currentslow. An exit requires previousfast>=previousslow and currentfast<currentslow. Equality alone does not trade. Comparing two50-bar means requires51completed observations; the earlier50-bar input-preparation count was insufficient for a true first crossover. There is no initial already-above entry.

Failed entry requests are day-only and wait for another true bullish cross. A bearish cross while economically owned creates persistent exit intent. Stock/bonus-credit locks or capacity restrictions may defer it; the model retries at later permitted opens until fully sold. A bullish reversal does not cancel the pending exit. No same-session re-entry, intraday exits, brackets, partial exits, pyramiding, shorts or leverage.

## Admission scope

The admission receipt permits only the fixed built-in local research runner, exact sealed data/code/contract and all three existing scenarios. It does not grant blanket historical-execution admission. The legacy synthetic-only engine and generic StudyRegistry restrictions are unchanged. Actual native inputs have explicit `conditional_actual_history` origin; they are not relabelled synthetic.

Conditional assumptions remain binding: unknown-charge reserves, adverse slippage, assumed tick, prior-volume capacity proxy, source-observed cash/stock/bonus credit delays, trade-date economic bonus eligibility and historical price/action availability. These are not verified historical fees, clearing dates, liquidity, investor custody or publication timestamps. Cash dividends remain excluded; later outputs must be labelled modeled price/share-value results, not actual investor total returns or fully verified historical net performance. The source-bound annual identity/action coverage is not proof that undisclosed events are impossible.

The2017LOW conflict and2008calendar question are retained. LOW is outside the declared next-open OPEN/CLOSE execution scope, not resolved globally. No assertion of point-in-time historical NIFTY500membership or whole-universe/full-history readiness is made.

## Runtime guards

The receipt binds source, guard and test audit reports; exact input capsule; frozen contract; every required native/candidate/causal/term/scenario role; and active runtime code. Missing or changed bytes, failed sub-audits, changed parameters, omitted scenarios, stale checkout code and out-of-root paths are refused. Fixture receipts cannot be used as production admission.

The public runner exposes no strategy callback, parameter override or scenario selector. Signals receive immutable feature-only prefixes ending at the previous observed CLOSE. They cannot access the current open/close/volume through that input. Execution separately uses raw opening quotes, fixed requested quantities and prior-session volume. The baseline requires current and prior preparation states so its51bar crossover input is available under the declared model.

Only resolver-registered immutable capabilities can initialize the private ledger. Copying/replacing the capability dataclass does not create a valid capability. The ledger is an internal state primitive; the sole admitted execution API is the fixed runner. Pending bonus and original-stock lots remain separate and unsellable until modeled credit; pending sale cash remains unspendable. Beyond-horizon claims retain their ordinals without an invented date.

## Independent checks

- **790project tests passed**, including17new baseline/admission tests. All earlier source/accounting/scenario tests remain passing.
- Independent source-chain audit: **29checks**,3,599files and3,254native source objects verified across the release chain; original frozen database and warehouse counts unchanged.
- Independent guard audit: **166checks**, plus deterministic replay. Synthetic Fraction crossovers,51bar timing, sticky exits, bonus delivery, all scenarios, receipt tampering, role/state checks, runtime mismatches, forged capabilities and end-boundary cases were verified.
- The earlier10-check independent requirements oracle is retained. A separate post-receipt check passed42checks and deterministic replay, with strategy/SMA/ledger entrypoints patched to fail if called.
- Real-capsule receipt smoke test passed with actual crossover functions patched to raise if called:3,216market records and3,165potential decision dates resolved, explicit conditional origin retained. **Actual SMA signals, orders, fills and strategy runs all remain zero.**

One old diagnostic hash was explicitly resolved to its preserved old engine version, while active engine pins were independently verified. It was not silently waived. Source prices, ISIN blanks, known issue records, old registries and availability ledgers were not modified. Warehouse counts remain4,834,412observation source versions /18,361registered sources.

Guard review found and fixed copied-capability acceptance, insufficient sub-audit-state validation and code checks against an unrelated checkout. Separate immutable bonus-term handling and pending-cash reporting were tested. Initial diagnostic artifacts remain preserved.

## Frozen outputs

- [Admission audit](../outputs/baseline-admission-20261220/admission_audit.json)
- [Runtime receipt](../outputs/baseline-admission-20261220/admission_release.json)
- [Baseline contract](../outputs/baseline-admission-20261220/combined/contract.json)
- [Input capsule](../outputs/baseline-admission-20261220/combined/capsule.json)
- [Trial preregistration—not run](../outputs/baseline-admission-20261220/combined/trial_preregistration.json)
- [Source-chain audit](../outputs/baseline-admission-20261220/source_audit/report.json)
- [Independent guard review](../outputs/baseline-admission-20261220/guard_review/production_review.json)
- [Receipt readiness smoke](../outputs/baseline-admission-20261220/receipt_smoke.json)
- [Final verification](../outputs/baseline-admission-20261220/final_verification.json)
- [Extended registry](../outputs/baseline-admission-20261220/input_registry.json)

The next explicit user instruction can run the fixed baseline using `scripts/run_frozen_baseline.py`. This CLI was created but not executed during the audit. It exposes no strategy parameters and records all scenario paths together. Historical data certification and live order execution remain unavailable through this receipt.

## Remaining work

**0prerequisite packages remain for this bounded conditional baseline.** All three preparation packages are complete. The next action is the first baseline strategy experiment.

For the bounded pilot, **3research milestones remain:** fixed baseline strategy, walk-forward/leakage validation, robustness/reporting. The broader project's data-readiness heading remains open for wider-universe/full-history or stricter certification; it was not globally completed by this one-stock conditional admission.

**Collection:0of4scoped milestones remain,0%by milestone count.** This is not a missing-history or remaining-effort percentage. No empirical edge, profitability or robustness claim has been established.
