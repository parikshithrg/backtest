# Unified backtest backend — product milestone 1

The backend exposes one synchronous Python service and one command-line interface for explicit SMA-crossover experiments. It supports independent stock accounts and true shared cash. The existing sealed research modules and results remain unchanged.

This milestone implements the backend interface. Incremental refresh and active dataset selection are now integrated; see DATA_REFRESH_INTEGRATION.md. Durable background scheduling and the website results workspace are subsequent product milestones. The existing site is not wired to this service yet.

## Run it

From `/home/parikshith/Documents/Backtests`:

```bash
python3 scripts/backtest.py validate --config config/backtests/reliance_baseline.json
python3 scripts/backtest.py run --config config/backtests/reliance_baseline.json --workers 4
python3 scripts/backtest.py run --config config/backtests/nifty500_baseline.json --workers 4
python3 scripts/backtest.py run --config config/backtests/shared_regime_replay.json
python3 scripts/backtest.py list
python3 scripts/backtest.py show --run-id RUN_ID
python3 scripts/backtest.py results --run-id RUN_ID --path CENTRAL_STOP_FIRST_NATIVE --min-trades 20 --min-pf 1 --sort-by individual_stock_profit_factor --descending
```

The PF threshold is inclusive for this query; this query is a result filter, not a validated stock-selection rule. `catalog` returns the strategy registry and current dataset metadata. `--run-root PATH` selects a separate output directory. Commands return JSON; invalid requests fail with a clear error and nonzero exit code.

## Python interface

```python
from backtests.backtest_service import BacktestService

service = BacktestService()
validated = service.validate({
    'symbols': ['RELIANCE', 'TCS'],
    'start': '2016-01-01',
    'end': '2026-11-30',
    'fast': 20,
    'slow': 50,
    'initial_cash': '100000',
    'allocation_notional': '25000',
    'stop_fraction': '0.05',
    'target_fraction': '0.10',
    'regime': 'NIFTY50_SMA200',
})
run = service.execute(validated['spec'], workers=4)
rows = service.stock_rows(run['run_id'], path='CENTRAL_STOP_FIRST_NATIVE',
                          min_trades=20, sort_by='individual_stock_profit_factor',
                          descending=True)
```

Use `PYTHONPATH=src` when importing the package directly from this checkout. The CLI sets its import path automatically. Construct a new service instance after refresh to select the new active version.

## Configuration

| Field | Supported values / default |
|---|---|
| strategy | SMA_CROSSOVER only for this release |
| mode | INDEPENDENT or SHARED; default INDEPENDENT |
| symbols / universe | Explicit available symbols OR NIFTY500; no silent unknown-symbol deletion |
| start / end | Dates within the selected snapshot scope; end later than start |
| fast / slow | Integers 1≤fast<slow≤500; default20/50 |
| initial_cash | Positive whole-paise model cash; default100000 |
| allocation_notional | Positive whole-paise entry budget ≤cash; default25000 |
| stop_fraction / target_fraction | Positive decimal fractions; defaults0.05/0.10 |
| regime | NONE, NIFTY50_SMA200 or MATCHED_COVERAGE |
| costs | Any explicit nonempty subset of LIGHT/CENTRAL/HEAVY; defaultall |
| branches | STOP_FIRST/TARGET_FIRST; defaultboth |
| max_positions | SHARED position/claim slot cap; default4 |
| priority | SHARED SYMBOL_ASC or SYMBOL_DESC; defaultSYMBOL_ASC |

`workers` is an operational argument, not an economic setting or run identity. It parallelizes independent-stock execution. Shared-capital scenario evaluation is currently synchronous and reports one execution worker. `max_positions` and `priority` do not constrain independent per-stock accounts; this is explicitly stated in validation warnings.

Unknown settings and unsupported strategies are rejected. Values are normalized to canonical strings/enums and sorted choices before hashing. No automatic strategy/parameter optimization is provided. Tick-incompatible brackets can still fail for a particular stock/price; independent failures remain explicit ERROR rows with unavailable PF, not invented zero PF. A failed shared simulation does not publish a successful portfolio.

## Date windows and execution

Historical indicator warm-up is retained before the requested start date. Accounts start flat; there are no pre-start orders or result marks. Current/future closes cannot affect an earlier cross. Regime gating only suppresses new BUY crosses; it does not disable exits or retry a skipped cross without a new signal.

The models retain prior-close whole-share sizing, adverse tick/slippage treatment, gap rejection, prior-volume capacity, cash delays, brackets, end-open positions and source-action limitations. Supported integer actions adjust units; unsupported boundaries separate independent episodes or lock held shared claims without resetting cash. Shared settlement uses concatenated retained stock-session dates across episodes, an explicit model convention.

All declared source LOW sensitivities are retained. In independent mode an alternative LOW path can cover only the episodes for which it is declared; read `observed_start`, `observed_end` and episode count rather than assuming every path spans identical full history.

## Data versions and records

The first adapter consumes the frozen available-data v3 packets for all500labels. A refreshed active version is now selected by default; --dataset-profile explicitly selects an older snapshot. The versioned catalog is `config/backtests/datasets/frozen_available_v3.json`; it binds each compressed packet hash, coverage, source flags and the earlier source release. The backtest run itself does not fetch data or certify complete economic history; the separate refresh action publishes new versions. The three RR trusts remain visible exclusions.

Run identity binds canonical settings, selected symbol packets, dataset/profile version, relevant code hashes and benchmark inputs where used. Complete results are cached across worker-count changes. Cached artifacts are hash-checked before use. Intentional engine/data updates create a different identity; previous saved results remain readable with their recorded provenance.

Outputs under `outputs/product-backtests/RUN_ID/`:

- `manifest.json`: exact settings and input/code identities.
- `record.json`: status and result locations.
- `stock_results.json` / `.csv`: individual PF, sample counts, P&L and data flags.
- `portfolio_results.json` / `.csv`: shared-account outcomes only; independent results are never summed into a portfolio.
- `stocks/*.json.gz` or `shared.json.gz`: detailed trade/fill/mark ledgers.
- `artifacts.json`: saved-output checksums.

Statuses distinguish COMPLETE, COMPLETE_WITH_EXCLUSIONS, PARTIAL and FAILED. No-data windows and unsupported assets have unavailable PF. The synchronous registry is not yet a durable queue: cancellation, per-task resume and automated recovery belong to product milestone3.

## Verified behavior

- All926project tests passed, including canonical validation, per-run isolation, date warm-up, shared accounting, cache/source versions, corruption detection and explicit runtime errors.
- Actual universe execution:497completed stocks,3visible exclusions,2,991result rows. Every2,988comparable stock/path rows matches the earlier baseline across14,940 independent arithmetic checks.
- Custom TCS configuration (cash200000, budget10000, SMA5/15, stop3%, target7%, HEAVY/TARGET_FIRST): final model equity187987.90,62closed trades.
- Seven-stock shared replay: final equity73138.75 and120closed trades, matching the earlier shared result.

These are implementation/parity checks, not new evidence of a profitable strategy. Historical action/identity/survivorship, costs and publication timing limitations remain. Those validation runs used the frozen November snapshot. Current refreshed stock/index inputs reach2026-12-24, with per-stock usable-window exceptions; exact older replay requires selecting the frozen profile. Prospective research remains separate and inactive.
