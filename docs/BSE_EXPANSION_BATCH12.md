# BSE collection expansion — batch 12

26 November 2026. Public collection/storage only. Saved requested cutoff 24 November 2026. No engine, strategy or frontend changes.

## Results

| Measure | Result |
|---|---:|
| Selected histories | 25 |
| New priced BSE stocks | 24 |
| Existing history resumed | 1 |
| Captured annual windows audited | 900 |
| Additional observations / source versions | 74,973 |
| Conflicting-date groups quarantined | 91 |
| Zero-byte review windows | 575 |
| Unresolved request windows | 0 |
| Total priced BSE histories | 284 |
| Total BSE observations | 1,633,321 |
| Warehouse distinct series/date observations | 3,855,516 |
| Warehouse observation source versions | 3,857,476 |
| Warehouse source payloads | 15,179 |
| Histories with pending download windows | 211 |

Mapped BSE download-window processing is now **284/495 (57.4%)** complete; **42.6%** have pending windows. This measures request processing, not verified since-inception history. Primary NSE priced population remains 500/501.

The 25 selected histories include previously priced DATAPATTNS and 24 new stocks. The prior failed request is resumed; actual source outcomes are recorded below, without inventing pre-listing or missing prices. Empty requests do not certify nontrading or original listing dates. BSE and NSE remain separate; current-ISIN identity does not prove historical economic continuity or adjustment factors.

## Selected histories

| Symbol | First returned BSE date | Latest returned date | Stored observations |
|---|---|---|---:|
| DATAPATTNS | 2021-12-24 | 2026-11-23 | 1,219 |
| DIVISLAB | 2003-03-12 | 2026-11-23 | 5,889 |
| DIXON | 2017-09-18 | 2026-11-23 | 2,276 |
| DLF | 2007-07-05 | 2026-11-23 | 4,804 |
| DMART | 2017-03-21 | 2026-11-23 | 2,399 |
| DOMS | 2023-12-20 | 2026-11-23 | 726 |
| EMCURE | 2024-07-10 | 2026-11-23 | 589 |
| EMMVEE | 2025-11-18 | 2026-11-23 | 252 |
| ENDURANCE | 2016-10-19 | 2026-11-23 | 2,504 |
| ENRIN | 2025-06-19 | 2026-11-23 | 355 |
| ETERNAL | 2021-07-23 | 2026-11-23 | 1,324 |
| FEDERALBNK | 1995-05-02 | 2026-11-23 | 7,623 |
| FIRSTCRY | 2024-08-13 | 2026-11-23 | 566 |
| FIVESTAR | 2022-11-21 | 2026-11-23 | 995 |
| FLUOROCHEM | 2019-10-16 | 2026-11-23 | 1,761 |
| FORTIS | 2007-05-09 | 2026-11-23 | 4,845 |
| FRACTAL | 2026-02-16 | 2026-11-23 | 190 |
| FSL | 2007-02-22 | 2026-11-23 | 4,895 |
| GESHIP | 1991-01-02 | 2026-11-23 | 8,656 |
| GICRE | 2017-10-25 | 2026-11-23 | 2,251 |
| GLAND | 2020-11-20 | 2026-11-23 | 1,489 |
| GMRAIRPORT | 2006-08-21 | 2026-11-23 | 5,021 |
| GODREJCP | 2001-06-18 | 2026-11-23 | 6,268 |
| GODREJPROP | 2010-01-05 | 2026-11-23 | 4,190 |
| GPIL | 2006-04-25 | 2026-11-23 | 5,105 |

## Verification

- Independent raw audit passed 900 captured windows and 76,192 priced rows, including 91 conflicting-date groups and 575 zero-byte review windows. OHLC-range flags in audited rows: 0.
- Available annual-2000 versus two half-year requests (24/25 stocks; Fortis remains outstanding): 2 nonempty matches; 22 both-empty review cases (DATAPATTNS, DIVISLAB, DIXON, DLF, DMART, DOMS, EMCURE, EMMVEE, ENDURANCE, ENRIN, ETERNAL, FIRSTCRY, FIVESTAR, FLUOROCHEM, FRACTAL, FSL, GICRE, GLAND, GMRAIRPORT, GODREJCP, GODREJPROP, GPIL).
- Sampled BSE bhavcopy comparison: 31 OHLCV matches; 19 unavailable comparisons, not counted as matches. Source comparisons are within BSE publications, not independent-provider certification.
- Storage checks passed 15,179 raw hashes and 3,857,476 stored payload hashes, SQLite integrity and source references.
- All 3,782,503 previous observation versions, including existing DATAPATTNS, remained unchanged. Fingerprint over ordered identity/payload hashes for rows through pre-run rowid 3782503: `54f1e0b6b7f6cd0a271afdd3f384874830c2d3f3aafd15c8f7f2a0456703f7b0`. Count and fingerprint both match the pre-run baseline.
- Cached replay of 25 stocks inserted zero observations with zero failures. 
- Local API HTTP200 shows 284 priced BSE histories; FEDERALBNK CSV export has 7,623 rows with BSE provenance. Primary NSE remains unchanged.
- No implementation changes. The prior 222-test suite was not rerun for this data-only batch; the audits above were run against current data.

These are source reproduction, preservation and sampled consistency checks. Full price accuracy, original listing coverage, all historical calendars and economic identity remain uncertified.

## Source exceptions

The auxiliary Fortis 2000 first-half request returned official moved-page HTML on the initial audit and one follow-up. Both captures and failed audit outputs are preserved; its second-half comparison was not requested. Available comparisons cover 24 of the 25 annual partitions; no Fortis price comparison is counted as passed. source_comparison_status.json links all three audit outputs. This is an outstanding auxiliary source check, not an unresolved primary annual collection window.

DATAPATTNS's prior failed 2013 annual request returned zero bytes in this run and is retained as empty review evidence. The 76,192 raw rows audited include 1,219 existing DATAPATTNS rows; 74,973 rows were newly inserted. All eight original/later main-recovery capture references passed checksums and request-URL verification.

Initial request/parser exceptions: 4. Known moved-page recovery attempts: 4. Later zero-byte responses: 4. Original captures and parent manifests are preserved. Only ordinary same-URL attempts were made; HTTP refusals are not retried.

Unresolved primary collection windows: None remain in this batch.

Outstanding auxiliary audit stocks: 1 (FORTIS).

## Artifacts and next work

Evidence in outputs/bse-expansion-v11: original collection and mapping/batch plans, optional source_review_resolution with retry captures and parent-hashed manifest, coverage CSV/JSON, raw/source/storage/preservation audits, replay, site verification, next_batch_plan and final status. Immutable raw bytes remain under data/public_collection/objects/.

Continue bounded historical expansion at the saved horizon. 211 mapped histories have pending windows; six unmatched records and historical-code/original-listing/pre-1991 gaps remain separate work. One collection milestone remains open; four original research milestones remain deferred.

Persistent auxiliary audit queue: data/public_collection/source_audit_reviews.json retains the Fortis check independently of the primary download queue.
