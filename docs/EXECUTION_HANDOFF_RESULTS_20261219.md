# Execution inputs, fills, costs and settlement — 19 December 2026

The synthetic execution engine now accepts dated charge components and explicit sale-cash release dates. The actual RELIANCE source packet has an execution-field inventory and readiness handoff. No historical-stock orders, fills or strategy results were generated; historical execution remains REVIEW.

| Work | Verified result |
|---|---|
| Native OPEN/HIGH/LOW/CLOSE/TOTTRDQTY | 3,216rows /16,080numeric cells |
| Structurally valid OHLC /positive volume | 3,216 /3,216 |
| Native blank ISINs retained | 1,107 |
| Known unresolved LOW-source conflict | 10July2017, retained |
| Conditional causal +next-open field inputs available | 3,166decisions |
| Conditional causal +bracket field inputs unconflicted | 3,165decisions |
| Historical execution admitted | **0rows** |
| Project tests | **749passed** |

These field counts establish source presence and scoped conflict status. They are not certified execution windows, capacity estimates or numbers of trades.

## Fills and cost adapters

The existing synthetic engine retains next-open orders, adverse slippage, tick rounding, stop-gap fills at the available opening quote, conservative target fills without favorable gap improvement, zero-volume refusal and complete stop-first/target-first account scenarios. All14original manual-reference cases continue to pass. Actual source data was not passed into its synthetic runner.

New dated synthetic fee schedules support named turnover, per-fill and prior-component charges; side-specific rates; caps; effective-date boundaries; explicit currency rounding; and preserved component totals and schedule IDs on each fill. Entry affordability includes the fee estimate, and charged costs feed trade net P&L and cash. An unknown fee date fails rather than becoming zero. Slippage remains embedded in fill prices and is not deducted twice.

These adapters express dated rules; they do not supply verified historical Zerodha/NSE rates. Daily/order/ISIN aggregation and custody/tax details need their applicable evidence and implementation before any all-in return claim. The example components are labelled synthetic and cannot authenticate historical costs.

Independent review found and fixed inherited Decimal-context behavior and quantum normalization. Calculation now runs in a fixed numeric context. A currency quantum written1.00 canonicalizes to whole-unit rounding rather than accidentally rounding to cents; hostile caller precision/traps cannot admit a non-power quantum or alter fills. Original pre-extension execution code and initial diagnostic packets remain preserved.

## Settlement and spendable cash

The explicit synthetic release adapter maps sale sessions to declared release dates. Economic cash receives sale proceeds immediately; spendable cash receives them only at the model's declared release boundary. Same-date release is an explicit artificial at-fill convention. Later releases occur before the first supplied trading bar on or after the declared date. No calendar-day/business-day arithmetic or modern settlement cycle is inferred.

Missing, duplicate or backdated mappings fail. A known future release beyond the last supplied bar retains its future date and remains unavailable for entries. Both ambiguity branches carry their own full cash paths. Existing fixed-session-delay fixtures are unchanged when this adapter is absent; an explicitly supplied release adapter replaces that synthetic delay convention.

A frozen synthetic demonstration starts with1001units of model cash, buys/sells fixed quantities, changes fee schedules across a declared date, refuses an entry while sale cash is locked, and allows the later predeclared entry after release. Three artificial fills end at994.39equity, with a closed-trade net−3.61. These are arithmetic known answers, not market performance.

Generic simulated research needs public effective-dated rules and explicit hypothetical credit/delivery policies; it does not automatically require a private holder's account records. Actual custody reconciliation is separate and was not requested. Eligible economic units are still not asserted to be immediately sellable inventory.

## Parallel verification

- 749project tests pass, including21new cost/settlement/handoff tests.
- Independent native source audit:10checks, all16,080numeric cells compared with frozen payloads and exact archive/member/line identity. No correction of the LOW conflict.
- Independent final adapter oracle:56checks, manually calculated different fee fixtures, date boundaries, caps, dependent charges, pending/released cash, both ambiguity branches and fixed-context isolation.
- Separate term review:8checks; engine-wiring review:10checks. The earlier58-check oracle discovered the context defect and is preserved as pre-hardening evidence.
- Root verification checks every execution-field CSV record, content hashes, immutable handoff replay, legacy fixtures and the synthetic demonstration.

Prior causal/source releases, frozen database, known issue registry and old availability ledgers remain unchanged. Warehouse:4,834,412observation source versions /18,361sources. No downloads, warehouse writes, price edits or ISIN fills occurred. The source audit binds the preserved pre-extension engine snapshot; final manifests bind the extended engine and adapters.

## Historical requirements still open

Historical costs/taxes and fee-frequency rules, effective tick schedules, volume-unit/participation policy, actual-session and settlement mapping, sale cash/securities delivery conventions and applicable event handling remain REVIEW. Historical information availability is still conditional; the2008calendar-authority question remains open. The2017LOW-source conflict needs authoritative resolution or separately declared complete scenarios for low-sensitive studies. Raw OPEN/CLOSE-only field scope does not resolve it for bracket execution.

Daily OHLC does not observe bid/ask spreads, queue position, capacity or intrabar order. A limit touch and both-touch branch remain model assumptions, not proof of an available fill.

## Artifacts and next step

- [Execution handoff](../outputs/execution-handoff-20261219/combined/handoff.json)
- [Summary](../outputs/execution-handoff-20261219/combined/summary.json)
- [Native execution fields CSV](../outputs/execution-handoff-20261219/combined/native_execution_fields.csv)
- [Synthetic adapter demonstration](../outputs/execution-handoff-20261219/combined/synthetic_demo.json)
- [Source audit](../outputs/execution-handoff-20261219/source_audit/report.json)
- [Independent final oracle](../outputs/execution-handoff-20261219/oracle/final_report.json)
- [Final verification](../outputs/execution-handoff-20261219/final_verification.json)
- [Input registry](../outputs/execution-handoff-20261219/input_registry.json)
- [Next requirements](../outputs/execution-handoff-20261219/next_review_queue.json)

Next prioritize source-backed effective-dated execution terms for the bounded window: costs, ticks and cash/security settlement, then applicable calendar/liquidity/LOW-conflict scenarios. Preserve conditional information assumptions and reuse completed native/annual accounting checks. Strategy testing remains deferred by this phase.

**Four research milestones remain:** historical data readiness/economic-window release(active), fixed baseline strategy, walk-forward/leakage validation, robustness/reporting.

**Collection remaining:0of4scoped milestones,0%by milestone count.** This does not quantify missing history or remaining effort.
