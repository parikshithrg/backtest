# Durable background backtests

The queue runs the existing delivery and five-minute intraday calculations in separate processes. It changes scheduling, persistence and publication, not strategy rules or data admission. The dedicated results website is the next milestone.

## Start and use

From `/home/parikshith/Documents/Backtests`:

```bash
python3 scripts/backtest_jobs.py start

python3 scripts/backtest_jobs.py submit --engine intraday \
  --config outputs/intraday-engine-20261227/universe_config.json --workers 4

python3 scripts/backtest_jobs.py list
python3 scripts/backtest_jobs.py status --job-id JOB_ID
python3 scripts/backtest_jobs.py cancel --job-id JOB_ID
python3 scripts/backtest_jobs.py resume --job-id JOB_ID
python3 scripts/backtest_jobs.py worker-status
python3 scripts/backtest_jobs.py stop
```

`JOB_ID` is the 64-character ID returned by submission. Delivery is the default engine. `--dataset-profile` selects an explicit version; intraday also accepts `--execution-profile` for its raw NSE consistency reference. Otherwise the currently selected versions are resolved and pinned **at submission**, never silently replaced when the job starts.

`start` detaches one coordinator from the terminal; repeated calls return the existing worker. Closing the browser or site does not stop it. `stop` interrupts the current attempt and preserves checkpoints; `start` recovers unfinished work. No OS boot/login service or scheduled refresh has been installed. After a reboot, run `start`. Data collection/refresh remains a separate service.

The default queue is `data/backtest_jobs`. A separate test queue can be selected with `--queue-root`. Do not run different source-code deployments against the same live queue.

## Execution and progress

| Item | Behavior |
|---|---|
| Scheduling | FIFO, one active job, up to four stock workers in total |
| Delivery independent / intraday | One whole-stock checkpoint; resume skips verified completed stocks |
| Shared capital | One whole-portfolio task, serial execution; an interrupted unfinished portfolio restarts as a whole |
| Identity | Same config/data/code keeps the original backend run ID; queue ID also pins scheduling code |
| Duplicate submit | Returns the same queued/running/completed job; worker count does not change economic identity |
| Progress | Completed stock or portfolio tasks, active symbols, heartbeat and phase |
| 100% task count | May still be PUBLISHING; final results require `publication_complete=true` |
| Cancellation | Stops the isolated runner and its task processes; keeps committed checkpoints |
| Recovery | On worker start, requeues interrupted work; only unfinished tasks run again |
| Runner crashes | Coordinator retries unexpected interruption up to three attempts; explicit resume remains available |
| Changed input/code or damaged checkpoint | Blocks reuse/publication with a recorded error; no silent repair or fallback |
| Source exclusions/unresolved claims | Retained as data/economic flags, separate from calculation failures |

Stopping/restarting does not resume inside a stock's trading ledger. An unfinished stock is recalculated from its frozen inputs; a completed stock is reused. This prevents double-counting or stitching partially computed accounts. Shared-cash state is not split into artificial stock accounts.

Job states are QUEUED, RUNNING, CANCEL_REQUESTED, CANCELLED, INTERRUPTED, FAILED, BLOCKED, COMPLETE and COMPLETE_WITH_FLAGS. The original backend state remains separately visible. A completed conditional intraday job can therefore be `COMPLETE_WITH_FLAGS` while its backend remains `COMPLETE_WITH_UNRESOLVED`.

A dead coordinator is reported as offline; reading status does not steal a live job. Recovery requires `start`. Failed calculations require investigation or explicit resume; legitimate data exclusions are not automatically retried until they become apparent successes.

## Integrity and storage

- SQLite WAL with FULL synchronization stores jobs, task states, attempts and an append-only event journal.
- An OS lock permits one coordinator. Every attempt has an owner token; stale or cancelled workers cannot commit checkpoints or publish.
- Results are first written inside an attempt folder. Files are flushed and checksummed before a checkpoint receipt and SQLite commit advertise completion.
- A fresh attempt verifies the frozen request, code/data pins and completed receipts. Uncommitted work is never counted as completed.
- Final backend-compatible files are assembled from verified checkpoints and renamed into the result location only after completion and final input checks. Recovery can adopt an already verified publication if interrupted before the job's final status commit.
- Original source data, prior results and active selectors remain untouched. Full ledgers and data flags remain available through the existing result readers.

Files:

```text
 data/backtest_jobs/
   queue.sqlite3                 # WAL-managed live queue
   worker.json / worker.log      # process identity and health
   jobs/JOB_ID/
     request.json                # immutable backend + queue pins
     attempts/0001/              # logs and uncommitted task staging
     checkpoints/SYMBOL/.../     # immutable receipt and stock artifacts
     quality_summary.json
   results/ENGINE/BACKEND_RUN_ID/ # standard backend output layout
```

Use the SQLite backup API for a live database backup, not a copy of only the main database while WAL writes are active. The verification batch includes a consistent snapshot.

## Python and localhost API

```python
from backtests.job_service import JobQueue
q = JobQueue()
job = q.submit(config, engine="intraday", workers=4)
q.start()
progress = q.get(job["id"])
```

The existing site server exposes these routes using its existing local-host/origin checks and POST token guard:

| Route | Purpose |
|---|---|
| GET `/api/backtest-jobs` | Latest 50 jobs and coordinator status |
| POST `/api/backtest-jobs` | Submit `{engine, config, workers, dataset_profile?, execution_profile?}` and start coordinator |
| GET `/api/backtest-jobs/JOB_ID` | Task progress, attempts, flags and events |
| POST `/api/backtest-jobs/JOB_ID/cancel` | Cancel, with an empty JSON object |
| POST `/api/backtest-jobs/JOB_ID/resume` | Resume; optional `workers` |
| GET `/api/backtest-jobs/JOB_ID/results` | Published, paginated stock results; same PF/trade-count filters |

Results are unavailable through the final-results interface while a job is cancelled or incomplete. Unresolved intraday claims remain excluded from PF filters and last in numeric sorts. No existing data issue is promoted to PASS by successful job processing.

## Runtime limits

V1 targets the user's Linux/Python 3.14 environment, local storage, one user and a shared process namespace for site/coordinator. It is not a distributed queue, NFS deployment, Windows service, OS autostart setup or shared-capital intraday engine. The recorded tests cover process death and recovery, not a physical power-cut guarantee. Keep backups and investigate integrity blocks. No live orders are placed.

[Actual failure-injection, parity and API evidence](../outputs/background-jobs-20261227/REPORT.md). Two product milestones remain: results website, then release verification.
