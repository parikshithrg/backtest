# Local research release — operation and recovery

## Start and stop

The supported runtime is Linux with Python 3.14 (process-pool termination and Linux process ownership are required), local disk, one project path and one coordinator. No extra Python packages are needed for the results engine/site. This project is separate from Workspace 2.0.

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/backtest_jobs.py start
python3 site/server.py --port 8521
```

Open [results](http://127.0.0.1:8521/?view=results). Keep the site terminal open. Ctrl+C closes the site gracefully; its detached coordinator continues. Stop the coordinator with `python3 scripts/backtest_jobs.py stop`. This interrupts active processing while preserving committed stock checkpoints. Starting it again recovers unfinished attempts. A reboot requires these start commands; no boot service is installed. Check `worker-status` and the queue list in a normal host terminal. A sandbox PID namespace may report the host worker offline incorrectly.

The results page uses stored version-pinned inputs. New backtest launches a simulation, not data collection or trading orders. The fixed strategy is 20/50 SMA; source, timeframe, capital and risk settings are part of the saved request. Do not edit raw/profile files to change a saved experiment. Reusing an identical request returns its existing result. A changed request is a separate experiment and must not be described as an independent statistical confirmation.

## Verify and troubleshoot

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
python3 scripts/verify_results_website.py
python3 scripts/backtest_jobs.py list
python3 scripts/backtest_jobs.py worker-status
```

`COMPLETE_WITH_FLAGS` describes processing completion. Read the source/claim panel for qualification. Failed or blocked tasks have not published a complete result. Restore missing or changed pinned sources from a verified snapshot rather than bypassing a checksum. Resume cancelled/interrupted jobs with the website or `python3 scripts/backtest_jobs.py resume --job-id <id>`, then start the coordinator. Original data/code pins must still match. Do not edit queue SQLite directly during normal use. A stock checkpoint is atomic; shared cash restarts as one portfolio task.

A refresh failure must retain the prior active selection. The refresh integration tests exercise success, duplicate replay, failed sources, invalid latest bars, source tamper and old-run availability on isolated synthetic fixtures; they do not download newer live data. Network source availability and Kite credentials remain external dependencies. Refresh is currently a separate synchronous CLI/service action, not a scheduled website collector.

## Backup and restore

Create a snapshot only while all backtests and collectors are idle. The backup tool refuses active queue jobs and never overwrites an existing destination. It copies project code, configuration, data and historical outputs, excluding bytecode, virtual environments, Git metadata, runtime locks/logs/health files and this release's changing verification workspace. SQLite files use SQLite online backup; copying only a live database file without its WAL is unsafe. Every copied file has a checksum; use the provided verification command before restoration.

```bash
python3 scripts/release_backup.py backup --bundle '/home/parikshith/Documents/Backtests Backups/my-snapshot'
python3 scripts/release_backup.py verify --bundle '/home/parikshith/Documents/Backtests Backups/my-snapshot'
python3 scripts/release_backup.py restore --bundle '/home/parikshith/Documents/Backtests Backups/my-snapshot' --destination '/home/parikshith/Documents/Backtests restored'
```

Existing job payloads contain the original absolute project path. For recovery with unchanged frozen identities, stop the site/coordinator, retain the damaged project separately, and restore into the **original** project path after that path no longer exists. The tool deliberately refuses to overwrite it. Start the coordinator and site from that restored path. Runtime process-health files and locks are regenerated, not restored. Source files, request payloads, job attempts and published IDs stay unchanged.

An isolated restore elsewhere can verify all checksums and independently recalculate from copied inputs, but its new path-bound run IDs differ. Do not rewrite a frozen request or relabel a new relocated experiment as the old job. The release drill runs fresh named cases from the restored code/data and compares stock metrics, session diagnostics and full ledgers with the copied publication; it does not start the original queue under a different path.

The release backup is a local copy on the same physical disk. It tests logical snapshot/restore and detects accidental file changes. Off-device copies, scheduled backups, physical power-loss and disk-failure recovery are outside this verified scope. Store another verified copy on separate storage for device-loss protection; never claim the local restore drill proves that protection.

## Research limitations retained

The main combined stop-first intraday path has 453 complete conditional accounts, 41 unresolved accounts and six exclusions. Across all six intraday paths, 188 unresolved paths affect 42 stocks. Delivery retains three trust exclusions. Unresolved accounts cannot pass PF thresholds. Historical shortability, price-adjustment basis, retrospective complete-session/OHL selection, current membership/survivorship, costs and execution assumptions remain explicit flags. No stable forward-positive edge or certified point-in-time execution is established by an operational release. One prospective research milestone remains inactive.

See [release evidence](../outputs/release-verification-20261228/REPORT.md) and [results guide](RESULTS_WEBSITE.md).


## Accepted release evidence

The 28 December local release passed 1,018 tests, actual site/worker restart, live source/API checks, fresh and isolated restored-input replay, and a 133,686-file snapshot/restore. Zero product milestones remain. The checked snapshot is `/home/parikshith/Documents/Backtests Backups/release-20261228`; its restore drill is the sibling `restore-drill-20261228`. Final release notes and evidence are retained in the separate `release-addendum-20261228` directory beside that snapshot. The snapshot itself predates final release metadata and excludes the changing release verification workspace; the addendum does not change its original manifest.
