# Remaining 211 BSE histories — collection run

Started 2026-11-26T09:20:05.081386+00:00. Fixed requested cutoff 2026-11-24. Public collection only; no strategies or studies.

| Batch | Stocks attempted | Added observations | Priced BSE stocks | Pending primary histories | Source-audit status |
|---|---:|---:|---:|---:|---|
| 1 | 25 | 76,394 | 309 | 186 | PASSED |
| 2 | 25 | 89,288 | 334 | 162 | DIFFERENCES_REQUIRE_REVIEW |
| 3 | 25 | 69,943 | 359 | 137 | PASSED |
| 4 | 25 | 99,436 | 384 | 113 | PASSED |
| 5 | 25 | 81,083 | 409 | 88 | PASSED |
| 6 | 25 | 64,405 | 434 | 63 | PASSED |
| 7 | 25 | 69,973 | 459 | 38 | PASSED |
| 8 | 25 | 94,879 | 484 | 13 | PARTIAL_SOURCE_REVIEW |
| 9 | 11 | 38,326 | 495 | 2 | PASSED |

Raw sources, failures, ordinary recovery attempts, conflicts and empty windows are retained per batch. Download completion is not since-inception identity/calendar/price certification.
Primary NSE population remains500priced/501records. BSE is separate; no adjusted-price inference or favourable conflict resolution.
One collection milestone remains open; four research milestones are deferred.

Latest: 493/495 mapped histories fully request-processed (99.6%); 2 pending. Warehouse 4,539,243 distinct observations. Audit review queue: data/public_collection/source_audit_reviews.json.

## Final outcome

| Measure | Result |
|---|---:|
| Frozen stocks attempted | 211 |
| Additional observation source versions | 683,727 |
| Priced BSE stocks | 495 |
| Total BSE observations | 2,317,048 |
| Warehouse distinct observations | 4,539,243 |
| Primary histories with pending windows | 0 |
| Outstanding auxiliary audit reviews | 0 |
| New conflicting-date groups quarantined | 958 |
| Zero-byte annual review windows | 4,616 |

Mapped download processing: 495/495 (100.0%). This is request processing, not certified since-inception history. Six membership records still lack exact BSE mappings.

All 3,857,476 pre-run observation versions are unchanged; global fingerprint and storage checks passed. Every batch has an independent raw audit, preservation proof and zero-insert cached replay for eligible stocks. Ordinary source failures and every conflict/empty response remain preserved.

The audit comparator was corrected to ignore variant ordering while retaining every variant value/date. All 224 tests passed. JINDALSTEL's old ordering-only flag was independently reconciled; original failed outputs remain.

Final follow-up manifests, raw/storage checks, conservation proof, live API/CSV verification and final_summary.json are in outputs/bse-remaining-211-20261126. No source was spliced into NSE and no adjusted/executable history was certified. Original-listing/pre-1991/identity/calendar gaps remain open. One collection milestone remains open; four original research milestones are deferred.
