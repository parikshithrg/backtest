# Results website

Open [Backtest results](http://127.0.0.1:8521/?view=results). Start it from this project with:

```bash
cd /home/parikshith/Documents/Backtests
python3 site/server.py --port 8521
```

The site is localhost-only. Use **New backtest** to choose a pinned source, current universe or named stocks, dates and explicit cash/stop/target settings. The fixed strategy remains 20/50 SMA; submission records an experiment rather than changing global defaults. Intraday has independent long, short and combined paths with both ambiguous-candle branches. Delivery also supports shared cash. Completed identical submissions reuse their experiment. Queue completion does not imply qualified data.

Select a saved run and path, then search or filter by individual PF, minimum closed trades and account state. Unresolved accounts are retained but cannot pass PF thresholds. No-loss PF states and small samples are labeled. CSV export uses the same filters and order as the displayed table, across all pages.

Click a stock to inspect recorded metrics, trade ledger pages, source/data flags, unresolved claims and comparisons. The chart is **cumulative closed-trade net P&L**, excluding open claims; it is not a marked-to-market equity curve or a combined independent-episode portfolio. Comparisons flag different configuration, source/run identities and account scopes; they are descriptive, not fresh OOS tests. Shared-capital observations are labeled separately.

Published manifests and artifact fingerprints are checked before serving results. Altered data fails verification; this adapter does not repair source files or rerun strategy calculations. The catalog and bounded tables poll without overlapping requests. The website exposes recorded queue failures separately from data exclusions. Cancellation preserves completed stock checkpoints; resume requires original pinned inputs.

Important limits: intraday same-day full-session/OHL eligibility is retrospective cohort selection, historical shortability and price adjustments remain uncertain, and modeled fee/execution assumptions are retained. Current NIFTY 500 membership has survivorship limitations. Complete-with-flags is operational completion only. No live orders.

API: `/api/results/catalog`, `/api/results/<job>`, `/api/results/<job>/export`, `/api/results/<job>/stock`, `/api/results/<job>/trades`, `/api/results/compare`. Launch/control retain the existing token/origin protections in `/api/backtest-jobs`. See [background execution](BACKGROUND_JOBS.md) for worker restart/cancellation commands. No OS boot service is installed.

Verification: `PYTHONPATH=src python3 -m unittest discover -s tests`; `python3 scripts/verify_results_website.py` against port8521. See [implementation report](../outputs/results-website-20261228/REPORT.md).
