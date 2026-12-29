# Kite quality assessment and publication

The user authorised priorities 1–2: one parallel assessment of all 500 stocks, then usable daily and native five-minute publications with unresolved issues visible. No strategy run or live-order action is part of this task.

Policy is frozen before assessment in `config/kite_quality_policy_v1.json`. Usable means **conditional single-timeframe analytical observations**, not certified historical execution inputs. The provider-adjusted price basis is retained. Historical raw-rupee sizing, fees, liquidity, shorting eligibility, event completeness and point-in-time knowledge remain unverified. No parameter selection or profitability filtering occurs.

Six worker processes each assess independent stocks. Every one of the 24,500 successful source payloads is re-read and SHA-checked, and every candle is re-parsed. The coordinator owns final catalog publication. Workers produce separate artifacts; neither the collection ledger nor source captures are edited.

Each timeframe has a structurally valid observed stream, a stricter usable stream, a quarantine/audit stream, session quality records and analytical windows. Exact duplicate daily observations are removed only from the normalized stream with a traceable audit entry. Conflicting copies and structurally invalid rows are quarantined. Missing prices are never filled.

Five-minute usable sessions must contain all 75 valid regular-template starts from 09:15 to 15:25 IST. Special sessions and possible historical schedule changes remain in the observed stream with a review flag rather than being declared erroneous. Entire affected sessions are excluded from the strict usable stream to avoid silently carrying trades through an unknown interval. Daily observations remain usable in isolation when structurally valid; discrepancies against intraday ranges block mixed-timeframe use, not the independent analytical series.

Analytical windows reset at excluded sessions, internally missing raw-NSE-observed stock sessions and known rights/merger/demerger boundaries. Warm-up length and minimum trade counts belong to strategy evaluation later. An uninterrupted observed window is not proof of a complete exchange calendar.

BE/RR securities are kept in the 500-stock assessment, with eligibility flags. Reference data availability is not admission to intraday shorting or delivery execution. Raw and provider-adjusted series must not be combined as one rupee price series or adjusted twice.

Published profiles live under a new `data/kite_datasets` namespace. Its latest pointer is separate from the existing raw-NSE backtest dataset pointer. Publication never changes old results or silently wires the new data into the execution engine.

## Actual publication

Version: `8f9cbfda4268eecc9ffd370d2c79c3374549a09241b9839ebf949e5c6d3d3c35`.

All 500 assessments and 24,500 native requests completed without processing or source-integrity failure. Source rows reconciled to valid observed rows, quarantined invalid rows and traceable duplicate removals. Usable daily rows: **1,899,275**. Usable five-minute rows: **82,705,800**. All 500 members have observations, with 497 ordinary equities and three REIT reference series; availability does not certify trading eligibility.

The per-stock observed and usable `.csv.gz` streams include timestamp, OHLCV, source task ID, native row number and analytical window ID. Session flags are separate `.jsonl.gz` artifacts; windows, original source references and hashes are bound in each stock's assessment. Exact source timestamps are canonicalized to equivalent ISO IST notation; numeric prices are not rescaled.

```python
import json
from pathlib import Path
from backtests.kite_quality import AnalyticalDataset

root = Path('/home/parikshith/Documents/Backtests')
latest = json.loads((root / 'data/kite_datasets/latest.json').read_text())
dataset = AnalyticalDataset(root / latest['path'], '5minute')
metadata = dataset.assessment('RELIANCE')
for row in dataset.rows('RELIANCE', role='usable'):
    # Analytical data only; execution_ready is False in the profile.
    pass
```

Use `PYTHONPATH=src` from the project root. The reader verifies catalog, stock metadata and selected stream checksums before yielding data. It is not an adapter to the existing raw-price execution engine. `mixed_timeframe_allowed` in session diagnostics means only that no range discrepancy was found for that session; the global mixed-timeframe basis and execution certification remain false.

Evidence: `outputs/kite-quality-20261227/REPORT.md`, `stock_quality.csv`, `independent_verification.json`, and the source/code copies in `input_capsule/`. No strategy was run during publication.
