# BSE collection expansion — batch 9

26 November 2026. Public collection/storage only. Saved requested cutoff 24 November 2026. No engine, strategy or frontend changes.

## Results

| Measure | Result |
|---|---:|
| Selected histories | 25 |
| New priced BSE stocks | 24 |
| Existing history resumed | 1 |
| Captured annual windows audited | 900 |
| Additional observations / source versions | 50,467 |
| Conflicting-date groups quarantined | 0 |
| Zero-byte review windows | 669 |
| Unresolved request windows | 0 |
| Total priced BSE histories | 210 |
| Total BSE observations | 1,383,777 |
| Warehouse distinct series/date observations | 3,605,972 |
| Warehouse observation source versions | 3,607,932 |
| Warehouse source payloads | 14,097 |
| Histories with pending download windows | 285 |

Mapped BSE download-window processing is now **210/495 (42.4%)** complete; **57.6%** have pending windows. This measures request processing, not verified since-inception history. Primary NSE priced population remains 500/501.

The 25 selected histories include previously priced AAVAS and 24 new stocks. AAVAS's previously failed 2013 window now returns zero bytes and remains review evidence; no pre-listing or missing price was invented. Empty requests do not certify nontrading or original listing dates. BSE and NSE remain separate; current-ISIN identity does not prove historical economic continuity or adjustment factors.

## Selected histories

| Symbol | First returned BSE date | Latest returned date | Stored observations |
|---|---|---|---:|
| AAVAS | 2018-10-08 | 2026-11-23 | 2,015 |
| ABCAPITAL | 2017-09-01 | 2026-11-23 | 2,287 |
| ABDL | 2024-07-02 | 2026-11-23 | 595 |
| ABSLAMC | 2021-10-11 | 2026-11-23 | 1,270 |
| ACE | 2006-09-26 | 2026-11-23 | 4,995 |
| ACMESOLAR | 2024-11-13 | 2026-11-23 | 502 |
| ACUTAAS | 2021-09-14 | 2026-11-23 | 1,289 |
| ADANIENSOL | 2015-07-31 | 2026-11-23 | 2,802 |
| ADANIGREEN | 2018-06-18 | 2026-11-23 | 2,090 |
| ADANIPORTS | 2007-11-27 | 2026-11-23 | 4,703 |
| ADANIPOWER | 2009-08-20 | 2026-11-23 | 4,280 |
| AEGISVOPAK | 2025-06-02 | 2026-11-23 | 368 |
| AETHER | 2022-06-03 | 2026-11-23 | 1,110 |
| AFCONS | 2024-11-04 | 2026-11-23 | 509 |
| AFFLE | 2019-08-08 | 2026-11-23 | 1,808 |
| AIIL | 2015-06-11 | 2026-11-23 | 2,432 |
| AJANTPHARM | 2000-06-05 | 2026-11-23 | 6,581 |
| ALKEM | 2015-12-23 | 2026-11-23 | 2,705 |
| AMBER | 2018-01-30 | 2026-11-23 | 2,184 |
| ANANDRATHI | 2021-12-14 | 2026-11-23 | 1,227 |
| ANGELONE | 2020-10-05 | 2026-11-23 | 1,523 |
| ANTHEM | 2025-07-21 | 2026-11-23 | 333 |
| ANURAS | 2021-03-24 | 2026-11-23 | 1,405 |
| APTUS | 2021-08-24 | 2026-11-23 | 1,303 |
| ASTERDM | 2018-02-26 | 2026-11-23 | 2,166 |

## Verification

- Independent raw audit passed 900 captured windows and 52,482 priced rows, including 0 conflicting-date groups and 669 zero-byte review windows. OHLC-range flags in audited rows: 0.
- The 52,482 audited priced rows include 2,015 existing AAVAS rows; 50,467 observations were newly inserted.
- Original/later capture preservation verified all 12 references across six recovery attempts by hash and request URL (retry_capture_verification.json).
- Annual-2000 versus two half-year requests: 1 nonempty matches; 24 both-empty review cases (AAVAS, ABCAPITAL, ABDL, ABSLAMC, ACE, ACMESOLAR, ACUTAAS, ADANIENSOL, ADANIGREEN, ADANIPORTS, ADANIPOWER, AEGISVOPAK, AETHER, AFCONS, AFFLE, AIIL, ALKEM, AMBER, ANANDRATHI, ANGELONE, ANTHEM, ANURAS, APTUS, ASTERDM).
- Sampled BSE bhavcopy comparison: 27 OHLCV matches; 23 unavailable comparisons, not counted as matches. Source comparisons are within BSE publications, not independent-provider certification.
- Storage checks passed 14,097 raw hashes and 3,607,932 stored payload hashes, SQLite integrity and source references.
- All 3,557,465 previous observation versions, including existing AAVAS, remained unchanged. Fingerprint over ordered identity/payload hashes for rows through pre-run rowid 3557465: `ae86a2751f95ead4ba7c07334b70f1cdbc6ffb4d4f935c4217329d520024bc2e`. Count and fingerprint both match the pre-run baseline.
- Cached replay of 25 stocks inserted zero observations with zero failures.
- Local API HTTP200 shows 210 priced BSE histories; ADANIPORTS CSV export has 4,703 rows with BSE provenance. Primary NSE remains unchanged.
- No implementation changes. The prior 222-test suite was not rerun for this data-only batch; the audits above were run against current data.

These are source reproduction, preservation and sampled consistency checks. Full price accuracy, original listing coverage, all historical calendars and economic identity remain uncertified.

## Source exceptions

Initial request/parser exceptions: 6. Known moved-page recovery attempts: 6. Later zero-byte responses: 6. Original captures and parent manifests are preserved. Only ordinary same-URL attempts were made; HTTP refusals are not retried.

Unresolved windows: None remain in this batch.

## Artifacts and next work

Evidence in outputs/bse-expansion-v8: original collection and mapping/batch plans, optional source_review_resolution with retry captures and parent-hashed manifest, coverage CSV/JSON, raw/source/storage/preservation audits, replay, site verification, next_batch_plan and final status. Immutable raw bytes remain under data/public_collection/objects/.

Continue bounded historical expansion at the saved horizon. 285 mapped histories have pending windows; six unmatched records and historical-code/original-listing/pre-1991 gaps remain separate work. One collection milestone remains open; four original research milestones remain deferred.
