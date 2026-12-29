# BSE collection expansion — batch 10

26 November 2026. Public collection/storage only. Saved requested cutoff 24 November 2026. No engine, strategy or frontend changes.

## Results

| Measure | Result |
|---|---:|
| Selected histories | 25 |
| New priced BSE stocks | 25 |
| Existing histories resumed | 0 |
| Captured annual windows audited | 900 |
| Additional observations / source versions | 86,824 |
| Conflicting-date groups quarantined | 81 |
| Zero-byte review windows | 524 |
| Unresolved request windows | 0 |
| Total priced BSE histories | 235 |
| Total BSE observations | 1,470,601 |
| Warehouse distinct series/date observations | 3,692,796 |
| Warehouse observation source versions | 3,694,756 |
| Warehouse source payloads | 14,473 |
| Histories with pending download windows | 260 |

Mapped BSE download-window processing is now **235/495 (47.5%)** complete; **52.5%** have pending windows. This measures request processing, not verified since-inception history. Primary NSE priced population remains 500/501.

The batch selects 25 previously unprocessed mapped BSE histories. No pre-listing or missing prices were invented. Empty requests do not certify nontrading or original listing dates. BSE and NSE remain separate; current-ISIN identity does not prove historical economic continuity or adjustment factors.

## Selected histories

| Symbol | First returned BSE date | Latest returned date | Stored observations |
|---|---|---|---:|
| ATGL | 2018-11-05 | 2026-11-23 | 1,996 |
| ATHERENERG | 2025-05-06 | 2026-11-23 | 387 |
| AUBANK | 2017-07-10 | 2026-11-23 | 2,324 |
| AVANTIFEED | 1994-07-22 | 2026-11-23 | 7,448 |
| AWL | 2022-02-08 | 2026-11-23 | 1,188 |
| AXISBANK | 1998-11-27 | 2026-11-23 | 6,957 |
| AZAD | 2023-12-28 | 2026-11-23 | 721 |
| BAJAJ-AUTO | 2008-05-26 | 2026-11-23 | 4,583 |
| BAJAJHFL | 2024-09-16 | 2026-11-23 | 543 |
| BANDHANBNK | 2018-03-27 | 2026-11-23 | 2,146 |
| BANKBARODA | 1997-02-24 | 2026-11-23 | 7,381 |
| BANKINDIA | 1997-05-05 | 2026-11-23 | 7,271 |
| BDL | 2018-03-23 | 2026-11-23 | 2,148 |
| BELRISE | 2025-05-28 | 2026-11-23 | 371 |
| BHARATCOAL | 2026-01-19 | 2026-11-23 | 210 |
| BHARTIARTL | 2002-02-18 | 2026-11-23 | 6,155 |
| BHARTIHEXA | 2024-04-12 | 2026-11-23 | 649 |
| BIOCON | 2004-04-07 | 2026-11-23 | 5,618 |
| BLS | 2016-09-08 | 2026-11-23 | 2,529 |
| BLUESTARCO | 1992-03-02 | 2026-11-23 | 7,604 |
| BRIGADE | 2007-12-31 | 2026-11-23 | 4,680 |
| CAMS | 2020-10-01 | 2026-11-23 | 1,524 |
| CANBK | 2002-12-23 | 2026-11-23 | 5,944 |
| CANHLIFE | 2025-10-17 | 2026-11-23 | 272 |
| CAPLIPOINT | 1995-02-07 | 2026-11-23 | 6,175 |

## Verification

- Independent raw audit passed 900 captured windows and 86,824 priced rows, including 81 conflicting-date groups and 524 zero-byte review windows. OHLC-range flags in audited rows: 0.
- Annual-2000 versus two half-year requests: 6 nonempty matches; 19 both-empty review cases (ATGL, ATHERENERG, AUBANK, AWL, AZAD, BAJAJ-AUTO, BAJAJHFL, BANDHANBNK, BDL, BELRISE, BHARATCOAL, BHARTIARTL, BHARTIHEXA, BIOCON, BLS, BRIGADE, CAMS, CANBK, CANHLIFE).
- Sampled BSE bhavcopy comparison: 33 OHLCV matches; 17 unavailable comparisons, not counted as matches. Source comparisons are within BSE publications, not independent-provider certification.
- Storage checks passed 14,473 raw hashes and 3,694,756 stored payload hashes, SQLite integrity and source references.
- All 3,607,932 previous observation versions, including all prior exchange histories, remained unchanged. Fingerprint over ordered identity/payload hashes for rows through pre-run rowid 3607932: `5d74e2dcdc86a22ddf6943c5a5b4fa449fbdae860644d0dfeeb184b40125cb13`. Count and fingerprint both match the pre-run baseline.
- Cached replay of 25 stocks inserted zero observations with zero failures.
- Local API HTTP200 shows 235 priced BSE histories; AXISBANK CSV export has 6,957 rows with BSE provenance. Primary NSE remains unchanged.
- No implementation changes. The prior 222-test suite was not rerun for this data-only batch; the audits above were run against current data.

These are source reproduction, preservation and sampled consistency checks. Full price accuracy, original listing coverage, all historical calendars and economic identity remain uncertified.

## Source exceptions

Initial request/parser exceptions: 6. Known moved-page recovery attempts: 6. Later zero-byte responses: 5. Original captures and parent manifests are preserved. Only ordinary same-URL attempts were made; HTTP refusals are not retried.

Bank of Baroda's 2000 recovery returned 249 valid priced rows. The other five later responses returned zero bytes and remain source-review evidence. All 12 original/later capture references passed checksum and same-request-URL verification in retry_capture_verification.json.

Unresolved windows: None remain in this batch.

## Artifacts and next work

Evidence in outputs/bse-expansion-v9: original collection and mapping/batch plans, optional source_review_resolution with retry captures and parent-hashed manifest, coverage CSV/JSON, raw/source/storage/preservation audits, replay, site verification, next_batch_plan and final status. Immutable raw bytes remain under data/public_collection/objects/.

Continue bounded historical expansion at the saved horizon. 260 mapped histories have pending windows; six unmatched records and historical-code/original-listing/pre-1991 gaps remain separate work. One collection milestone remains open; four original research milestones remain deferred.
