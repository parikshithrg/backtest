# Native Kite NIFTY 500 collection

User authorised full collection after reviewing the pilot, using **native five-minute candles for intraday and daily candles for delivery**, with source issues retained. This supersedes the prior collection pause; it does not authorise strategy runs, live orders or automatic replacement of released datasets.

## Scope and sources

- Official constituent source: `https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv`, captured 27 December 2026; exactly 500 members, matching the existing project universe. Metadata and source bytes are under `data/kite_collection/universe/`.
- 496 EQ, one BE (STLTECH), three RR (BAGMANE/BIRET/EMBASSY). Non-EQ status and current provider suffixes remain flagged. Collecting a security does not certify cash intraday eligibility.
- Five-minute scope: 1 January 2015–26 December 2026, 100-calendar-day chunks: **22,000 planned requests**. This does not establish universal availability from 2015; actual first/last observations are separate.
- Daily scope: 1 January 2000–26 December 2026, 2,000-calendar-day chunks: **2,500 planned requests**.
- Current constituent selection is retrospective, not a point-in-time historical universe. Provider token continuity and corporate-action adjustment completeness are not certified.
- The requested cutoff can be a weekend/holiday. Completed requests do not advance latest observed dates beyond actual returned data.

## Operation

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_kite_nifty500.py --serve
```

Open `http://127.0.0.1:8524`. Credentials are supplied only through the local form and held in process memory. Fresh Kite request tokens are exchanged without storing the authentication response. The same page shows progress, issue counts and pause/resume controls. If the session expires, completed requests stay saved; reconnect to resume pending requests.

Three I/O workers share a single limiter spacing request starts by at least 0.4 seconds (**2.5 requests/second**, below the documented three historical requests/second). A 429 imposes a shared backoff. Transient errors get at most four attempts per pending task; persistent errors remain visible. No other collector should simultaneously consume the same API key's allowance.

The coordinator owns database writes; workers only fetch. Newest windows are prioritised across symbols. Daily and five-minute jobs share the same queue and limiter. A process-level service lock prevents a second collection server for this store. Server restart resets interrupted RUNNING tasks to PENDING; COMPLETE tasks are retained.

At the configured limit, 24,500 requests have a transport-only minimum of about **2 hours 43 minutes**. Actual time depends on latency, retries, login availability and storage work; this is not a completion promise.

```bash
python3 scripts/collect_kite_nifty500.py --status
python3 scripts/audit_kite_collection.py
```

The audit reads a SQLite snapshot, samples native response hashes/row counts, exports per-stock progress and source flags, and looks for daily sessions lacking intraday data only inside already-completed intraday request windows. Pending history is not labeled a missing source session. Audit outputs are under `outputs/kite-collection-audits/`.

## Storage and interpretation

- `data/kite_collection/plan.json`: frozen universe, ranges, thresholds and request plan.
- `collection.sqlite3`: request states, instrument mapping, receipts, daily/intraday session aggregates and flags.
- `objects/<prefix>/<SHA256>.json.gz`: immutable compressed native response bytes; checksums refer to the decompressed bytes. Instrument CSV responses use the same content-addressed container.
- `runtime.json` / `progress.json`: operational status. The live endpoint reads actual committed database progress.

Progress means successfully captured and parsed chunks divided by **24,500 planned chunks**. It is not a percentage of clean history, listing-to-present completeness, market coverage or backtest readiness. Unmapped/error chunks remain distinct; empty successful windows remain recorded and flagged.

Flags include invalid OHLCV, duplicate or unordered timestamps, unexpected timezone/alignment, missing regular-template five-minute slots, nonstandard sessions, empty windows, current non-EQ series and daily/intraday range differences. The range-difference diagnostic uses a prespecified threshold of max(₹0.05, 0.1% of the daily field), which is not a claim that all flagged differences are errors or all smaller differences are harmless. Special-session and no-trade causes require independent evidence. Known hidden one-minute pilot gaps remain explicitly flagged even where five-minute counts look complete.

No interpolated candles, price rescaling or automatic corporate-action reapplication. Provider-adjusted Kite snapshots stay separate from raw NSE data. Individual requests have capture times; a multi-hour collection is not an atomic provider-wide snapshot. Original warehouse, sealed research results and the active backtest dataset remain untouched.

Seven focused offline tests cover range partitioning, shared throttling, source flags, special sessions, durable recording/resume, expired authentication and declared series suffix mapping. These verify collector mechanics, not historical data completeness or a trading edge.
