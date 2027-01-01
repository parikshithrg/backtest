# Backtests — OS transition plan

Prepared 1 January 2027. This is a preservation and restart plan, not a new research run.

## Before changing the OS

1. Keep the original project at `/home/parikshith/Documents/Backtests` until the backup has been copied off this computer and verified there. The folder `Backtests OS Transition Backup` in Documents is a same-disk staging copy; it will be lost if that disk is erased.
2. Copy the **entire backup folder** to an external drive or independent storage. Allow at least 30 GB for the backup and another 30 GB for restoration. Do not copy only the documents: GitHub excludes most raw data, execution shards, operational databases and historical results.
3. In the copied backup folder run `python3 transition_backup.py verify --bundle .`. Wait for PASS. Keep the verification output. A checksum detects accidental damage; it is not an independent proof of the original research's correctness.
4. Confirm access to GitHub, your Codex account and any broker subscriptions separately. No passwords, Kite tokens, browser profiles or Codex authentication caches are included. Do not erase the OS before the external verification passes.

## What the backup contains

- `snapshot/project/`: source, tests, site, project documents, reports, raw/local data, saved experiments and durable queue data. Operational SQLite databases use SQLite's online backup API and integrity checks; frozen output databases retain their original bytes.
- `snapshot/manifest.json` and `.sha256`: per-file size/SHA-256 and snapshot receipt, checked by the existing release backup tool.
- `addendum/repository.bundle`: complete local Git refs/history, including this transition commit, for offline restoration.
- `addendum/release-verification-20261228/`: release evidence excluded by the older snapshot tool, separately inventoried.
- `Documents/`: convenient copies of project Markdown, PDF, HTML, diagrams and report authoring documents. Authoritative data and report tables remain in the snapshot.
- `extras_manifest.json`: checksums for the addendum and easy-access documents. `verification.json`: final verification receipt. `GIT_COMMIT.txt`: saved revision.

The original project is retained. Unrelated Workspace 2.0, Trading Mentorship, Downloads, private tradebooks and other Documents projects are outside this backup. Virtual environments, bytecode, logs, PID/lock files, browser sessions and credentials are deliberately excluded. Rebuild environments after migration.

The 44-slide research deck is a cloud document, not a local file. Its source and authoring material is in `reports/delivery-trend-research-deck/`; `Documents/CLOUD_DECK.md` records its page ID and export link. The cloud export currently returns an authenticated download link rather than a local PPTX. Download it while signed into the same account if a standalone deck is required before wiping the OS. The backup does not claim to contain a PPTX unless one is actually present.

## New OS and restoration

The tested execution platform is Linux x86_64, Python **3.14.4**. Install Git and Python 3.14. Windows users should use a Linux environment such as WSL; macOS requires a supported Linux VM/container for the existing worker/process controls. Native execution on a different platform is not certified by this migration.

Preserve the original Linux username and project path where possible: `/home/parikshith/Documents/Backtests`. Frozen requests/results contain absolute source identities. Do not edit historical manifests, hashes or economic inputs to hide relocation. A relocated read-only copy is possible; new executable runs require explicit path-bound identities and review.

1. Copy the external backup to the new machine, outside the intended restore directory.
2. Verify and restore (the destination must **not exist**):

```bash
cd '/path/to/Backtests OS Transition Backup'
python3 transition_backup.py verify --bundle .
python3 transition_backup.py restore --bundle . --destination /home/parikshith/Documents/Backtests
```

The helper verifies both manifests, restores the project and excluded release evidence, and rebuilds Git from its offline bundle, including tracked executable permissions. It refuses an existing destination and never overlays a live project. Keep the source backup unchanged. If a restore fails, preserve its error and inspect the partial destination before retrying; do not blindly delete existing files.

3. Check the repository:

```bash
cd /home/parikshith/Documents/Backtests
git status --short
git log -1 --oneline
git remote -v
```

The restored Git revision must match `GIT_COMMIT.txt`. Authenticate GitHub afresh before future pushes. Clone-only recovery is available from https://github.com/parikshithrg/backtest but is incomplete without the local data backup. Compressed published research exports can be expanded with `scripts/restore_research_git_exports.py` on a clone; full backup restoration already includes the originals.

4. Rebuild optional dependencies in a new environment if required:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-numerics.txt -r requirements-reports.txt
```

The site/backend use the standard library; NumPy and report dependencies are optional and pinned in those requirement files. Do not transfer old OS virtual environment binaries.

5. Verify without launching a new experiment:

```bash
python3 scripts/run_tests_isolated.py --workers 4
python3 scripts/backtest_jobs.py worker-status
python3 scripts/backtest_jobs.py list
```

Previous release evidence: 145 isolated modules, 1,270 tests passed, four optional skips. Single-process discovery has a documented order-sensitive Decimal precision assertion (28 versus 60 digits); do not rewrite frozen fixtures/economic results to make this disappear. The isolated runner is the recorded verification route. New helper tests are recorded separately.

6. Start the local service and worker:

```bash
python3 scripts/backtest_jobs.py start
python3 site/server.py --port 8521
```

Open http://127.0.0.1:8521/?view=results. Check saved stock-wise results and historical job details. Do not automatically launch refreshes, collections or new backtests. Kite sessions are memory-only and must be reconnected when a later authorized data operation requires them. The website's server remains in its terminal; use a second terminal for other commands. Stop the worker with `python3 scripts/backtest_jobs.py stop` when needed.

## Resume with Codex

Install Codex and sign into the correct account. Open the restored Backtests folder. Read `AGENTS.md`, `README.md`, `MEMORY.md`, `MILESTONES.md`, `docs/DECISIONS.md`, then `docs/CODEX_HANDOFF_OS_TRANSITION.md`. Chat history is not required for continuity and is not guaranteed to migrate automatically. Paste:

> Resume the Backtests project from docs/CODEX_HANDOFF_OS_TRANSITION.md. Verify the backup/revision and saved state first. Preserve frozen inputs and unresolved limitations. Summarize where we stopped, then wait for my next research instruction. Do not recollect data, tune strategies or launch experiments automatically.

The local `verification.json` and Git revision are the authoritative backup receipts. Migration is complete only after the off-device copy, restore and new-machine checks succeed. Those future steps cannot be certified from the old OS.

## Packaging checks on the old OS

The transition helper passed a synthetic end-to-end snapshot/verify/offline-Git restore check, restored the separately preserved release evidence, refused an existing destination, rejected unsafe relative paths and detected a tampered addendum file. The full local backup gets its own file-count/byte-count/SHA verification receipt; these checks do not substitute for an off-device copy or a new-OS smoke check.
