# Five-minute cash intraday backend

The existing CLI now supports `--engine intraday`. Delivery remains the default and its runtime, active data selection and results are preserved. The intraday route is an offline, synchronous service with up to four independent stock workers, versioned run identities, source checksums and stock-wise results. It does not implement cross-stock shared intraday capital, a website control or a durable background queue.

## Execution contract

Default paths are long-only, short-only and combined long/short, each with stop-first and target-first ambiguity branches. Every stock/path has its own ₹1,00,000 account. The engine carries model equity across days but holds at most one position, with a ₹25,000 entry ceiling, 5% stop and 10% target. Short sale proceeds are restricted collateral, not extra spendable cash. These fixed defaults are an implementation diagnostic, without parameter optimization.

A true 20/50 SMA crossover uses completed five-minute closes. Indicators reset each session. Orders execute at the following bar open, with no new entry after 14:55 IST and scheduled manual flatten at 15:10. Market fills use 10 bp adverse slippage and a modeled ₹0.05 tick. Entry sizing and the 1% volume cap use the previous completed bar. New entries require a feasible modeled fill within the candle. Targets require penetration rather than touch. Exits on zero-volume or single-price bars are not fabricated; a failed mandatory exit locks the account and records the unresolved claim. Pending stop/market exit intents persist.

The fee model includes brokerage, STT, stamp duty, exchange/IPFT, SEBI and GST with correct long/short transaction sides. Rates are a frozen current-tariff scenario applied across history, not certified historical contract-note charges. See `config/intraday_cost_anchor_v1.json` and the report's primary source links.

## Data admission is conditional

Only published complete sessions enter the input stream. Current BE and RR instruments are blocked. Native five-minute aggregate open/high/low must match prepared raw NSE same-day values within ₹0.05, and known mixed-timeframe discrepancy dates are rejected. No price is scaled or repaired.

**This full-session gate and complete-session availability are retrospective cohort selection.** Matching OHL is a conservative consistency check, not certification of every quote, historical permission or ex-ante availability. SMA timing is causal within the selected session; the study as a whole is not a leakage-free historical trading policy. Existing calendar, corporate-action adjustment, identity, liquidity and shortability flags remain.

`EQ_RESEARCH_HYPOTHESIS` explicitly permits conditional model diagnostics on current EQ names. `STRICT_RECORDED` blocks absent dated permission evidence; no such historical feed is loaded in V1. It is not a hidden waiver of short eligibility. Unresolved execution paths are excluded from PF filtering and placed last in numeric sorts. Their closed-trade statistics remain available for audit, and ending equity remains unavailable.

## Reproduce the pinned universe diagnostic

Run from the Backtests folder:

```bash
python3 scripts/backtest.py run --engine intraday \
  --config outputs/intraday-engine-20261227/universe_config.json \
  --dataset-profile data/kite_datasets/versions/8f9cbfda4268eecc9ffd370d2c79c3374549a09241b9839ebf949e5c6d3d3c35/5minute_profile.json \
  --execution-profile data/backtest_refresh/datasets/50f9e98526cf8bbbcd9749550ed2a653f0eabed1ba12ce9ca9247dd5d920a003/profile.json \
  --run-root outputs/intraday-engine-20261227/runs --workers 4
```

Omitting the two profile flags intentionally uses the currently selected analytical and raw versions; refreshed inputs or changed code create a new run identity. The service rejects mutation of its loaded inputs. Identical inputs/config/code reuse verified cached artifacts, regardless of worker count. The saved run manifest and `input_capsule` preserve the exact hashes and code/policy copies used by this batch.

```bash
python3 scripts/backtest.py results --engine intraday \
  --run-root outputs/intraday-engine-20261227/runs \
  --run-id 5d4a3ccab8ec9603675d31e2e775e8ba562fdc9d8407fd078146aed3a3dd9ef0 \
  --path LONG_SHORT_STOP_FIRST --min-trades 20 --min-pf 1 \
  --sort-by individual_stock_profit_factor --descending

python3 scripts/verify_intraday_run.py \
  --run-id 5d4a3ccab8ec9603675d31e2e775e8ba562fdc9d8407fd078146aed3a3dd9ef0
```

These filters are inspection tools, not an automatic stock-selection policy. No-loss PF states and small samples remain explicit. Shared capital, temporal selection stability and statistical edge are not established by sorting full-history PF.

## Output layout

- `manifest.json`: immutable configuration, data and code identity.
- `record.json`: synchronous progress, state and processing errors.
- `stock_results.csv/json`: stock/path metrics and flags.
- `stocks/SYMBOL/trades.jsonl.gz`: closed trade legs, prices, charges and source references.
- `stocks/SYMBOL/sessions.jsonl.gz`: every session's gate state and NSE anchors.
- `stocks/SYMBOL/summary.json`: session counts, account locks and directional metrics.
- `artifacts.json`: checksums used for result integrity verification.

[Actual results and limits](../outputs/intraday-engine-20261227/REPORT.md). The independent verifier replays all session gates and recorded trades; it is not a second simulation of every unfilled opportunity. The next product milestone is durable background execution. Three product milestones remain, with unresolved data issues retained separately.
