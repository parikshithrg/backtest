# Lean universe readiness — activated 15 December 2026

The first real universe-wide audit has now run. See [actual results](UNIVERSE_READINESS_FIRST_RUN_20261215.md), `scripts/run_universe_readiness.py` and `outputs/universe-readiness-20261215/stock_readiness.csv`. Scoped collection is signed off with unresolved issues retained. Shared frozen-input verification, four-worker stock checks and dependency-keyed cached replay are implemented. **500 stocks audited; verified-window release remains pending.** The older planning-only description below is retained as the original design, not current implementation status.

# Lean universe readiness — post-collection workflow

Prepared 2 December 2026 at the user's request. This sets up the next research milestone without running readiness audits or strategies during collection. The work planner and its gates are implemented; the full stock audit checks, incremental result cache and parallel audit executor remain post-collection implementation work. No stock is currently labelled audit-passed by this setup.

## Working order

1. **Finish and sign off collection scope.** Complete the fourth collection milestone. Every remaining request or identity/calendar issue needs a documented disposition: resolved, unavailable with evidence, or explicitly excluded from a defined study scope. Unavailable inception history must not be relabelled complete or filled synthetically. Keep the full issue inventory. Current-constituent coverage is not historical membership coverage.
2. **Freeze once.** Create an immutable, versioned universe, per-stock observation/source-version manifest, calendar, identity and corporate-action evidence snapshot. Freeze the cutoff and the rules for selecting among source versions. Store both observed history and known limitations. No moving live data underneath workers.
3. **Audit the universe in parallel.** Verify shared inputs once; then use four bounded local workers to process all 500 ordinary NSE stock histories with one check contract. Workers write separate result artifacts; a single coordinator consolidates results. They do not mutate raw prices or fetch network data. No stock-by-stock manual launch.
4. **Review exceptions and rerun affected jobs.** Aggregate repeated findings by cause; prioritise common-source problems and issues that remove the largest usable date windows. Fix shared evidence once. Invalidate only results depending on changed data, sources, calendars, actions, policy or code. Retain all superseded findings/results.
5. **Release verified data windows to engine development.** Produce a per-stock window/capability manifest with full evidence links. Build and independently verify accounting, costs, timing and corporate-action handling before running a preregistered first strategy. A data audit PASS alone does not admit execution or establish an edge.

## One audit contract for every stock

| Check | Required evidence/result |
|---|---|
| Sources and source versions | Native hashes, payload integrity, duplicates/conflicting versions, explicit version-selection policy |
| Security identity | Dated ticker/ISIN/security boundaries, predecessor/rename distinctions; no guessed successor or BSE/NSE splice |
| Calendar and coverage | Expected sessions within justified identity windows, actual first/last dates, absences and their dispositions; no absence automatically called a holiday |
| OHLCV and units | Missing/non-finite/non-positive prices, impossible ranges, volume issues, stale-price stretches and jumps as review findings; unusual returns are not automatically errors |
| Corporate actions and price basis | Dated splits, bonuses, rights, dividends, demergers/mergers and unit changes; reconcile raw versus adjusted basis, with independently checked adjustment/event accounting where needed |
| Usable windows and capabilities | Verified start/end segments and exclusions, available fields/units, unresolved blockers and permitted research inputs; longest defensible available history, no automatic 252-session cap |

Corporate-action coverage cannot be inferred from the absence of large price jumps. Warm-up length, minimum sample and study-specific field requirements belong to the subsequently frozen study specification; the audit does not tune these to profitability. Macro/futures/monthly/reference series require their own instrument-specific audit contracts and are not treated as NSE stock OHLCV. Existing validation and study-input interfaces should be reused where applicable; do not build a second warehouse or change the existing execution-admission prohibition prematurely.

## Shared work once; incremental stock work

Before worker fan-out, verify unique shared source hashes, calendar registries, universe snapshot and frozen snapshot integrity. Reuse verified native bytes across all stocks referencing the same bhavcopy. Per-stock result cache keys include the stock's complete selected and conflicting source-version manifest, source content hashes, dated identity evidence, relevant calendars, action evidence, audit policy and audit code version. A matching symbol or latest session date is not a sufficient cache key. This dependency cache is specified here, not yet implemented by the planner.

Quick inventory/structural checks come first to route exceptions efficiently. Required evidence checks still apply to every stock; expensive detailed inspection is concentrated on flagged cases. Keep one findings ledger with stock/date range, reason code, evidence, owner queue, disposition and affected dependents. A shared input failure blocks all dependent windows, not unrelated stocks. Unknown evidence remains REVIEW/BLOCKED, never PASS by default.

## Results only in the eventual frontend

One compact table: symbol, observed dates, sessions, verified usable window, unresolved gaps, OHLCV flags, source conflicts, identity state, corporate-action state, adjustment basis, audit state, blocker codes, snapshot/policy IDs and evidence links. Expand a row for detailed findings. No new backtest page is needed for this setup; no frontend changes were made.

Future result states: **PASS**, **REVIEW**, **BLOCKED**, **NOT_RUN**. PASS is specific to a frozen data window and its stated capabilities; no green global badge for unverified full history. Cross-sectional historical universe selection additionally requires point-in-time membership and delisted/predecessor coverage. Until then, explicitly label current-constituent studies and their survivorship limitation.

## Implemented now

- `config/universe_readiness_v1.json`: versioned check contract, four-worker budget, result columns, explicit no-repair/no-splice/unknown-not-pass rules.
- `src/backtests/readiness_plan.py`: deterministic balanced work queue; collection-completion gate; all checks start NOT_RUN and backtesting admission remains false.
- `scripts/plan_universe_readiness.py`: read-only inventory of populated ordinary NSE stock series; excludes historical, BSE and placeholder series. Writes a fresh immutable plan and CSV queue, with input/policy hashes. This does not inspect or certify price history.
- `outputs/universe-readiness-plan-20261202/`: 500 queued stocks, four shards of 125. Gate **WAITING_FOR_COLLECTION**; snapshot not frozen; no audit run or admission.

```sh
python3 scripts/plan_universe_readiness.py --output outputs/universe-readiness-plan-new
```

Use a fresh output folder. Rebuild the planning inventory after collection finishes; the current plan is a preview, not a frozen research dataset. An internally consistent completed collection record changes the next phase only to READY_TO_FREEZE_SNAPSHOT. It never creates an audit PASS. This is a logical workflow gate, not an automatic background scheduler; no unattended job or automation has been created.

## Verification and milestone impact

All **330 tests passed**, including seven new planner tests: collection gating, completion not equal to readiness, inconsistent counters, deterministic balanced ordering, input-hash changes, scope exclusions and unsafe-policy rejection. Tests verify planning behaviour, not market data readiness. No price observations or collection milestone statuses changed.

One of four collection milestones remains open (**25% by milestone count**, not remaining effort/data). Four original research milestones remain deferred; this lean workflow is part of the first deferred data-audit/admission milestone, not an additional milestone. Once collection is signed off, implement and run the shared checks and stock audit executor against the frozen universe before first backtesting.
