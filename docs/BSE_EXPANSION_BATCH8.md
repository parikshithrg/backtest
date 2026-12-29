# BSE collection expansion — batch 8

26 November 2026. Public collection/storage only. Saved request cutoff: 24 November 2026. No engine, strategy or frontend changes.

## Results

| Measure | Result |
|---|---:|
| Additional priced BSE histories | 25 |
| Annual windows reviewed | 899 |
| Additional observations / source versions | 149,037 |
| Conflicting-date groups quarantined | 328 |
| Zero-byte review windows | 260 |
| Total BSE stocks | 186 |
| Total BSE observations | 1,333,310 |
| Warehouse distinct series/date observations | 3,555,505 |
| Warehouse observation source versions | 3,557,465 |
| Warehouse raw source payloads | 13,875 |
| Exact-mapped BSE histories pending | 310 |

Primary NSE population remains 500/501. BSE quotes remain separate. Current-ISIN matching does not establish historical economic continuity or adjustment factors; since-inception coverage remains uncertified. Empty responses are source-review evidence, not proof of nontrading. No conflicting price was selected or filled.

## New histories

| Symbol | First returned BSE date | Latest returned date | Observations |
|---|---|---|---:|
| 360ONE | 2019-09-19 | 2026-11-23 | 1,779 |
| AADHARHFC | 2024-05-15 | 2026-11-23 | 628 |
| AAVAS | 2018-10-08 | 2026-11-23 | 2,015 |
| ABBOTINDIA | 1992-03-02 | 2026-11-23 | 7,565 |
| ECLERX | 2007-12-31 | 2026-11-23 | 4,678 |
| EMAMILTD | 1995-10-16 | 2026-11-23 | 5,835 |
| GAIL | 1997-05-19 | 2026-11-23 | 7,316 |
| GMDCLTD | 1998-01-05 | 2026-11-23 | 7,163 |
| GODREJIND | 1995-05-02 | 2026-11-23 | 7,494 |
| GRANULES | 2002-12-19 | 2026-11-23 | 5,945 |
| IFCI | 1995-05-05 | 2026-11-23 | 7,811 |
| KEI | 1995-04-18 | 2026-11-23 | 6,097 |
| KPRMILL | 2007-08-28 | 2026-11-23 | 4,757 |
| LTFOODS | 2006-12-18 | 2026-11-23 | 4,937 |
| MOTILALOFS | 2007-09-11 | 2026-11-23 | 4,754 |
| MRPL | 1995-05-05 | 2026-11-23 | 7,815 |
| NAVINFLUOR | 2003-09-30 | 2026-11-23 | 5,750 |
| PFOCUS | 2006-06-20 | 2026-11-23 | 5,062 |
| PHOENIXLTD | 1995-10-12 | 2026-11-23 | 6,315 |
| SBIN | 1995-05-05 | 2026-11-23 | 7,651 |
| TATAELXSI | 1995-05-02 | 2026-11-23 | 7,617 |
| TATASTEEL | 1991-01-02 | 2026-11-23 | 8,656 |
| WELSPUNLIV | 1992-01-16 | 2026-11-23 | 8,203 |
| WOCKPHARMA | 2000-02-21 | 2026-11-23 | 6,647 |
| ZYDUSLIFE | 2000-05-04 | 2026-11-23 | 6,547 |

## Verification

- Independent raw verification passed 899 windows / 149,037 priced observations, including 328 quarantined conflicting-date groups and 260 zero-byte cases. Retained OHLC-range flags: 0.
- Annual-2000 versus two half-year requests: 14 nonempty matches; 11 both-empty review cases (360ONE, AADHARHFC, AAVAS, ECLERX, EMAMILTD, GRANULES, KPRMILL, LTFOODS, MOTILALOFS, NAVINFLUOR, PFOCUS).
- Direct-current-code archive comparison: 44 bhavcopy OHLCV matches; 6 unavailable comparisons. Missing comparisons are not counted as matches. Full details remain in source_comparisons.json.
- Original/later capture preservation passed all 12 capture references across six recovery attempts; hashes and request URLs match. See retry_capture_verification.json.
- Full integrity check passed 13,875 source hashes and 3,557,465 payload hashes, SQLite integrity and source references.
- All 3,408,428 previous BSE/NSE/macro observation versions remained unchanged. Ordered identity/payload fingerprint: `da90d4b4e45385238b7ec4c5106f3ad92dd4d57bb6b50f4771bc3445482678a8`.
- Cached replay of the 24 stocks without unresolved requests inserted zero observations and had zero failures. AAVAS was excluded to avoid retrying its unresolved 2013 window again.
- Live collection API HTTP 200; SBIN CSV export 7,651 rows with BSE provenance. Primary NSE population unchanged.
- Implementation unchanged. The previous 222-test implementation suite was not rerun for this data-only batch; the audits above were run against this batch.

These checks verify reproduction, storage and sampled BSE publication consistency. They do not independently certify every price, complete historical calendars, original listing coverage or economic continuity.

## Artifacts and next step

`outputs/bse-expansion-v7/` preserves the collection/mapping/batch plans, source captures, coverage CSV/JSON, independent raw/source/storage checks, prior-data fingerprints, cached replay, site verification and next-batch plan. Six original moved-page HTML exceptions are retained in collection_result.json and initial_source_exception_captures.json. source_review_resolution preserves the original/later captures and parent-hashed resolved manifest. Five attempts returned zero bytes and remain review evidence. AAVAS 2013 still returned moved-page HTML after the one-attempt recovery; that source window remains unresolved, so 899 of 900 annual windows have captured price/empty results. No inferred prices or nontrading classification. Original raw sources remain immutable in data/public_collection/objects/.

Continue the next 25 pending exact-current-ISIN histories at the saved horizon. 310 mapped BSE histories have pending windows (including partially attempted AAVAS), alongside six unmatched membership records and old-code/original-listing/pre-1991 gaps. One collection milestone remains open; four original research milestones remain deferred.
