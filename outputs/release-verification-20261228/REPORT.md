# Release verification — 28 December 2026

**PASS for the local conditional-research product. All five product milestones are complete; zero remain.** [Open results](http://127.0.0.1:8521/?view=results). One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by milestone count), not a measure of clean history.

| Independent check | Actual result |
|---|---|
| Full tests | 1,018 passed; JavaScript syntax checks passed |
| Refresh failure/replay | 18 isolated tests passed: failed sources, malformed latest bars, changed source bytes, duplicate publication, source selection and old-run readability |
| Cold lifecycle | Actual graceful site close/cold start; coordinator stayed alive; worker stop/offline disclosure/restart; duplicate start reused worker; all four published jobs unchanged |
| Request boundaries | Static assets and headers passed; foreign Host/Origin, wrong/stale token, invalid input/path and unknown job requests returned controlled errors |
| Live source/API reconciliation | Four jobs, 15 paths, 22 stock details; recorded fields exact; CSV/table filter and order parity; unresolved accounts rejected by PF thresholds |
| Storage | 1,002 unique task commits; 3,023 checkpoint files and 2,016 publication artifacts verified; SQLite integrity and exclusive live coordinator ownership passed |
| Frozen source/calculation preservation | All 41 original pins match; original economic engines, source selectors, queue requests and published experiment IDs unchanged |
| Fresh original-input replay | Eight preselected stocks for intraday and delivery plus original shared-capital case: 17 tasks, 60 stock/path rows and 33 full detail files match saved outputs |
| Backup | 133,686 files / 19,197,446,362 bytes verified; three live SQLite online snapshots; historical immutable SQLite snapshots retain source bytes |
| Restore | Every backed-up file restored and checksum-verified into a separate directory |
| Restored-input replay | Same 17 tasks / 60 stock/path rows / 33 details match exactly; an inherited Python audit guard blocked attempts to access the original project in parent and child processes |
| Browser | All seven pages loaded; results retained 500/453/41/6 counts after restart; no observed console errors; Dashboard now shows four published experiments and conditional/uncertified research state |

Fresh replay cases were selected for operational coverage, including unresolved and excluded stocks, without PF tuning: RELIANCE, HDFCBANK, INFY, ADANIENSOL, ATGL, BOSCHLTD, OLAELEC and BAGMANE. The shared case remains HDFCBANK/INFY/RELIANCE. This is replay of the existing implementation, not an independently implemented strategy, full-universe resimulation or new statistical evidence of an edge. Source and restored run IDs differ with their pinned paths; stock metrics, session diagnostics and ledgers match. All attempted implementation runs are retained in [experiment index](experiment_index.json).

## Changes made

Added non-overwriting backup/verify/restore commands with SQLite online snapshots, bounded copying, checksums, safe paths and active-job refusal. Added reusable lifecycle, storage, results and fresh-replay verification scripts plus seven backup failure/recovery tests. Corrected the legacy Dashboard's misleading zero-backtest/pending-strategy labels: it now counts published conditional experiments separately from local input-store symbols and strict historical qualification. No economic calculation code or original frozen settings changed.

## Preserved limitations

The main combined stop-first intraday path has **453 complete conditional accounts, 41 unresolved accounts and six exclusions**. Across all directions/ambiguity branches, **188 paths across 42 stocks remain unresolved**; delivery retains three trust exclusions. Existing flags remain visible and unresolved accounts cannot pass numeric PF filters. Historical shortability, provider price adjustments, current-membership survivorship, retrospective full-session/OHL selection and fee/execution assumptions remain unverified or modeled. All data was read from the existing frozen stores; this release did not download newer data or resolve historical gaps.

The archive page separately reports 501 official reference records with 500 populated histories; the frozen backtest universe remains 500. Its HTTP coverage response finished in 7.764 seconds during copying and was also confirmed visually. Local input-store counts are explicitly distinct from the warehouse and backtest universe.

The backup and restore drill are on the **same physical disk**. They verify logical recovery, not device-loss, physical power-loss, distributed storage, Windows, external data availability or an OS boot service. The drill restored into a separate directory and reran from copied inputs; swapping the live project directory at its original absolute path was not performed. Original frozen job requests require that original path when resuming unchanged identities. The snapshot captures the project before final release notes; this release's changing workspace/runtime logs and health/lock files are excluded by its manifest. A separate checksummed release addendum preserves the final notes/evidence. No broker credentials, broker requests or live orders were involved.

## Evidence and operation

[Receipt](receipt.json), [lifecycle](lifecycle_verification.json), [storage](storage_audit.json), [API](api_verification.json), [original-input replay](replay_verification.json), [restored-input replay](restored_replay_verification.json), [read-isolation guard](restored_read_guard_verification.json), [backup](backup_verification.json), [restore](restore_verification.json), [browser](browser_verification.json), [tests](test-suite-final.log), [preservation](preservation_check.json).

[Startup and recovery runbook](../../docs/RELEASE_RUNBOOK.md). The site and idle coordinator have been left running on localhost. No scheduled refresh or boot autostart is installed. Minor non-fatal ResourceWarnings in tests concern test SQLite connection cleanup; tests all pass. Two verification-harness setup mistakes were corrected before accepted runs (named-symbol/universe exclusivity and a response-field name); the failed setup logs are retained, with no strategy change or production-data alteration.
