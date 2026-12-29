# Reliable background execution — completed

Implemented 28 December 2026. Scheduling/persistence only; calculation engines, strategy parameters, source admission and unresolved data flags are unchanged. **Two product milestones remain: results website and release verification.**

## What now works

| Capability | Implemented behavior |
|---|---|
| Durable queue | SQLite WAL/FULL, immutable job request, attempt and task journal |
| Parallel calculation | One active job with up to four independent stock workers |
| Progress | Stock/portfolio checkpoint counts, active symbols, heartbeat, publication phase |
| Cancel | Stops only the isolated job process group; preserves committed work |
| Restart/resume | Reuses verified stock checkpoints; unfinished stocks rerun without duplicating their ledger |
| Shared cash | One atomic portfolio task; no artificial per-stock shared-cash checkpoints |
| Frozen inputs | Explicit profile versions and code/data hashes at submission; changes block reuse |
| Publication | Verified complete results renamed atomically; recovery adopts an existing verified publication |
| Idempotence | Duplicate submit returns the same job; backend economic run IDs remain unchanged |
| Website integration | Authenticated localhost API for submit/status/cancel/resume/results; no new results UI yet |

The coordinator has been left running and idle on the local machine. It is detached from the browser and terminal. No OS boot/login service or automatic data-refresh schedule was installed; run the documented `start` command after reboot or deliberate worker shutdown.

## Real-data verification

| Case | Task units | Published stock/path rows | Result |
|---|---:|---:|---|
| Full five-minute intraday universe | 500 stocks | 3,000 | Matches all original stock trades, session diagnostics, summaries and metrics |
| Full daily delivery universe | 500 stocks | 501 | Matches all original stock ledgers and metrics, including exclusions/sensitivity rows |
| Three-stock shared-capital smoke | 1 portfolio | 3 | Matches original portfolio and stock ledgers |

No new parameter selection or statistical edge claim. These are operational reruns of the frozen studies. Unchanged backend IDs are preserved; queue IDs additionally bind scheduling code.

### Failure injection on the full intraday run

1. Killed the coordinator with SIGKILL after **12 committed stocks**. Parent-death handling stopped its isolated runner/pool.
2. Restarted the coordinator. It automatically recovered the unfinished job and retained the committed receipt hashes.
3. Cancelled after **24 committed stocks**. Cancellation completed in **0.343 seconds** in this test; incomplete results stayed unavailable through the final-results interface.
4. Resumed and completed all 500. Every committed pre-cancellation receipt was retained.
5. Independently compared all 500 stocks' final trades, session diagnostics and summaries with the synchronous baseline: **exact semantic parity**.

There are **500 unique checkpoint commits**, not 500 plus duplicate ledger entries. Eight unfinished stock tasks were dispatched twice after interruption/cancellation; all other stock tasks ran once. The queue attempt sequence is INTERRUPTED → CANCELLED → COMPLETE_WITH_FLAGS. This demonstrates recovery **when the coordinator is started again**, not an installed operating-system auto-restart service.

[Fault-recovery evidence](fault_recovery_verification.json) · [Delivery/shared parity](mode_parity_verification.json).

## Independent storage and API checks

- **999 tests PASS**, including 19 new queue/API fixtures for synchronous parity, input/checkpoint/request tamper, cancellation fencing, immutable publication adoption, duplicate submissions, strict flags, single coordinator and HTTP token/origin/page bounds.
- A separate read-only audit checked SQLite integrity, all **1,001 unique task commits**, **3,019 checkpoint files** and **2,011 published artifact files**. All three jobs are complete with their original backend states retained.
- The audit verified the live coordinator's exclusive lock and identity, plus **37 original source/calculation-code pins**. A consistent SQLite backup is saved as `queue_snapshot.sqlite3`.
- Eight real localhost status requests during active computation returned RUNNING with flags intact. Maximum observed status latency **13.3 ms**; mean **7.2 ms**. This is a measured local probe, not a future latency guarantee. Wrong-token writes were rejected.
- Scheduling/engine code pinned for this job is archived in `input_capsule`; immutable request manifests and per-attempt logs/receipts remain under the production queue.

[Storage audit](storage_audit.json) · [API probe](api_verification.json) · [Test log](test-suite.log) · [Operating manual](../../docs/BACKGROUND_JOBS.md).

## Unresolved evidence is preserved

The intraday queue result remains **COMPLETE_WITH_FLAGS**, with backend state **COMPLETE_WITH_UNRESOLVED**: all **188 unresolved execution paths across 42 stocks** remain unchanged. Price-basis exclusions, retrospective cohort selection, historical shortability, calendars, adjustment and execution/cost hypotheses remain visible. Successful computation is not historical execution certification.

Delivery remains **COMPLETE_WITH_EXCLUSIONS** with the original three trust exclusions and data flags. The shared smoke remains backend COMPLETE with its research warnings and modeled accounting assumptions. No price repairs, data refresh, source-selector change, eligibility waiver or new profit claims occurred.

Task progress can reach 100% while the job is PUBLISHING; final results require a separate committed publication marker. A stopped worker is reported offline; status reads do not steal ownership. Changed inputs/corrupt checkpoints require investigation rather than a silent rerun on different data.

## Next and remaining

**Next: results website**, using this queue/API to show stock-wise PF, sample counts, directional comparisons, ledgers, filters, progress and unresolved flags. Then **release verification** covering the assembled site, startup, reproducibility and backup/recovery. **Two product milestones remain.** One prospective research milestone stays separate/inactive.

Scoped collection: **0/4 milestones remaining (0% by count)**; **0/24,500 retrieval requests pending**. Neither number measures clean-history completeness or remaining development effort. V1 is a Linux/Python 3.14 local queue, not a distributed/Windows/OS-autostart deployment; process-failure recovery has been tested, physical power-loss behavior has not been certified.

Evidence directory retains its batch label `background-jobs-20261227`; actual execution times are recorded in the job/attempt records and completion receipt.
