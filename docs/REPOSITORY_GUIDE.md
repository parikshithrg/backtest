# GitHub project snapshot

Repository: https://github.com/parikshithrg/backtest

This repository contains the Backtests project source, backend engines, local website, CLI scripts, known-answer tests, configuration, development decisions/memory, milestone history, diagrams, research reports, verification receipts and stock-wise result exports. It is separate from Workspace 2.0 and Trading Mentorship.

## Latest research

- Five frozen daily strategy arms, all500stocks.
- Four-arm trend study, earlier-only annual stock admission, fixed RSI2 mean reversion.
- Chance/multiplicity diagnostics, actual CENTRAL/HEAVY execution-cost resimulations and20shared-capital cases.
- No validated edge. All negative outcomes and unresolved claims remain in the reports.
- One research milestone remains: prospective shadow observation, inactive. Product0remaining;collection0/4remaining(0%bycount),notclean-history coverage.

Start with README.md, MILESTONES.md and outputs/research-confirmation-20261228/REPORT.md. Printable one-page brief: outputs/research-confirmation-20261228/one-page-report.pdf.

## Local development

Use Python3.14 for the tested stdlib backend/site environment. From this directory:

```bash
PYTHONPATH=src:tests python3 -m unittest discover -s tests
python3 scripts/backtest_jobs.py start
python3 site/server.py --port 8521
```

Open http://127.0.0.1:8521/?view=results. Published research reports are linked from the results header. A fresh clone includes these static research reports but has no original warehouse or completed durable-job database. Its ordinary queue/library starts empty. Do not mistake this for a full data restore.

Optional numerical/report environments:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-numerics.txt -r requirements-reports.txt
PYTHONPATH=src:tests .venv/bin/python -m unittest test_research_chance
```

System Python's optional NumPy fixtures may skip without that dependency; they were also verified separately on the recorded numerical runtime. Historical scripts preserve the absolute source paths and hashes used for their experiments; cloned code alone cannot reproduce omitted datasets or reuse original path-bound queued identities. Review docs/RELEASE_RUNBOOK.md and each experiment manifest before replaying. Never overwrite historical attempts to make a rerun appear identical.

## Data and GitHub scope

The local working project is approximately19GB. Bulk raw NSE/Kite responses, market-price warehouses, SQLite databases, large intermediate ledgers, task checkpoints, caches, runtime logs and same-disk backups are not in Git. They remain unchanged on the original machine. Credentials, tokens, broker records and environment secrets are excluded.

`docs/repository/local_data_inventory.csv` records local data/output paths, sizes and packaging scope; `snapshot_summary.json` summarizes the inventory. Existing frozen manifests retain their original data hashes. This inventory is not a portable full-data backup or a new validation of each price. Some historical document links refer to intentionally omitted raw/intermediate evidence.

To recreate data, use the collection/pipeline CLI and policies described in README.md, site/README.md, docs/KITE_QUALITY_PUBLICATION.md, docs/DAILY_DELIVERY_ADAPTER.md and docs/DATA_REFRESH_INTEGRATION.md. Kite requests require your own authorized connection. No credentials are shipped. To reproduce the exact original run, restore the matching frozen local data versions and input paths rather than collecting replacement observations silently.

The latest published HTML/CSV/MD/PDF artifacts and their publication checksums are included so the stock-wise reports can be read without downloading the bulk warehouse. Do not treat GitHub as the only backup of the local data.
