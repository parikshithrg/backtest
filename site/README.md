# Backtests site

Independent local research interface, built 25 November 2026 using Workspace 2.0's visual language. Runtime, public source collection, data store and research records belong to Backtests. Workspace 2.0 does not need to be running.

## Start

```bash
python3 /home/parikshith/Documents/Backtests/site/server.py
```

Open **http://127.0.0.1:8521/**. Alternatively use:

```bash
bash /home/parikshith/Documents/Backtests/scripts/start_site.sh
```

Python standard library only. No package installation, broker credentials or external frontend assets. Optional `--port` selects a different local port; binding stays on loopback.

## Sections

| Section | Working features |
|---|---|
| Dashboard | Real catalog metrics, load stock form, admission status, recent pulls and study checks |
| Data library | Symbol/company search, latest versions or all versions, paginated OHLCV evidence pop-up |
| Validation | Field conflicts, date/price warnings, structural errors and source-integrity checks |
| Study lab | Close-only or full-OHLCV input checks, minimum-history and optional strict-calendar requirements, downloadable study packets |
| Run history | Persistent passed/blocked preparation attempts, reasons, dataset/preparation fingerprints and packet exports |

Dataset pop-ups include daily prices, validation, source captures and corporate-action observations. Light/dark themes use an independent `backtests-theme` preference.

Load a stock by current NSE EQ symbol or exact company name. Start is optional; absent start requests the current master's NSE listing date, not original cross-exchange IPO history. End defaults to yesterday in Asia/Kolkata; the actual last observed session is always shown separately. The fresh-source checkbox bypasses cached requests. Successful cached windows are reused after interruption. Only one site pull runs at once, leaving the page responsive. Pull progress polls every two seconds while a task is active. Restarted unfinished site tasks are marked interrupted; submit the same range to resume from captured windows.

Refresh view reloads catalog/results; it does not contact NSE. Use Load stock with the required range and fresh-source checkbox when a new source pull is intended.

## Data and admission

- Uses existing `src/backtests/data_pipeline.py`, `data_store.py` and `study_inputs.py`.
- Sources and sealed datasets stay in `data/market_store/`. Source bytes and dataset files are verified on inspection/preparation/download.
- Site pull records live in `data/market_store/site-tasks/`; pipeline jobs remain in its `jobs/` folder. Site preparation records/packets live in `outputs/site-runs-v1/` and survive restart. Keep these generated local folders when backing up the project.
- No fake P&L, win rate, profit factor or statistically significant edge is displayed. Historical strategy replay remains blocked pending existing data/event/cost/settlement admission. A passed preparation diagnostic is not a strategy backtest.
- Existing prepared packet downloads recheck the source dataset and current study requirements. No arbitrary filesystem upload/read paths are exposed by the site.
- Static assets/downloads have explicit allowlists; mutations require local Host/Origin and a process-specific token. The site has no public deployment or broker connection.

## Verification on 25 November 2026

All **148 tests** passed (136 existing plus 12 site integration/boundary tests). JavaScript syntax and Python compilation passed.

Browser checks: dashboard and evidence modal, prices/validation/source tabs, preparation and real input download, relevant field-conflict blocking, persisted history, light/dark themes, cached pull and fresh public NSE pull. No page-console warnings/errors were observed in the final browser log check. Desktop layout was visually checked; responsive breakpoints are implemented in CSS.

Browser evidence used real records: Reliance 6,686 rows; ITC initially 15 rows, then a fresh request through 24 November returned 16 rows ending 23 November. These exact observed dates are displayed; a requested date is not substituted for the final source observation. Three dataset versions now remain in the local store. Two Reliance preparation checks were deliberately retained: close-only passed and full OHLCV blocked on the known 10 July 2017 low conflict. No historical strategy was run.

Final preview: `outputs/site-v1/overview.jpg`. The original six-milestone research plan remains at two complete and **four remaining**, with milestone 3 in progress. Next research step is historical admission and the fixed baseline specification; this site does not bypass those requirements.
