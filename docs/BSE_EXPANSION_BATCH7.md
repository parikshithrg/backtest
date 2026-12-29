# BSE collection expansion — batch 7

26 November 2026. Public collection/storage only. Saved request cutoff: 24 November 2026. No engine, strategy or frontend changes.

## Results

| Measure | Result |
|---|---:|
| Additional priced BSE histories | 25 |
| Annual windows reviewed | 900 |
| Additional observations / source versions | 165,348 |
| Conflicting-date groups quarantined | 285 |
| Zero-byte review windows | 195 |
| Total BSE stocks | 161 |
| Total BSE observations | 1,184,273 |
| Warehouse distinct series/date observations | 3,406,468 |
| Warehouse observation source versions | 3,408,428 |
| Warehouse raw source payloads | 13,236 |
| Exact-mapped BSE histories pending | 334 |

Primary NSE population remains 500/501. BSE quotes remain separate. Current-ISIN matching does not establish historical economic continuity or adjustment factors; since-inception coverage remains uncertified. Empty responses are source-review evidence, not proof of nontrading. No conflicting price was selected or filled.

## New histories

| Symbol | First returned BSE date | Latest returned date | Observations |
|---|---|---|---:|
| ACC | 1991-01-02 | 2026-11-23 | 8,684 |
| AIAENG | 2005-12-14 | 2026-11-23 | 5,188 |
| ANANTRAJ | 1991-01-02 | 2026-11-23 | 7,036 |
| APARINDS | 1999-10-11 | 2026-11-23 | 6,681 |
| ASTRAL | 2007-03-20 | 2026-11-23 | 4,871 |
| BAJAJFINSV | 2008-05-26 | 2026-11-23 | 4,582 |
| BAJAJHLDNG | 1991-01-02 | 2026-11-23 | 8,707 |
| CCL | 1995-05-22 | 2026-11-23 | 6,713 |
| CYIENT | 1997-09-25 | 2026-11-23 | 7,174 |
| DEEPAKFERT | 1991-01-02 | 2026-11-23 | 7,773 |
| GLENMARK | 2000-02-10 | 2026-11-23 | 6,630 |
| HAVELLS | 1994-02-08 | 2026-11-23 | 7,646 |
| HBLENGINE | 1992-07-20 | 2026-11-23 | 8,267 |
| J&KBANK | 1998-08-03 | 2026-11-23 | 6,969 |
| LICHSGFIN | 1995-05-02 | 2026-11-23 | 7,608 |
| NAUKRI | 2006-11-21 | 2026-11-23 | 4,952 |
| PGEL | 2011-09-26 | 2026-11-23 | 3,734 |
| POLYMED | 1996-06-03 | 2026-11-23 | 5,701 |
| REDINGTON | 2007-02-15 | 2026-11-23 | 4,898 |
| RHIM | 2012-03-09 | 2026-11-23 | 3,642 |
| SAIL | 1995-05-05 | 2026-11-23 | 7,789 |
| SOLARINDS | 2006-04-03 | 2026-11-23 | 5,110 |
| TATAPOWER | 1991-01-02 | 2026-11-23 | 8,695 |
| THERMAX | 1995-05-02 | 2026-11-23 | 7,624 |
| TMPV | 1991-01-02 | 2026-11-23 | 8,674 |

## Verification

- Independent raw verification passed 900 windows / 165,348 priced observations, including 285 quarantined conflicting-date groups and 195 zero-byte cases. Retained OHLC-range flags: 0.
- Annual-2000 versus two half-year requests: 16 nonempty matches; 9 both-empty review cases (AIAENG, ASTRAL, BAJAJFINSV, NAUKRI, PGEL, POLYMED, REDINGTON, RHIM, SOLARINDS).
- Direct-current-code archive comparison: 45 bhavcopy OHLCV matches; 5 unavailable comparisons. Missing comparisons are not counted as matches. Full details remain in source_comparisons.json.
- Full integrity check passed 13,236 source hashes and 3,408,428 payload hashes, SQLite integrity and source references.
- All 3,243,080 previous BSE/NSE/macro observation versions remained unchanged. Ordered identity/payload fingerprint: `f778a46b346469b8791ee848f706e70df8a2471a207d7fb4363c0b0a8bc8af8f`.
- Full cached replay inserted zero observations and had zero failures.
- Live collection API HTTP 200; TATAPOWER CSV export 8,695 rows with BSE provenance. Primary NSE population unchanged.
- Implementation unchanged. The previous 222-test implementation suite was not rerun for this data-only batch; the audits above were run against this batch.

These checks verify reproduction, storage and sampled BSE publication consistency. They do not independently certify every price, complete historical calendars, original listing coverage or economic continuity.

## Artifacts and next step

`outputs/bse-expansion-v6/` preserves the collection/mapping/batch plans, source captures, coverage CSV/JSON, independent raw/source/storage checks, prior-data fingerprints, cached replay, site verification and next-batch plan. The original LICHSGFIN 2009 read timeout is retained in collection_result.json. One ordinary same-batch resume completed the timed-out and unattempted windows; resolved_manifest.json fingerprints both attempts and retains original successful windows. No refusal response was retried. Original raw sources remain immutable in data/public_collection/objects/.

Continue the next 25 pending exact-current-ISIN histories at the saved horizon. 334 mapped BSE histories remain, alongside six unmatched membership records and old-code/original-listing/pre-1991 gaps. One collection milestone remains open; four original research milestones remain deferred.
