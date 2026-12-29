# Earlier calendar collection and measured progress

30 November 2026. Collection/provenance only; no strategies or price adjustments.

## Completed in this pass

Collected and checked 12 additional NSE-authored or NSE Clearing circulars supporting the 2024 and 2025 capital-market calendar. Added 44 dated notice records to the existing registry: 25 for 2024 and 19 for 2025. Together with 2026, the loader now handles 65 dated records across three years.

| Calendar year | Closed dates in registry | Special-open dates | Observed market dates compared | Unmatched dates |
|---|---:|---:|---:|---:|
| 2024 | 21 | 4 | 249 | 0 |
| 2025 | 17 | 2 | 249 | 0 |
| 2026, through 27 November | 19 | 2 | 224 | 0 |
| Total | 57 | 8 | 722 | 0 |

Closed-date counts include named weekend holidays; they are not counts of every closed weekend. Special-open records include weekday Muhurat sessions, which must not be treated as all-day closures merely because they appear in an annual holiday table. The comparison uses the union of observed NSE dates, not a claim of complete daily coverage for every stock.

Source registries are `data/public_collection/calendar_evidence/nse_cm_2024.json` and `nse_cm_2025.json`. They use the existing collection calendar loader; no production code change was needed. The previously implemented checksum, scope, provenance, conflict and duplicate-date guards remain active.

## Source qualifications

2024 evidence covers annual circular CMTR59722, three additional closure notices, the January/March/May weekend sessions and Muhurat trading. The January session notice MSD60340 explicitly withdraws earlier scheduling communications; the registry records the live date without reusing the withdrawn session timetable. The March source MSD60942 is a dated reminder of the live session. The 2025 evidence covers CMTR65587, the Budget session CMTR65729 and Muhurat session CMTR70319.

The original exchange URL for CMTR60338 returned HTTP404. That failure remains in the source manifest and was not retried. A publicly indexed copy of the NSE-authored PDF was acquired from a third-party mirror; its printed date, reference and relevant page were checked visually. The separately acquired official NSE Clearing circular CMPT60343 corroborates the exchange references. The registry explicitly records the mirror hosting qualification; it does not claim an official-host checksum comparison was possible. The other 11 acquired documents came from exchange hosts.

All source bytes, capture timestamps and hashes are retained in `calendar_research`, with PDF copies, extracted text and relevant rendered pages under `outputs/nse-calendar-2024-2025-20261130/`. The annual tables were parsed with exact date and weekday checks. Relevant source pages were visually inspected before registration. These notices do not supply a settlement calendar or extend definitions to other exchanges/segments.

## Verification and data preservation

- **265 tests passed** on this run. No production code changed.
- Fourteen relevant PDF pages were rendered and inspected across the 12 acquired files.
- All 722 collected market dates match the request-candidate calendars after applying reviewed notices. There are no planned dates without a collected market date and no observed dates outside the reviewed plan for these periods.
- All 4,715,260 existing observation versions retain fingerprint `cfe06b71651556a21a9eb1e941ef541fb7f055f77ec853ee16fe3e1ab86a5012`.
- **No daily prices were added, filled, altered or removed.** The warehouse remains at 4,672,970 distinct series/period observations and 18,198 registered price-source payloads. Calendar documents are stored separately.

A matching date set is useful corroboration; it does not certify that every possible amendment was discovered or that current constituents traded throughout each year. Earlier calendars and instrument-level gaps remain qualified.

## Percentage remaining

The tracker is saved in `data/public_collection/collection_progress.json`.

| Measure | Completed | Remaining | Interpretation |
|---|---:|---:|---|
| Four declared collection milestones | 3 of 4 | **25% / 1 of 4** | Equal milestone count; not remaining effort or missing data |
| Calendar notice review within NSE warehouse years 1994–2026 | 3 of 33 years | 30 years / 90.91% | This calendar subtask only; not overall collection completion |
| Full since-inception price coverage | Not certified | **Not quantifiable yet** | Original listing/identity and expected observation totals remain unverified |
| Original research milestones | Deferred | 4 | Outside the current collection-only scope |

There is no defensible percentage for actual missing historical prices or remaining labour at present. The progress file therefore stores those figures as unknown rather than manufacturing a precision estimate. The 25% figure will change only when declared milestone acceptance changes; intermediate evidence work can progress while that milestone remains open.

Next: extend dated calendar evidence before 2024 and continue unresolved historical identifiers, excluded series and commodity quotation definitions. **One collection milestone remains open; four research milestones remain deferred.**
