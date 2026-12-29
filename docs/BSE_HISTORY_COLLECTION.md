# Separate BSE history collection

25 November 2026. Collection/storage only; no strategies or backtest-engine work.

Follow-up: [batch 2](BSE_EXPANSION_COLLECTION.md) subsequently added 25 histories. The figures below describe this original eleven-stock snapshot.

## Collected batch

Collected **83,702 daily BSE observations across 11 current NIFTY 500 instruments**, selected for the largest unexplained NSE observation gaps, plus Reliance. The BSE public year selector starts at 1991. Actual first returned dates vary; they are not IPO dates or proof of complete inception coverage.

| NSE-linked symbol | BSE code | First collected BSE date | Latest BSE date | Observations |
|---|---|---|---|---:|
| FORCEMOT | 500033 | 1992-03-02 | 2026-11-23 | 6,975 |
| HSCL | 500184 | 1995-05-02 | 2026-11-23 | 7,266 |
| HINDZINC | 500188 | 1995-05-02 | 2026-11-23 | 7,604 |
| RELIANCE | 500325 | 1991-01-02 | 2026-11-23 | 8,475 |
| BALKRISIND | 502355 | 1991-01-02 | 2026-11-23 | 8,017 |
| ELECON | 505700 | 1991-01-09 | 2026-11-23 | 8,132 |
| GABRIEL | 505714 | 1991-01-25 | 2026-11-23 | 7,773 |
| TIMKEN | 522113 | 1992-03-25 | 2026-11-23 | 8,444 |
| GVT&D | 522275 | 1995-01-19 | 2026-11-23 | 7,794 |
| NEULANDLAB | 524558 | 1994-07-05 | 2026-11-23 | 7,732 |
| FACT | 590024 | 2004-10-04 | 2026-11-23 | 5,490 |

The warehouse now holds **2,305,897 distinct series/date observations**, **2,307,857 source versions** and **8,515 source payloads**. Existing NSE and macro observations were not replaced. NSE constituent coverage remains **500 priced instruments from 501 official records**. The original 34,746 NSE reference-date absences remain recorded. Separate BSE quotes are available on 15,175 of those stock/date pairs; they were not inserted into NSE series.

## Official sources and instrument identity

BSE's own public site scripts and configuration identify its [stock-price history page](https://www.bseindia.com/markets/equity/EQReports/StockPrcHistori.html), the `StockPriceCSVDownload/w` API, `ListofScripData/w` master and `CreateSPCYear/w` year selector. Source page, scripts, configuration and retrieval metadata are preserved under `data/public_collection/bse_research/`, with discovery captures in `outputs/bse-source-v1/`.

The active-equity master provides **495 unique exact current-ISIN mappings** from the 501 current NSE membership records. BSE, BAGMANE, BIRET, CDSL, DUMMYHEG and EMBASSY have no exact match in this particular BSE master response; no name-based guesses were made. All 495 links passed an independent exact-ISIN/code check against the preserved master. Only the eleven selected instruments were price-collected in this batch.

Current master identity does not prove historical code continuity after restructurings or security changes. Every BSE observation carries `current_master_isin_link_historical_code_continuity_unverified`. The history CSV itself contains no historical symbol or ISIN column: the request code identifies the requested series; the stored `raw_symbol` is the ticker from the current BSE master, explicitly qualified by `raw_symbol_basis=current_BSE_master_ticker_not_a_price_CSV_field` in series metadata and CSV exports. No historical ISIN was fabricated.

BSE series IDs use `BSE:<code>`, native INR/share prices and a separate asset category. The site shows them in **BSE stock histories**; they do not inflate the NSE constituent count. Downloads include exchange, code, related NSE series, source URL/checksum and identity qualifications. No NSE/BSE price splicing, corporate-action adjustments, resampling or price filling occurred.

## Source exceptions retained

All **396 annual request windows** were captured and reviewed. Thirty-two returned HTTP 200 with zero bytes. They remain explicitly labelled `ZERO_BYTES_REQUIRES_REVIEW`, with no invented quotes and no assertion of nontrading.

Eleven annual downloads contained **270 conflicting stock/date groups**. Every competing variant remains in the original CSV and a `BSE_CONFLICTING_DATE` issue record. All variants on those dates were withheld from normalised observations; the remaining unambiguous dates in those files were collected. No row was chosen because of its price, volume or apparent plausibility. Parser/schema failures are distinct from a truly header-only CSV.

Initial runs and exceptions remain in `outputs/bse-history-v1/` and `v2/`; the completed reviewed pass is `outputs/bse-history-v3/`. Subsequent cached replays inserted zero observations and reported no failures. Raw sources and old exception records were preserved.

## Verification

| Check | Observed result |
|---|---|
| Independent raw-value/request-identity comparison | All 83,702 priced observations and 396 windows checked; passed |
| Conflicting-date exclusion | All 270 groups retain every numeric variant as review evidence; none imported from the conflicting source/date |
| Annual versus two half-year windows for 2000 | 10 nonempty stock histories match exactly; one empty pair remains review |
| Separate BSE bhavcopy publications | All 22 stock/date comparisons match on OHLC and volume (2 January 2007 and 23 November 2026) |
| Warehouse raw files, payload hashes, SQLite/source references | 8,515 sources and 2,307,857 observation versions checked; passed |
| Project tests | 208 passed |
| Cached replay | Zero duplicate inserts; zero failures |
| Site/API/download | Separate BSE table and unchanged 500/501 NSE count verified; Reliance BSE CSV contains 8,475 rows and exchange/provenance columns |

The two BSE publications are from the same exchange. These checks establish reproduction and sampled publication consistency, not universal provider accuracy, economic continuity, calendar completeness or a trading edge.

Evidence: [coverage summary](../outputs/bse-history-v3/coverage_summary.csv), [mapping plan](../outputs/bse-history-v3/mapping_plan.json), [mapping verification](../outputs/bse-history-v3/mapping_verification.json), [window manifest](../outputs/bse-history-v3/collection_result.json), [independent raw verification](../outputs/bse-history-v3/raw_verification.json), [partition/bhavcopy checks](../outputs/bse-history-v3/source_comparisons.json), [storage verification](../outputs/bse-history-v3/storage_integrity.json).

## Dated listing evidence

Force Motors' [company filing and attached NSE/CML/60618 circular](https://www.forcemotors.com/wp-content/uploads/2025/08/Reg.-30_Listing-of-shares-on-NSE_13.02.2024.pdf) confirm admission from **14 February 2024**, matching the current security master. The notice does not establish the status of earlier archived quote segments; those remain unverified. Original notice bytes are preserved under `data/public_collection/listing_evidence/` and the claim is recorded in `outputs/bse-source-v1/force_listing_notice.json`.

## Repeat/use

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_bse_history.py --symbols 'RELIANCE,FORCEMOT' --output outputs/bse-history-next
python3 scripts/verify_bse_collection.py --manifest outputs/bse-history-next/collection_result.json --output outputs/bse-history-next/raw_verification.json
```

Reuse cached captures by default; `--refresh` retrieves new source versions. Each request is bounded to one calendar year; default cutoff is yesterday in India. A network refusal/rate limit stops collection rather than being bypassed. Use a fresh output folder to retain earlier run evidence. For backup, include the whole public collection root and reused `data/raw/RELIANCE/` archives, not just SQLite. Supporting notices and comparison downloads are retained outside the warehouse's source count.

Next: extend the batch to more exact-ISIN-mapped constituents and investigate older BSE codes, original listing dates and pre-1991 sources. One collection milestone remains open. Four original research milestones remain deferred.
