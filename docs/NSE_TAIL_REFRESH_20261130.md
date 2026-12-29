# NSE stock and index tail collection — 30 November 2026

Public collection only. Requested tail: 24–27 November 2026. The existing recorded NIFTY 500 membership snapshot is held fixed for this bounded refresh; this is not a new membership snapshot or a reconstruction of historical index membership.

## Results

| Source period | Constituent observations | NIFTY 500 index observations | Source result |
|---|---:|---:|---|
| 24 November 2026 | 0 | 0 | Bhavcopy URL returned HTTP 404; index response contained no row for this date |
| 25 November 2026 | 500 | 1 | Imported and source-reproduced |
| 26 November 2026 | 500 | 1 | Imported and source-reproduced |
| 27 November 2026 | 500 | 1 | Imported and source-reproduced |

Added **1,503 distinct observations/source versions**: 1,500 constituent rows plus three official price-index rows. All 500 priced NSE constituent series now end on **27 November 2026**. The recorded 501-member source snapshot also contains `DUMMYHEG`, an already documented unpriced index placeholder; no quote is invented for it.

The missing archive response and absent index row on 24 November are retained as source availability facts. This pass did not independently certify the reason or classify it as a missing exchange session. No request was retried after a refusal and no historical gap was filled using a different exchange.

The three downloaded archives use the official public UDiFF pattern `https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_YYYYMMDD_F_0000.csv.zip`. The official index response used `https://www.nseindia.com/api/historicalOR/indicesHistory` with `indexType=NIFTY 500`, `from=24-11-2026` and `to=27-11-2026`. Exact URLs, raw-source checksums and capture metadata are in `results.json` and the content-addressed warehouse.

## REIT importer repair

The initial import collected 497 securities per archive. Investigation found BAGMANE, BIRET and EMBASSY in the raw files with their exact constituent ISINs and trading series `RR`. The recorded membership snapshot lacked a `series` field for those records; relying on that optional field caused their rows to be skipped.

The production archive parser now admits `RR` rows through an **exact nonempty constituent ISIN match** even when the membership snapshot omits the series. A symbol-only match or a different ISIN is insufficient for RR. No other trading-series restriction was removed. The archive receipt version changed so an old successful receipt cannot silently prevent the newly eligible rows from being recovered.

Reprocessing the same three raw archives added **nine** REIT observations with **zero network requests**. The initial 497-row results, checks and coverage snapshot remain preserved in the run directory alongside the final results. The original download/import manifest is not rewritten to hide that intermediate result. Subsequent replay inserts zero rows.

## Validation

- **259 tests passed**, including missing-series RR admission, wrong/missing ISIN rejection and recovery despite an old parser receipt, followed by zero-insert replay.
- An independent raw CSV/JSON extraction reproduced all **1,503 imported rows** and **9,012 numeric fields**, including six stock fields and available index OHLC. Raw symbol, ISIN and trading-series fields also match. All 500 stock rows in each archive have confirmed ISIN identities.
- Each archive's raw trade dates equal its requested date. Exact imported key sets match the source-derived eligible constituent sets; only `DUMMYHEG` remains unpriced on these dates.
- All **4,713,757 previous source versions** retain fingerprint `9441e77709a37cd7c95d4e7cdfd2d0e8d81963fc49b29f4c2c94bfa184f32bf4`.
- Full storage verification passed **18,198 registered source payloads**, **4,715,260 observation payloads**, SQLite integrity and source references, with no errors.
- Four complete all-version CSV exports passed: RELIANCE, BEL, BAGMANE and NIFTY 500 NSE. These exports include earlier source versions, not just this batch.
- Cached replay passed with zero inserts and no HTTP requests. No live browser rendering check or site restart is claimed.

Current warehouse: **4,672,970 distinct series/period observations**, **4,715,260 source versions** and **18,198 raw sources**. The updated `all_series_coverage.csv` inventories all 1,040 series, retaining actual frequencies, first/last dates and date distances. These counts combine instruments and frequencies; they are not a count of market sessions.

## Remaining scope

This completes the requested recent NSE tail within the open collection milestone. Earlier NSE absences, original listing continuity, historical cross-exchange identities, Perth mass-unit/time definitions and earlier unrestricted daily copper history remain unresolved. Separate BSE histories and commodity/forex series were not refreshed in this pass; their individual dates remain explicit. Source reproduction does not certify exchange-price accuracy or adjusted economic continuity.

**One collection milestone remains open; four research milestones remain deferred.** Next: continue the historical identity/gap investigation and source-definition review, using the recorded per-series coverage inventory to target remaining work. No strategies, studies, optimisation, broker records or Workspace 2.0 changes are included.

Artifacts are in `outputs/nse-tail-20261130/`: frozen baseline, raw capture references, initial/final coverage and verification, RR recovery record, field comparisons, storage integrity, regression log, cached replay and the coverage inventory. Do not rerun the frozen import or recovery scripts over their evidence files.


Subsequent source review on 30 November: [the collected NSE calendar notices](NSE_CALENDAR_COLLECTION.md) establish 24 November 2026 as a scheduled capital-market trading holiday. The original archive404 and index absence remain preserved; the earlier investigation did not have this primary evidence. No prices were added for that date.
