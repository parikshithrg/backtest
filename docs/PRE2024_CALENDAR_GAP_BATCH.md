# Pre-2024 calendar and historical-gap batch — 30 November 2026

Public-data collection and evidence only. No strategies or backtests were developed or run.

## Batch results

| Measure | Result |
|---|---:|
| Annual NSE CM notices acquired and activated in this batch | 12 years: 2012–2023 |
| Total years with reviewed notices | 15: 2012–2026 |
| Source-backed calendar events, including prior registries | 299 |
| Stored NSE market dates compared | 3,695 |
| Years with exact market-date agreement | 12 |
| Remaining date-level questions in covered years | 7 |
| Older years without notice review | 18: 1994–2011 |
| Open stock/date absences reconciled to prior raw evidence | 34,746 across 182 stocks |
| Prioritised symbol/task batches | 321 |
| New daily prices / stock gaps resolved this batch | 0 / 0 |

Annual notice coverage increased from 3/33 to 15/33 warehouse years (9.09% to 45.45%). **54.55% of calendar years lack notice review**, separate from the unresolved amendments/sessions within reviewed years. This is not a data-volume or effort percentage. Market-date agreement is not proof of per-stock completeness or exhaustive amendment history.

## Changes that make collection faster

- Collected twelve annual notices in one bounded batch with two HTTP workers and hash-verified cache reuse.
- Installed twelve source-backed registries used by the existing missing-archive planner. Confirmed closures suppress unnecessary requests; documented weekend sessions are retained.
- Applied primary notices for the November 2013 and June 2023 holiday shifts, 2014/2019 election closures and 2013/2020 special sessions. Annual originals and supersession lineage remain preserved.
- The initially missing 2023 amendment PDF was found in its published ZIP package. Preserved the original PDF404, ZIP bytes, extracted member, hashes and container relationship. No repeated failed URL request or access-denial bypass.
- Added `scripts/plan_historical_gap_batches.py`: it joins every currently open absence to already-verified NSE archive evidence and separate BSE availability. It produces an actionable queue rather than re-downloading unchanged archives. It excludes 2,830 anomalous quotes already retained in the earlier pass.

## Historical-gap work queues

These are mutually exclusive work categories; the ten excluded-series cases take precedence over their BSE availability category.

| Required evidence | Stock/date cases |
|---|---:|
| Dated cross-exchange issuer/ISIN continuity | 22,864 |
| Earlier archive or listing/dealings evidence | 11,867 |
| Historical trading-series definitions | 10 |
| Preserved BSE conflicting-date review | 5 |
| **Total open** | **34,746** |

All 34,746 cases matched prior verified raw-source evidence; zero unmatched tickets. The prior availability-only totals remain 22,868 BSE quotes, six quarantines and 11,872 no collected BSE row: the work queue separates ten historical-series cases from those totals. Neither an available BSE quote nor a listing date automatically resolves an NSE absence. No exchange splicing or fabricated prices.

Largest next unreviewed identity batches: NEULANDLAB 1,612 dates, BALKRISIND 1,522, GVT&D 1,491, HSCL 1,469 and ELECON 1,413. Existing targeted BEL/FORCEMOT/FACT/MINDACORP/TATACOMM investigations are linked so those reviews are not repeated wholesale.

## Seven remaining calendar questions within 2012–2026

| Year | Date(s) | Status |
|---|---|---|
| 2012 | January 7; March 3; April 28; September 8 | Stored weekend quotes; primary CM session notices not yet installed |
| 2014 | March 22 | Stored weekend quotes; primary CM session notice not yet installed |
| 2014 | April 24 | Weekday candidate without stored quote; CM closure notice still needed (retrieved F&O notice cannot establish CM scope) |
| 2015 | February 28 | Stored weekend quotes; primary CM session notice not yet installed |

These dates are retained as unresolved evidence questions. Stored quotes were not deleted, and absence alone did not establish a holiday. Discovery leads for 2012 are retained in the follow-up list; published broker/news summaries are not automatically promoted into CM calendar rules.

## Verification

- All twelve annual PDFs acquired from the official NSE archive host; no annual mirror fallback needed.
- Verified source hashes, PDF signatures, exchange/segment, declared years, row dates and weekdays. Checked wrapped 2020 and 2022 rows against rendered pages before accepting them. Muhurat dates are explicitly marked open.
- Compared all fifteen calendar years against the distinct stored NSE market-date union. No active closure contradicts a stored observation.
- Sorted full observation fingerprint before/after is unchanged: 4,715,260 versions, SHA256 `cfe06b71651556a21a9eb1e941ef541fb7f055f77ec853ee16fe3e1ab86a5012`.
- Regression suite: 265 tests passed. Worklist join, uniqueness and category totals passed across all 34,746 open cases.

## Reproduce / next batches

Run from this project: `python3 scripts/plan_historical_gap_batches.py --output outputs/<new-run-directory>`.

Artifacts: `outputs/pre2024-calendar-gap-batch-20261130/verification.json`, `annual_review.json`, `gap_worklist.json`, `gap_batch_queue.csv`, `gap_queue_verification.json`, source captures, extracted text, rendered evidence pages and regression log. Active notice registries: `data/public_collection/calendar_evidence/nse_cm_2012.json` through `nse_cm_2026.json`.

Next: collect the seven primary CM date notices; batch the remaining 1994–2011 calendars; then process the highest-priority identity and series-definition tickets using fresh documentary evidence. No blind repeat of the previously verified price archives.

**Milestones remaining: one of four collection milestones (25% by milestone count); four research milestones deferred.** Missing-since-inception data and remaining effort percentages remain unknown.
