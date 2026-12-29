# Macro refresh and historical calendar expansion — 1 December 2026

Public-data collection, source evidence and validation only. No strategies, execution or backtests were developed or run.

| Measure | Result |
|---|---:|
| New annual-notice years collected | 11: 1997–2005, 2010–2011 |
| Years with accepted calendar evidence | 30/33; 1997 is partial |
| Years without accepted notices | 1994–1996 |
| Calendar event records | 558 |
| Distinct stored market dates compared | 7,439 |
| Years matching the observed market-date union exactly | 23 |
| Previously open six calendar questions resolved | 5 |
| Remaining calendar request-date differences, including newly reviewed years | 33 |
| New forex series/date observations | 4 |
| Total warehouse distinct series/period observations | 4,673,475 |
| Total stored observation versions | 4,776,609 |
| Price-source payloads | 18,210 |
| Automated tests passing | 269 |

## Faster primary-source discovery

The official public endpoint `https://www.nseindia.com/api/circulars?fromDate=DD-MM-YYYY&toDate=DD-MM-YYYY` returns historical circular metadata, including original download URLs. Nineteen bounded date ranges and two follow-up ranges were queried in two-worker batches. Returned range labels and each circular publication date were checked before document selection; metadata responses are preserved with hashes. Empty results are not proof that a notice never existed or that a year had no trading.

This method identified original links missed by general web searches. Older filenames and `fileDept` values are lowercase, and some metadata extension fields contain trailing whitespace. The downloaded native bytes and metadata are retained. Earlier uppercase-URL failures remain intact; no access denial was bypassed.

Collected seventeen initial original documents: eleven annual lists, five applicable session/amendment notices and one separately identified MF notice. Two further legacy amendments were retrieved. The MF circular `cmtr13198` is explicitly excluded from CM rules. The accepted CM October 2009 amendment is `cmtr13194`.

## Calendar findings and limits

Original evidence confirms the following previously unresolved dates:

| Date | Accepted primary CM notice | Decision |
|---|---|---|
| 30 April 2009 | NSE/cmtr/12236 | Parliamentary-election closure |
| 13 October 2009 | NSE/cmtr/13194 | Assembly-election closure |
| 22 March 2014 | NSE/CMTR/26045 | Special live BCP session |
| 24 April 2014 | NSE/CMTR/26360 | Parliamentary-election closure |
| 28 February 2015 | NSE/CMTR/28939 | Budget live session |

The **27 November 2008** closure still requires the original CM notice for installation. Secondary reports and an F&O notice were not silently promoted to CM authority.

Further source reconciliation:

- The 2000 annual list originally placed Bakri-Id on 16 March, conflicting with stored quotes. Original amendment `cmtr1525`, dated 14 March 2000, explicitly restores trading on 16 March and moves the closure to 17 March. It was applied before activating that year; no observed quote was removed.
- The 1997 source `cmtr0151` explicitly covers January through **2 October only**. Its fourth-quarter list remains missing. Separate `cmtr0178` confirms the additional 23 January closure. The year is recorded as partial, not a complete annual calendar.
- Several 1998–2000 documents contain separate trading and clearing-house annexures. Only the trading list was accepted. A clearing holiday does not establish a trading closure.
- Original typographical spellings such as “Thrusday” and “Ocober” are retained in source rows, with explicit spelling-only normalisations. Parsed numeric dates are checked against weekdays; dates were not tuned to match stored prices.

**Thirty years have notice evidence (90.91% of the 33-year scope), but that includes partial 1997.** Three years have no accepted notices and the late-1997 list still needs collection. This is separate from exhaustive amendment completeness or a percentage of missing prices.

Across all accepted years, no documented active closure conflicts with an observed NSE date. Twenty-three years reconcile exactly. The newly reviewed older years introduce 32 additional differences; resolving five old questions leaves **33 total date questions**. These comprise request candidates without observations and stored special-session dates still needing notice evidence. They are not automatically missing stock-price rows or invalid quotes.

## Native legacy evidence

The loader now supports explicitly declared Microsoft Write and Word compound-document originals, in addition to existing PDF and HTML sources. Every file requires its declared native signature and raw SHA256; a Word compound document must include its WordDocument stream. The loader reads no macros or document instructions and performs no rendering during collection.

Eight original legacy files were rendered locally with LibreOffice for reading. Original native files remain the authority; derived PDFs are clearly marked as inspection derivatives. Source extracts, 24 rendered pages, contact sheets and enlarged amendment pages are preserved. Source publication dates and publisher-index references remain separate from differing original printed reference styles.

The initial sandboxed rendering failed because of the local desktop configuration environment; a local headless rendering run completed successfully. No damaged rendering was used as accepted evidence.

## Commodity and forex refresh

| Feed | Latest stored date after this batch | Change |
|---|---|---|
| ECB EUR/INR and same-date USD/INR cross | 30 November 2026 | One new date in each series |
| Fed USD/INR and same-date EUR/INR cross | 23 November 2026 | One new date in each series |
| Five commodity futures series | 27 November 2026 | No later returned completed observations |
| EIA WTI / Brent daily spot | 24 November 2026 | No additional observations |

Total new series/date observations: **4**. There are **60,848 added source versions**, comprising four new periods and 60,844 refreshed versions of existing periods. Five futures fields changed on 27 November: volume only. Open/high/low/close are unchanged; old and new volumes are both retained. Neither refreshed metadata nor the requested cutoff is presented as a new price date.

Stocks and the official NIFTY 500 index remain through 30 November; separate BSE histories remain through 23 November. Monthly, annual and Perth histories were not refreshed or spliced in this batch.

## Verification

- All native sources are hash-checked; accepted calendar records have declared scope, publication dates, event provenance and date/weekday checks.
- The 2000 observed-closure conflict was resolved only after the original amendment was reviewed. Superseded registries are retained under `calendar_evidence/versions/` with linked hashes.
- **269 tests passed**, including legacy signature/hash/tampering checks and rejection of an unrelated compound file as a Word notice.
- Macro source reproduction, all affected exports and cached zero-insert/zero-network replay passed. ECB CSV/XML and EIA/FRED comparisons remain same-publisher/source consistency checks.
- Full price storage checks passed: **18,210 source payloads / 4,776,609 observation payloads**, SQLite integrity and source references; zero errors.
- All **4,715,761 prior observation versions** retain fingerprint `59bb258ccb7415f767b20981e77da8fa2dafcc653aeba657bb52bebf4fe3c21d`.

The older **34,746 stock/date absences across 182 stocks remain unresolved**; no historical price was manufactured or spliced. No browser check or site restart is claimed.

## Next work and milestone status

Use the dated circular API to collect the missing 1994–1996 notices, late-1997 list and the 33 request-date questions, including the original November 2008 closure. Continue ranked historical identity/series investigations and unresolved commodity definitions without re-downloading unchanged verified archives.

**One of four collection milestones remains: 25% by milestone count. Four research milestones remain deferred.** Missing-price and remaining-effort percentages remain unquantified.

Evidence directory: `outputs/macro-calendar-20261201/`, including API metadata captures, downloaded originals, rendered inspection copies, staged annual lists, amendment records, full calendar comparison, macro preservation/source/storage/export/replay checks, revision review and test log. Frozen run/activation scripts should not be rerun over their saved evidence.
