# Public collection batch — 1 December 2026

Continued public-data collection and validation only. No strategies or backtests were developed or run.

| Result | This batch |
|---|---:|
| NSE stock observations added for 30 November | 500 |
| Official NIFTY 500 index observations added | 1 |
| Numeric source fields independently reproduced | 3,004 |
| Historical calendar questions resolved | 2 |
| Automated tests passing | 267 |
| Total distinct warehouse series/period observations | 4,673,471 |
| Total preserved observation versions | 4,715,761 |
| Registered price-source payloads | 18,200 |

## Latest-session collection

The official NSE UDiFF archive for 30 November 2026 contains 3,790 source rows. The established eligibility parser matched all **500 priced constituent instruments** from the recorded NIFTY 500 membership snapshot, including exact-ISIN RR records. All 500 new stock rows have confirmed source ISIN matches. DUMMYHEG remains an unpriced placeholder in the 501-record snapshot.

The official NSE index response supplied one NIFTY 500 price-index OHLC row for 30 November. Actual payload dates, source hashes and capture URLs are retained in `results.json`. Every tracked NSE stock and the official index now reaches 30 November. This batch retains the previously recorded membership basis; it does not reconstruct historical index membership or certify a newly fetched December constituent list.

Other source cutoffs are unchanged: separate BSE histories end 23 November; futures and ECB references end 27 November; Fed references end 20 November; EIA oil spot ends 24 November; Perth chart series ends 26 November. Full series-by-series coverage is in `all_series_coverage.csv`. No missing prices were filled to make sources share a cutoff.

## Historical calendar progress

Collected original official HTML notices **NSE/CMTR/7351**, dated 5 April 2006, and **NSE/CMTR/7605**, dated 20 June 2006. They document live capital-market sessions on **29 April** and **25 June 2006** respectively. Raw HTML/captures, publication dates, event references and hashes are preserved. The previous 2006 registry is retained under `calendar_evidence/versions/` and linked by SHA256 from the updated registry.

All **250 stored 2006 market dates now reconcile exactly** with the source-backed request calendar. Across all nineteen reviewed years: **386 event records**, **4,684 observed market dates compared**, **15 exact year matches**, and **six unresolved date questions**.

| Remaining date | Evidence still required |
|---|---|
| 27 November 2008 | Primary CM closure notice |
| 30 April 2009 | Primary CM holiday amendment |
| 13 October 2009 | Primary CM holiday amendment |
| 22 March 2014 | Original CM special-session notice |
| 24 April 2014 | Primary CM closure notice |
| 28 February 2015 | Original CM live-session notice |

Annual notice coverage remains **19/33 warehouse years**. Fourteen years still need notice review: 1994–2005 and 2010–2011 (**42.42% of calendar years**). Neither this figure nor a calendar match establishes missing-price coverage, exhaustive amendment history or historical instrument identity. Older annual searches in this batch did not establish additional usable primary notices; no annual calendar was inferred from another segment or a secondary holiday list.

## Verification

- Independently reproduced all **501 new rows / 3,004 numeric cells** from the raw stock CSV and index JSON; exact stock symbol, ISIN, series and dates match.
- Full storage audit passed: **18,200 raw price-source payloads** and **4,715,761 stored payload hashes**, SQLite integrity and source references; zero errors.
- All **4,715,260 earlier source versions** retain their prior sorted fingerprint `cfe06b71651556a21a9eb1e941ef541fb7f055f77ec853ee16fe3e1ab86a5012`.
- Four complete all-version exports checked: Reliance, BEL, BAGMANE and the official NIFTY 500 index.
- Cached importer replay: **zero inserts, zero network requests**.
- **267 tests passed**. Calendar hash, scope and observed-closure-conflict guards passed across all nineteen active registries.

No production code changes were necessary in this batch. No site restart or browser rendering check is claimed. Source reproduction supports collection consistency; it does not certify full economic continuity or independent exchange-price accuracy.

## Remaining work

The previous historical-gap inventory remains **34,746 unresolved stock/date absences across 182 stocks**. This latest-session addition closes none of those old gaps. Continue the six dated calendar notices, fourteen older annual calendars, historical issuer/ISIN/series evidence and unresolved commodity source definitions. Do not repeat unchanged verified price archives without a new recovery basis.

**One of four collection milestones remains: 25% by milestone count. Four research milestones remain deferred.** Missing-since-inception data and remaining effort percentages remain unknown.

Evidence directory: `outputs/collection-batch-20261201/` — baseline, source manifests, membership basis, coverage inventories, field comparisons, preservation/storage checks, cached replay, calendar review and test log. Frozen scripts should not be rerun over their saved evidence.
