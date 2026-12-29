# NSE capital-market calendar evidence — 30 November 2026

Collection-request planning and source provenance only. No trading or simulation calendar was introduced.

## Collected notices

| Official circular | Issued | Retained evidence |
|---|---|---|
| NSE/CMTR/71775 | 12 December 2025 | Annual 2026 holiday list, including the weekend Muhurat footnote |
| NSE/CMTR/72260 | 12 January 2026 | Additional 15 January election holiday |
| NSE/CMTR/72349 | 16 January 2026 | Special live session on Sunday, 1 February |
| NSE/CMTR/76941 | 19 October 2026 | Special live session on Sunday, 8 November |

The four primary PDFs were downloaded unchanged, checksum-verified, extracted and visually inspected on the relevant pages. The annual notice supplies 15 weekday closures and four weekend holidays, one explicitly retaining a special trading session. With the election amendment, the registry contains **16 weekday closures, three other weekend closures and two special open dates**. Its 21 dated records retain their source references and publication dates.

Primary URLs: [annual holidays](https://archives.nseindia.com/content/circulars/CMTR71775.pdf), [election amendment](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf), [Budget session](https://nsearchives.nseindia.com/content/circulars/CMTR72349.pdf), [Muhurat session](https://nsearchives.nseindia.com/content/circulars/CMTR76941.pdf).

## Collection behaviour

`data/public_collection/calendar_evidence/nse_cm_2026.json` is a source-backed registry for NSE's capital-market segment. The collector's missing-archive planner reads these notices, excludes confirmed closed dates and includes documented special open dates even when they fall on weekends. Uncovered years retain the previous request heuristics; a weekday alone is not promoted to a certified trading date.

The loader rejects incorrect exchange/segment scope, mismatched source hashes, invalid dates, missing provenance and duplicate or conflicting date records. An observed archive conflicting with a closure stops that collection plan for source review; it does not delete observations. This registry is not used by the execution engine, does not infer settlement dates and does not apply to BSE, commodities or forex.

Known historical archive-request outcomes are preserved. The 24 November 2026 request remains recorded as HTTP 404/UNAVAILABLE, with the newly collected annual circular establishing that this date was a scheduled capital-market trading holiday. The planner no longer treats that documented closure as a date requiring another archive request. No price was manufactured or a prior error erased.

## Verification

| Check | Result |
|---|---:|
| Project tests | **265 passed** |
| Primary source documents verified | 4 |
| Dated notice records | 21 |
| Observed NSE market dates, 1 January–27 November 2026 | 224 |
| Collection candidates after applying reviewed notices | 224 |
| Planned dates with no collected NSE date | 0 |
| Observed dates outside the reviewed plan | 0 |
| Constituent series with observations on 1 February | 492 |
| Constituent series with observations on 8 November | 500 |
| Added or changed price observations | 0 |

This is a comparison of market-date sets, not a claim that every current stock has a quote on every date. Earlier IPOs, nontrading securities and other instrument-level gaps require their own evidence. Agreement with the reviewed notices does not certify that no other calendar amendment exists.

Six new tests cover holiday suppression, special Sunday inclusion, date cutoffs, uncovered years, source/schema/provenance failures, duplicate records and conflicts with observed archives. The collector integration fixture verifies that it requests a Sunday archive, skips a confirmed holiday and retains the original 404 record. No live archive requests were needed for this integration check.

The full 4,715,260-observation-version fingerprint remains `cfe06b71651556a21a9eb1e941ef541fb7f055f77ec853ee16fe3e1ab86a5012`. The warehouse still contains 4,672,970 distinct series/period observations and 18,198 registered price-source payloads. Calendar PDFs are stored separately in `calendar_research` and are not counted as prices. Source hashes and actual PDF row dates/weekday names were checked before registration.

## Remaining work

The historical AE-series searches did not produce a dated definition for the reviewed 1998 rows. They remain excluded; no current or unrelated debt/warrant definition was substituted. This pass instead resolved a concrete current archive-availability question and improved future collection requests.

The registry covers reviewed 2026 notices only. Earlier calendars, historical symbol/ISIN continuity, unexplained stock gaps, earlier unrestricted daily copper history and Perth mass-unit/time/aggregation questions remain open. No historical quote, price adjustment, strategy or Workspace 2.0 file was changed.

Artifacts: `outputs/nse-calendar-20261130/` contains four original PDFs, capture metadata, extracted text, rendered review pages, the registry builder, preservation/date-set comparisons and the test log. Preserve the frozen verification baseline rather than rerunning over its evidence files.

**One collection milestone remains open; four research milestones remain deferred.** Next: extend dated calendar evidence to older years and continue unresolved historical security/series definitions.
