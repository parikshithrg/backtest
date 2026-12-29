# Older calendars and identity evidence, batch 2 — 30 November 2026

Public-data collection and validation only. No backtests or strategies were developed or run.

## Results

| Measure | Before | After |
|---|---:|---:|
| Warehouse years with annual NSE CM notices | 15/33 | 19/33 |
| Years without annual notice review | 18 | 14 |
| Source-backed calendar events | 299 | 384 |
| NSE market dates compared | 3,695 | 4,683 |
| Years matching market-date union exactly | 12 | 14 |
| Original seven session/closure questions still open | 7 | 3 |
| Regression tests passing | 265 | 267 |
| New daily prices / stock gaps closed | — | 0 / 0 |

Added official annual calendars for **2006, 2007, 2008 and 2009**. Calendar-year review coverage is **57.58%**; **42.42% of years remain without annual notice review** (1994–2005 and 2010–2011). This percentage is not remaining historical price data, effort or amendment completeness.

The newly reviewed years introduce five further date questions, so eight date-level questions remain across all nineteen reviewed years. No active documented closure contradicts a stored NSE observation. A market-date match does not establish per-stock completeness.

## Collection improvements

The existing calendar loader now accepts an explicitly declared `format: html` alongside its default PDF format. It verifies raw-file SHA256 and the declared format signature before applying events. Original HTML is retained; no conversion is passed off as an original exchange PDF. Unsupported formats, incorrectly declared files and tampered source bytes are rejected. Existing PDF behaviour is preserved.

This removes the PDF-only obstacle to older circulars. The annual sources are NSE CMTR6946 (2006), CMTR8182 (2007), CMTR9908 (2008), and CMTR11733 (2009), retrieved from their official HTML archive URLs. Parsed table rows are checked against their calendar year and weekday; Muhurat rows remain open. The unrelated 2008 mutual-fund circular CMTR9909 was not used as a CM calendar.

Original NSE capital-market circulars **CMTR19734, CMTR20063, CMTR20561 and CMTR21547** confirm 7 January, 3 March, 28 April and 8 September 2012 respectively. Those four date questions are closed. The prior 2012 registry bytes are preserved under `calendar_evidence/versions/`, with a SHA256 link in the updated registry.

Downloads used two-worker batches, bounded timeouts and hash-verified caches. Failed original annual-PDF URLs and unavailable broker mirrors remain in capture-attempt manifests; they were not repeatedly retried. Four official exchange annual reports were also collected as corroborating research. Their mixed cash/F&O chart notes have not been automatically promoted into additional CM notices.

## Remaining calendar questions

| Year | Dates | Required evidence |
|---|---|---|
| 2006 | 29 April; 25 June | Original CM special-session notices; stored weekend quotes retained |
| 2008 | 27 November | Dated primary closure notice; candidate has no stored observation |
| 2009 | 30 April; 13 October | Dated primary amendments; candidates have no stored observations |
| 2014 | 22 March | Original CM special-session notice; stored quotes retained |
| 2014 | 24 April | CM closure notice; the already retrieved F&O notice is insufficient for CM |
| 2015 | 28 February | Original CM live-session notice; stored quotes retained |

A missing observation alone was not treated as proof of closure. Existing archive failures and stored quotes remain unchanged.

## Highest-priority stock identity reviews

Two public issuer PDFs were acquired, hash checked, text extracted and the relevant pages visually inspected. Sidecar `identity_evidence/neuland_bkt_review_20261130.json` records the source captures, page locations, qualified claims and stored quote inventory.

| Stock | Findings | Still open |
|---|---|---:|
| NEULANDLAB | A 2017 issuer-hosted merger document describes a 1994 IPO and 2008 NSE listing, but prints BSE code 532406. The current exact-ISIN BSE master mapping is 524558. This is a preserved source/master contradiction requiring dated corroboration; no code was automatically replaced. | 1,645 stock/date absences |
| BALKRISIND | The issuer 2011–12 annual report links BSE502355, NSE BALKRISIND and ISIN INE787D01026 for that later period. This does not prove continuity across the earlier 1995–2009 gaps or establish the old/new ISIN transition. | 1,934 stock/date absences |

Read-only inventory verifies payload hashes for every stored NSE source version of these two stocks. There are 1,751 observed Neuland dates before its recorded formal NSE admission and 755 Balkrishna dates before its recorded formal admission. These quotes were not erased or automatically declared invalid: earlier dealings permission and formal listing are distinct. All **34,746 stock/date absences remain open**; alternate-exchange prices remain separate.

## Validation and preservation

- Source bytes/hashes, declared format, year, weekday and event provenance passed for all active registries.
- Full nineteen-year request-calendar comparison passed the no-observed-closure-conflict guard: 4,683 observed dates, fourteen exact year matches, eight questions retained.
- **267 tests passed**, including new HTML acceptance, raw-hash tampering and invalid/undeclared format rejection checks.
- Full sorted observation fingerprint unchanged: **4,715,260 source versions**, SHA256 `cfe06b71651556a21a9eb1e941ef541fb7f055f77ec853ee16fe3e1ab86a5012`.
- No prices added, changed, filled or spliced. Warehouse remains 4,672,970 distinct series/period observations.

Artifacts: `outputs/calendar-gap-batch2-20261130/verification.json`, `identity_review.json`, source/attempt manifests, raw extracts, rendered PDF pages, original registry version, baseline and regression log. Production change: `src/backtests/collection_calendar.py`; tests: `tests/test_collection_calendar.py`.

Next batches: remaining fourteen older calendars; the eight dated CM notices; dated Neuland BSE evidence and Balkrishna old/new ISIN transition, then the next highest-ranked identity cases. Reuse the existing 321-ticket gap queue rather than repeating already verified archive requests.

**One of four collection milestones remains — 25% by milestone count. Four research milestones remain deferred.** Missing-data and remaining-effort percentages are unknown.
