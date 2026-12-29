# Daily analytical data connected to delivery execution

`daily_delivery.join_packet` joins published Kite daily usable closes to existing prepared raw NSE execution episodes. The product runtime accepts the explicit `KITE_ADJUSTED_CLOSE_RESEARCH_V1` episode mode. The default raw-forward-unit mode remains unchanged, and an attached research price without explicit mode is rejected.

Signals use only prior-session adjusted research closes. Raw exchange OHLCV continues to determine quantities, fills, stops, targets, charges, settlement and marks. Recorded integer events adjust shares but do not re-adjust the feature price. This contract is exploratory: provider retrospective adjustment and historical information availability are not certified.

The adapter preserves row-level source task, source row number, source payload SHA and assessment hashes. It resets at either source window/episode boundary, absent research row, or skipped research observation. Unsupported raw economic events and all assessment issue codes remain visible. No interpolation, repair, fitted scale factors or source substitution occurs. Three RR instruments remain reference-only. Short windows remain available and may produce no trade.

## Reproduce

From the Backtests folder:

```bash
python3 scripts/publish_daily_delivery.py --workers 4
python3 scripts/verify_daily_delivery.py
```

The separately published selector is `data/daily_delivery/latest.json`; its `profile_path` can be passed to the existing service or `scripts/backtest.py --dataset-profile`. It does **not** change `data/backtest_refresh/active.json`. For the published integration batch:

```bash
python3 scripts/backtest.py run \
  --dataset-profile data/daily_delivery/versions/6b550b9d563e683e4e3d94f75cf9b6c1b22a664a646675e1a7a9d2e72e0f3b40/profile.json \
  --config outputs/daily-delivery-20261227/baseline_config.json \
  --run-root outputs/daily-delivery-20261227/runs --workers 4
```

Changing engine code creates a new run identity; this is not a request to reuse old outcomes as fresh evidence. Publication pins detect changed source artifacts. No API credentials or network calls are needed for joining or executing these stored inputs.

[Actual results, coverage and limitations](../outputs/daily-delivery-20261227/REPORT.md). The existing stock-wise result filters, detailed ledgers, costs, independent and shared capital modes work through the same backend. This task adds no website control or background scheduler and does not implement five-minute execution.
