# Parallel bulk evidence checks — 15 December 2026

Completed corporate-action, dated native-identity and calendar/reference workstreams in parallel across the same frozen 500-stock universe. The coordinator combined all 500results with four local workers. No stock-by-stock archival searches or price repairs were used as the critical path.

| Bulk check | Actual result |
|---|---|
| NSE corporate actions | Three new all-universe requests; 43,051 native records retained |
| Current-symbol event inventory | 10,900distinct event variants across 463 stocks; 37 without assigned returned events |
| Unit-changing action boundaries | 525 stock/date boundaries; cash dividends and unknown subjects kept separate |
| Dated native identity | 1,411,908 nonblank ISIN rows pass form/check-digit tests;0 invalid ISINs |
| Latest native ISIN versus frozen member metadata | 500/500 match, for that last observed row only |
| Blank historical ISIN fields | 583,295 rows across 284 stocks; not filled or treated as bad prices |
| Shared session reference | 6,691 source-observed dates, including 6,690 official-index dates |
| Coverage against that reference | 387 stocks with no missing reference dates; no newly unexplained gaps |
| Holiday/observation contradictions | 0 in the reviewed registry/reference comparison |
| Native ISIN changes | 136 boundaries: 37 have candidate unit events;99 do not, across 90 stocks |
| Combined labelled raw-price capability | 1,411,908 observations in 1,902 segments across all 500stocks |
| Regression tests | 439 passed |
| Replay | 500/500 cached results identical |

## Corporate-action evidence

The new primary NSE responses cover requested periods 2000–2009, 2010–2019 and 2020–30 November 2026. The 43,051 new records plus three already frozen API rows give 43,054 API source rows. Exact current-symbol filtering produces 10,876 API event-source references; 28 processed primary-field registry references are also retained. Exact duplication is grouped with every source reference intact, resulting in 10,900 event variants.

All raw rows outside the exact current-symbol scope remain in the native responses. Earlier ticker aliases have not been silently assigned or discarded; they are a bulk follow-up using the dated official bridge. An empty/unassigned result for 37 stocks is not proof that no action occurred. The API responses are not an exhaustive historical coverage certificate and do not establish what was publicly known before an ex-date. Historical-known-on remains unverified. Current face value/ISIN fields are not historical unit proofs.

Known unit-changing dates include split, bonus, rights, demerger, merger, consolidation and capital-reduction classifications. They break raw-unit segments; no price factor, entitlement, ratio or cash flow was applied. There are 261 unknown-subject variant records requiring classification or exclusion in any affected study capability.

Verification caught a substring classifier defect: pure 'demerger' also received a 'merger' tag. The corrected word-boundary classifier changes 23 event-variant tags/IDs without changing native bytes or any of the 525 unit-date boundaries. It distinguishes 25 demerger occurrences and one merger. The final action inputs are **per_stock_v3.json, summary_v3.json, validation_v3.json**. Correct variant-review counts are 45 logical groups/90 records. Original v1/v2 artifacts remain historical, not final inputs.

## Native identity and coverage

All 1,995,203 ordinary price records were scanned. The 1,411,908 nonempty ISIN values pass syntax and check-digit validation; this validates the label's form, not issuer authenticity or economic continuity. Latest dated labels match the frozen member ISIN for all 500stocks. The scan identifies 3,813 native-label segments, 1,153 field-valid segments and 132 exact dated official ticker-transition matches. Blank ISINs are preserved, especially older archive-format periods; they are not automatically defective prices.

The blank count 583,295 includes all raw rows. The first structural audit reported 583,262 because its 33 invalid OHLCV rows were excluded before label counting. Both denominators are explicit; no additional 33 records were lost or repaired.

The shared calendar pass verifies 161 native official-index sources,8,580 index source-date labels and 15 spread stock-archive anchors. The 6,691 dates are **source-observed references**, not an exhaustive exchange calendar certificate. No missing price was inferred to be a holiday. The existing 27 CM registries and explicit special openings show no contradictions against these observations. The 27 November 2008 authority question remains unresolved.

Within individual observed first/last boundaries, 18,944 reference absences reconcile exactly to 14,165 explained cases and 4,779 active cases. One active case lies outside its stock's observed range; all 4,780 active cases and the original 18,945-case ledger remain preserved. No new unexplained reference dates were discovered. The narrow reference-coverage check is PASS for387 stocks; full calendar completeness remains REVIEW.

## Combined capabilities and remaining blockers

The combined output intersects baseline valid observations with field-valid native identity segments. It retains original structural/jump boundaries, splits at known unit-changing events and reference gaps, and never joins across unsupported boundaries. All500stocks have some source-checked native-labelled raw observations. These 1,902 segments are **not adjusted-return or execution-verified study windows**. Economic continuity, complete action coverage and exhaustive calendar capability remain explicit REVIEW; no backtest admission was granted.

The practical next queue is 136 native ISIN-change boundaries: 37 have candidate unit events whose terms still need reconciliation, and 99 have no matching known unit event in the native boundary gap, affecting 90 stocks. Candidate matching is evidence for review, not proof of a corporate-action ratio. The queue is saved in `next_repair_queue.json`. This is a bounded shared reconciliation problem; it does not restart thousands of manual archival requests.

The two native evidence references flagged in the initial snapshot were located and copied into a supplemental immutable evidence layer. All 148 pre-existing native evidence references were hash-verified. The original price snapshot and its proof files were not rewritten. The 161 index-source bodies and six API capture records are independently pinned/verified as well.

## Verification and reproducibility

All 439 tests pass, including adverse date/identifier cases, empty action responses, variant conflicts, unknown subjects, special-opening conflicts, native-label exclusions and event-boundary window splitting. Independent final accounting verifies 500 symbol keys, all 1,995,203 records, all 500latest member-label comparisons and the exact calendar case partition. Every 10,876 API event reference and 28 registry event reference was matched back to its preserved native row.

The base frozen database and all prior native dependencies were reverified before final acceptance, with 500 cached baseline stock results. Final bulk replay also returns 500 cache hits and exactly identical per-stock results. Cache keys bind the per-stock observation manifest, baseline result, dated identity, shared reference calendar, action evidence, native response coverage and code. Native source bytes are never silently replaced.

The final immutable overlay is **coordinator_v2** and final results are **combined_v2** / **cached_replay_v2**. The earlier unversioned overlay is superseded because its action tags predate the merger/demerger correction. Native prices and source rows are unchanged.

Final overlay ID:

`ee41f7e5d4d31f3340ee12ef9487e5e2818fcf0265162c1897aabce0b0aa97a5`

Outputs under `outputs/bulk-evidence-20261215/`: combined_v2/stocks.csv, combined_v2/results.json, combined_v2/isin_change_reconciliation.json, coordinator_v2/manifest.json, next_repair_queue.json, independent_verification.json and tests_final.log. The dated role reports and native captures are in actions/,identity/,calendar/. The immutable coordinator stores input and code copies; future changed inputs/code require a new overlay revision rather than overwriting this run.

## Remaining milestones

**Collection: 0 of 4 remaining — 0% by milestone count, within the accepted scope; not 0% missing history.** Research:fourunfinished milestones:

1. Historical data readiness and study-window release — **active**; next bulk unit/event reconciliation and capability requirements.
2. Fixed baseline strategy — pending data-window and accounting gates.
3. Walk-forward validation and leakage audit — pending.
4. Robustness and research reporting — pending.

No strategies or walk-forward tests ran in this evidence phase.
