# BSE collection expansion — batch 4

26 November 2026. Public-data collection/storage only. Historical request cutoff: **24 November 2026**. No strategies or backtest-engine work.

Follow-up: [batch 5](BSE_EXPANSION_BATCH5.md) subsequently added another 25 histories. Figures below describe batch 4.

## Results

| Measure | Result |
|---|---:|
| Additional priced histories | 25 |
| Annual source windows reviewed | 900 |
| Additional distinct BSE observations / source versions | 187,384 |
| New conflicting-date groups quarantined | 308 |
| Zero-byte windows kept for review | 98 |
| Total priced BSE histories | 86 |
| Total BSE observations | 649,815 |
| Warehouse distinct series/date observations | 2,872,010 |
| Warehouse observation source versions | 2,873,970 |
| Warehouse raw source payloads | 10,968 |
| Primary NSE priced instruments / official records | 500 / 501 |
| Exact-mapped supplementary BSE histories still pending | 409 |

BSE prices remain separate from NSE prices. Current-ISIN links do not certify historical security continuity or complete inception coverage. Every variant of a conflicting source/date is retained in review evidence; no favourable price was selected. Empty responses do not establish nontrading.

## New histories

| Symbol | First returned BSE date | Latest returned date | Observations |
|---|---|---|---:|
| ABB | 1992-03-02 | 2026-11-23 | 7,637 |
| BALRAMCHIN | 1995-05-02 | 2026-11-23 | 7,575 |
| BATAINDIA | 1995-05-02 | 2026-11-23 | 7,608 |
| BERGEPAINT | 1991-01-02 | 2026-11-23 | 8,496 |
| BHARATFORG | 1992-01-03 | 2026-11-23 | 8,507 |
| BHEL | 1995-05-05 | 2026-11-23 | 7,775 |
| BPCL | 1996-10-29 | 2026-11-23 | 7,403 |
| CGCL | 1996-04-15 | 2026-11-23 | 4,980 |
| CHOLAFIN | 1991-09-25 | 2026-11-23 | 7,808 |
| DEEPAKNTR | 1991-01-03 | 2026-11-23 | 8,400 |
| FINCABLES | 1992-03-02 | 2026-11-23 | 7,640 |
| GALLANTT | 2006-04-04 | 2026-11-23 | 4,985 |
| HINDPETRO | 1995-05-05 | 2026-11-23 | 7,758 |
| INFY | 1995-05-02 | 2026-11-23 | 7,521 |
| KAJARIACER | 1992-03-02 | 2026-11-23 | 7,521 |
| PIDILITIND | 1995-05-02 | 2026-11-23 | 7,584 |
| POONAWALLA | 2002-05-24 | 2026-11-23 | 5,847 |
| RAMCOCEM | 1992-03-02 | 2026-11-23 | 7,553 |
| RKFORGE | 2004-05-05 | 2026-11-23 | 5,515 |
| SIEMENS | 1991-01-02 | 2026-11-23 | 8,708 |
| SRF | 1991-01-03 | 2026-11-23 | 8,501 |
| SUPREMEIND | 1991-01-02 | 2026-11-23 | 8,710 |
| TITAN | 1995-05-05 | 2026-11-23 | 7,801 |
| TORNTPHARM | 1995-05-02 | 2026-11-23 | 7,570 |
| VTL | 1991-01-11 | 2026-11-23 | 7,981 |

The cutoff remains 24 November even though retrieval occurred on 26 November. All new BSE histories returned quotes through 23 November. The [official NSE capital-market holiday circular](https://nsearchives.nseindia.com/content/circulars/CMTR71775.pdf) lists 24 November as a holiday; that single notice is preserved as [calendar context](../outputs/bse-expansion-v3/calendar_context.json). It is not a complete historical exchange calendar or an independent BSE calendar certification. No quote was fabricated for an absent date.

## Verification

| Check | Result |
|---|---|
| Independent raw-value/request-identity checks | All 187,384 observations and 900 windows passed; conflict/empty evidence verified |
| Annual 2000 versus two half-year requests | 21 nonempty histories match; 4 empty cases remain review |
| Separate BSE bhavcopies | All 50 stock/date OHLCV comparisons match |
| Full storage verification | 10,968 raw source payloads and 2,873,970 observation hashes, SQLite integrity and references passed |
| Existing-data preservation | All 2,686,586 pre-existing source versions, including prior BSE/NSE/macro data, unchanged |
| Full cached batch replay | Zero inserts; zero failures |
| Full test suite | 216 passed |
| Site/API/download | Restarted stopped local process; HTTP 200 with 86 BSE histories, NSE 500/501 and Infosys CSV containing 7,521 rows with BSE provenance |

The four empty year-2000 partition comparisons are POONAWALLA, CGCL, RKFORGE and GALLANTT. They are not counted as nonempty matches. Publication comparisons are between sources from BSE, not a complete independent-provider price audit.

Existing-data fingerprint: `0e1aa03b9fc8091aec8f16cba53b09321e4056addf76dc991a9d9ebe158efa07`.

## Source exception

RKFORGE's 1994 annual request initially redirected to BSE's official moved-page response. It was rejected as non-CSV. The existing recovery policy made one ordinary later request to the identical URL; it returned zero bytes and remains a review window with no invented price. Original and later captures survive in [retry evidence](../outputs/bse-expansion-v3/source_retry_evidence.json).

The [original manifest](../outputs/bse-expansion-v3/collection_result.json) retains that failure. The [resolved manifest](../outputs/bse-expansion-v3/resolved_manifest.json) combines the successful original windows and the recovered review window, with parent hashes. No successful source was overwritten. HTTP refusals were not bypassed or retried.

## Stable continuation horizon

Queued collection now remembers its request horizon in `data/public_collection/bse_backfill_plan.json`. Advancing the calendar day does not reopen every completed current-year window before the older-stock queue progresses. `--end` explicitly changes the cutoff. New or ad-hoc symbol requests still default to yesterday in India when no date is supplied. Three added tests verify cross-day stability, explicit overrides, invalid saved values and year-boundary defaults.

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_bse_history.py --next-uncollected 25
```

This continues the saved 24 November historical backfill. A fresh timestamped output folder is created automatically. The request horizon is distinct from source freshness and actual returned dates.

## Evidence and remaining work

[Batch selection](../outputs/bse-expansion-v3/batch_plan.json), [coverage CSV](../outputs/bse-expansion-v3/coverage_summary.csv), [raw verification](../outputs/bse-expansion-v3/raw_verification.json), [publication/window comparisons](../outputs/bse-expansion-v3/source_comparisons.json), [storage check](../outputs/bse-expansion-v3/storage_integrity.json), [unchanged-data check](../outputs/bse-expansion-v3/existing_data_unchanged.json), [cached replay](../outputs/bse-expansion-v3/repeat_check/collection_result.json), [next queue](../outputs/bse-expansion-v3/next_batch_plan.json).

There are 409 exact-mapped supplementary BSE histories pending processed windows, six membership records lacking an exact BSE active-equity link, and unresolved older-code/original-listing/pre-1991 coverage. One collection milestone remains open; four original research milestones remain deferred. The site is running locally; no OS autostart service was installed.
