# GitHub project snapshot

Repository: https://github.com/parikshithrg/backtest

This repository contains the Backtests project source, backend engines, local website, CLI scripts, known-answer tests, configuration, development decisions/memory, milestone history, diagrams, research reports, verification receipts and stock-wise result exports. It is separate from Workspace 2.0 and Trading Mentorship.

## Latest research

The repository now includes 24 additional research releases covering delivery trend leadership, sector and Nifty relative strength, both cost cases, earlier-only stock selection, common-coverage comparisons, top-ten stock/strategy studies, shared-capital accounts, corrected Zerodha-guided funding, yearly and multi-year stock findings, and RELIANCE price-only pattern exploration.

Latest reports:

- `outputs/zerodha-cash-availability-v1/REPORT.md`: corrected cash availability under ₹1 lakh shared capital, both allocation interpretations, both costs and symbol priorities.
- `outputs/zerodha-allin-yearly-v1/REPORT.md`: every stock by exit year under the ₹25,000 fee-inclusive allocation.
- `outputs/zerodha-allin-multiyear-v1/REPORT.md`: GLAND and WHIRLPOOL candidate matches, ZENSARTECH comparator match, with small samples and partial-2026 dependence.
- `outputs/reliance-price-patterns-v1/REPORT.md` and `outputs/reliance-price-patterns-v2/REPORT.md`: descriptive daily-price/OHLC scans, source sensitivities and null results. No strategy or edge certification.
- `reports/delivery-trend-research-deck/`: source data, content and authoring files for the 44-slide saved Spaces presentation. The cloud deck itself is not an embedded PowerPoint file.

Research remains conditional. Four original research items remain inactive/conditional and prospective observation remains inactive. Product milestones: zero remaining. Collection milestones: 0/4 remaining (0% by milestone count), not historical-data cleanliness.

See `docs/repository/RESEARCH_UPDATE.md` for publication and verification details.

## Local development

Use Python3.14 for the tested stdlib backend/site environment. From this directory:

```bash
python3 scripts/run_tests_isolated.py --workers 4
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

## Updated research exports

`docs/repository/research_update_index.json` lists 561 root-level report/result/evidence files from the 24 updated releases, with original and publication SHA-256 checksums. Files up to 5 MiB remain at their original `outputs/` paths. The 41 larger derived files have lossless gzip copies under `docs/repository/research_exports/`, keeping individual Git files below 8 MiB.

After cloning, restore the larger tables to their original linked report paths:

```bash
python3 scripts/restore_research_git_exports.py
```

The helper checks both compressed and expanded hashes and refuses to replace divergent local evidence. Direct report links to a compressed table's original CSV/JSON path require this expansion. Raw market-data versions, per-stock/per-account execution shards, input capsules, warehouses, credentials and runtime databases remain local. These exports document results but do not replace the exact source-data snapshots needed for recomputation. The original `snapshot_summary.json` records the first repository snapshot; `research_update_index.json` records this incremental publication.

## Test isolation note

This update ran all 145 test modules in fresh Python processes: 1,270 tests passed, with four optional skips. Standard single-process discovery executes the same 1,270 tests but has one known order-dependent precision-string assertion in `test_corrected_delivery_robustness`. Another module changes the global Decimal precision from 28 to 60, while that legacy assertion expects exactly the 28-digit string for 10/9. Its eight tests pass in isolation.

The module-isolated runner prevents cross-module state leakage without editing frozen calculation code or historical fixtures. This documents the combined-run limitation rather than claiming single-process discovery is clean. Original economic outputs and source hashes remain preserved.
