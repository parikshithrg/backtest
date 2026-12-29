# BSE collection expansion — batch 11

26 November 2026. Public collection/storage only. Saved requested cutoff 24 November 2026. No engine, strategy or frontend changes.

## Results

| Measure | Result |
|---|---:|
| Selected histories | 25 |
| New priced BSE stocks | 25 |
| Existing histories resumed | 0 |
| Captured annual windows audited | 899 |
| Additional observations / source versions | 87,747 |
| Conflicting-date groups quarantined | 125 |
| Zero-byte review windows | 512 |
| Unresolved request windows | 1 |
| Total priced BSE histories | 260 |
| Total BSE observations | 1,558,348 |
| Warehouse distinct series/date observations | 3,780,543 |
| Warehouse observation source versions | 3,782,503 |
| Warehouse source payloads | 14,860 |
| Histories with pending download windows | 236 |

Mapped BSE download-window processing is now **259/495 (52.3%)** complete; **47.7%** have pending windows. This measures request processing, not verified since-inception history. Primary NSE priced population remains 500/501.

The batch selects 25 previously unprocessed mapped BSE histories. No pre-listing or missing prices were invented. Empty requests do not certify nontrading or original listing dates. BSE and NSE remain separate; current-ISIN identity does not prove historical economic continuity or adjustment factors.

## Selected histories

| Symbol | First returned BSE date | Latest returned date | Stored observations |
|---|---|---|---:|
| CARTRADE | 2021-08-20 | 2026-11-23 | 1,305 |
| CASTROLIND | 1991-01-03 | 2026-11-23 | 8,695 |
| CEATLTD | 1991-01-02 | 2026-11-23 | 8,620 |
| CENTRALBK | 2007-08-21 | 2026-11-23 | 4,772 |
| CHAMBLFERT | 1995-05-02 | 2026-11-23 | 7,614 |
| CHOICEIN | 1996-01-15 | 2026-11-23 | 5,670 |
| CHOLAHLDNG | 1991-01-02 | 2026-11-23 | 8,454 |
| CLEAN | 2021-07-19 | 2026-11-23 | 1,327 |
| CLEANMAX | 2026-03-02 | 2026-11-23 | 180 |
| CMPDI | 2026-03-30 | 2026-11-23 | 162 |
| COALINDIA | 2010-11-04 | 2026-11-23 | 3,979 |
| COCHINSHIP | 2017-08-11 | 2026-11-23 | 2,300 |
| COFORGE | 2004-08-30 | 2026-11-23 | 5,517 |
| COHANCE | 2020-03-09 | 2026-11-23 | 1,665 |
| COLPAL | 1991-01-03 | 2026-11-23 | 8,696 |
| CONCORDBIO | 2023-08-18 | 2026-11-23 | 810 |
| CPPLUS | 2025-08-05 | 2026-11-23 | 322 |
| CRAFTSMAN | 2021-03-25 | 2026-11-23 | 1,404 |
| CREDITACC | 2018-08-23 | 2026-11-23 | 2,044 |
| CROMPTON | 2016-05-13 | 2026-11-23 | 2,611 |
| CUPID | 1995-07-25 | 2026-11-23 | 6,005 |
| DALBHARAT | 2018-12-26 | 2026-11-23 | 1,950 |
| DATAPATTNS | 2021-12-24 | 2026-11-23 | 1,219 |
| DELHIVERY | 2022-05-24 | 2026-11-23 | 1,118 |
| DEVYANI | 2021-08-16 | 2026-11-23 | 1,308 |

## Verification

- Independent raw audit passed 899 captured windows and 87,747 priced rows, including 125 conflicting-date groups and 512 zero-byte review windows. OHLC-range flags in audited rows: 0.
- Annual-2000 versus two half-year requests: 7 nonempty matches; 18 both-empty review cases (CARTRADE, CENTRALBK, CLEAN, CLEANMAX, CMPDI, COALINDIA, COCHINSHIP, COFORGE, COHANCE, CONCORDBIO, CPPLUS, CRAFTSMAN, CREDITACC, CROMPTON, DALBHARAT, DATAPATTNS, DELHIVERY, DEVYANI).
- Sampled BSE bhavcopy comparison: 33 OHLCV matches; 17 unavailable comparisons, not counted as matches. Source comparisons are within BSE publications, not independent-provider certification.
- Storage checks passed 14,860 raw hashes and 3,782,503 stored payload hashes, SQLite integrity and source references.
- All 3,694,756 previous observation versions, including all prior exchange histories, remained unchanged. Fingerprint over ordered identity/payload hashes for rows through pre-run rowid 3694756: `5f3c193dc6343cc148030bfcc400677f4cbcd033dfd78f7426c428f0085ee2f6`. Count and fingerprint both match the pre-run baseline.
- Cached replay of 24 stocks inserted zero observations with zero failures. DATAPATTNS was excluded from replay to avoid another attempt on its unresolved 2013 window.
- Local API HTTP200 shows 260 priced BSE histories; CASTROLIND CSV export has 8,695 rows with BSE provenance. Primary NSE remains unchanged.
- No implementation changes. The prior 222-test suite was not rerun for this data-only batch; the audits above were run against current data.

These are source reproduction, preservation and sampled consistency checks. Full price accuracy, original listing coverage, all historical calendars and economic identity remain uncertified.

## Source exceptions

All six original/later capture references passed checksum and same-request-URL verification (retry_capture_verification.json).

Initial request/parser exceptions: 3. Known moved-page recovery attempts: 3. Later zero-byte responses: 2. Original captures and parent manifests are preserved. Only ordinary same-URL attempts were made; HTTP refusals are not retried.

Unresolved windows: DATAPATTNS 2013: BSE response is not the expected price CSV

## Artifacts and next work

Evidence in outputs/bse-expansion-v10: original collection and mapping/batch plans, optional source_review_resolution with retry captures and parent-hashed manifest, coverage CSV/JSON, raw/source/storage/preservation audits, replay, site verification, next_batch_plan and final status. Immutable raw bytes remain under data/public_collection/objects/.

Continue bounded historical expansion at the saved horizon. 236 mapped histories have pending windows; six unmatched records and historical-code/original-listing/pre-1991 gaps remain separate work. One collection milestone remains open; four original research milestones remain deferred.
