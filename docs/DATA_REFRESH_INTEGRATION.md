# Data-refresh integration — product milestone 2

The unified backend now uses the active immutable dataset version. A refresh collects missing public NSE price archives, overlapping corporate-action records and new Nifty 50 closes, verifies retained source captures, publishes a new version, and activates it only when content changed. Earlier datasets and completed backtests remain available.

## Commands

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/backtest.py refresh --through 2026-12-25 --workers 4
python3 scripts/backtest.py refresh-status
python3 scripts/backtest.py datasets
python3 scripts/backtest.py catalog
python3 scripts/backtest.py run --config config/backtests/refreshed_universe.json --workers 4
```

Without `--through`, the refresh targets yesterday in Asia/Kolkata according to the machine clock. Supply an explicit date when reviewing a particular completed period. The requested cutoff is not a claim that every requested date has a published archive.

Select the previous snapshot explicitly when reproducing an older experiment:

```bash
python3 scripts/backtest.py run --dataset-profile config/backtests/datasets/frozen_available_v3.json --config config/backtests/reliance_baseline.json
```

`--no-activate` publishes a candidate version without selecting it as the default. `--bundle FILE` replays a previously collected refresh bundle without network access; parsed rows must reproduce the retained native captures exactly. It is not an unchecked price import.

## Python interface

```python
from backtests.data_refresh_service import DataRefreshService
from backtests.backtest_service import BacktestService

refresh = DataRefreshService()
record = refresh.refresh('2026-12-25', workers=4)
versions = refresh.versions()
backend = BacktestService()  # selects the active version
validated = backend.validate({'symbols': ['TCS']})
```

A service instance remains bound to its selected version. Construct a fresh instance after a refresh to use the new active profile. A run records the selected profile/version and its own benchmark, so dataset updates create different run identities.

## Collection and publication behavior

- Price archives are fetched once per candidate date and shared across the existing500-symbol catalog. Requests are limited to1–4workers and a366-day refresh tail. This does not silently launch historical backfills or revise index membership.
- Corporate actions use a30-day overlap to collect late/revised records. This overlap does not certify complete action history. Price collection primarily fills the missing tail; it is not a full historical-correction sweep.
- Source body hashes and parser outputs are verified before publication. Archive errors, empty replies, rejected actions and index failures remain explicit receipts. Weekdays are request candidates, not a certified trading calendar;404does not prove a holiday.
- New raw versions and source references are preserved. Conflicting prices are quarantined rather than choosing a favorable value. Unavailable action coverage creates a retained source boundary for new data, not fabricated continuity.
- Publication is serialized and immutable. Unchanged packets are reused. Replaying the identical bundle against the same parent returns the same snapshot and publishes zero additional source versions.
- The active pointer is checksum-verified and updated atomically. A failed/no-content-change refresh cannot advance observed coverage or replace the active version. Concurrent stale-parent activation is refused rather than overwriting a newer active selection.
- Benchmark profiles are dataset-bound. Conflicted benchmark dates and contaminated200-observation windows become UNKNOWN for entry gating. Missing inputs are not forward-filled.

## Freshness has two dates

`latest_observed` is the newest stored quote. `latest_usable` / `source_usable_end` is the newest quote retained in a prepared episode. Unsupported economic boundaries, invalid bars and the current minimum52-observation segment policy can make the latter older. Raw observations are retained even when not yet usable by the prepared baseline input policy.

The backend bounds requested dates by the selected dataset's actual observed end; actual per-stock result windows can end earlier. Refresh attempts and receipts separately retain the requested cutoff, capture retrieval times, warnings and failures. Activation time must not be displayed as a market observation date.

## Actual integration check

Requestedthrough:2026-12-25. The live public-source request collected:

| Component | Actual returned content |
|---|---:|
| New stock price rows | 9,000 |
| Corporate-action source records | 65 |
| New Nifty 50 closes | 23 |
| Successful source requests | 20 |
| Unavailable source requests | 1:25Decemberarchive404 |

All500latestobserved stock dates and the updated index end2026-12-24. The snapshot contains2,000,219retained prepared observations. Prepared latest usable dates are2026-12-24for495stocks,2026-12-22forBOSCHLTD,2026-10-12forOLAELEC, and unavailable for three unsupported trusts.

BOSCHLTD has an unsupported compound unit event on23December, with only two later observations. OLAELEC has a rights boundary on13October and only51later observations under the current preparation policy. These are explicit source-preparation limitations, not missing latest quotes or silent refresh successes.

A fresh full-universe regime backtest completed with497stocks and3visible exclusions using the new profile and its index. Independent review checked all500detailledgers and92new-period buys against native opening prices/prior bullish gates. Old completed backtests remain readable. All944projecttests passed, including replay, failures, raw-source tampering, version selection, new-date validation, benchmark conflicts and truthful usable dates.

Detailed evidence and the500-stock freshness table are in `outputs/refresh-integration/` and `outputs/refresh-integration-review/`.

## Boundaries of this milestone

Refresh is a synchronous, manually invoked service/CLI action. A durable background queue, cancellation/resume and website refresh/results controls are still later product milestones. No live-order or prospective-study activation is performed. Current membership remains the parent catalog; historical identity, corporate-action completeness, source availability and modeled execution limitations remain visible.

Three product milestones remain: durable background execution, results website, release verification. The separate prospective research milestone remains inactive.
