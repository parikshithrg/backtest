# Daily-stock data foundation

Implemented 25 November 2026 in the independent Backtests project. This is a data-loading and study-input foundation. No strategy-performance result is implied.

```mermaid
flowchart TD
    A[Input NSE symbol or exact company name] --> B[Resolve security identity and NSE listing date]
    B --> C[Fetch daily prices, action observations and calendar reference]
    C --> D[Preserve raw sources and fingerprints]
    D --> E[Normalise and validate]
    E --> F{Structural checks pass?}
    F -->|No| G[Quarantine and report errors]
    F -->|Yes| H[Seal versioned dataset with warnings]
    H --> I{Chosen study requirements pass?}
    I -->|No| J[Block handoff and state reason]
    I -->|Yes| K[Export immutable inputs or dispatch registered research runner]
```

## Usage

Pull a stock and export selected study fields in one command:

```bash
python3 /home/parikshith/Documents/Backtests/scripts/market_data.py pull NSE:ITC \
  --start 2026-11-02 --end 2026-11-20 --completed-through 2026-11-24 \
  --study-spec /home/parikshith/Documents/Backtests/data/reference/study_specs/close_data_probe.json \
  --output /home/parikshith/Documents/Backtests/outputs/itc-study-inputs.json
```

Replace `NSE:ITC` with the requested current NSE EQ symbol or exact company name. Omitting `--start` requests history from the current NSE master's listing date, subject to source availability. This does not establish original IPO coverage on another exchange. Omitting the end/cutoff uses yesterday in Asia/Kolkata conservatively. An explicit completed-through date is a caller assertion, not exchange certification.

Inspect, reuse or compare sealed versions:

```bash
python3 /home/parikshith/Documents/Backtests/scripts/market_data.py inspect DATASET_ID
python3 /home/parikshith/Documents/Backtests/scripts/market_data.py prepare DATASET_ID \
  --spec /home/parikshith/Documents/Backtests/data/reference/study_specs/close_data_probe.json \
  --output /home/parikshith/Documents/Backtests/outputs/study-inputs.json
python3 /home/parikshith/Documents/Backtests/scripts/market_data.py probe DATASET_ID --min-bars 252
python3 /home/parikshith/Documents/Backtests/scripts/market_data.py diff OLD_DATASET_ID NEW_DATASET_ID
```

`probe` checks handoff and row range; it is not a trading strategy. Add `--refresh` to pull again from sources. Old captures and datasets remain intact. Changed exports require a new output path.

Offline imports use the same validation:

```bash
python3 /home/parikshith/Documents/Backtests/scripts/market_data.py import NSE:RELIANCE \
  --master-csv /home/parikshith/Documents/Backtests/data/raw/RELIANCE/2026-11-23/nse_equity_security_master.csv \
  --prices /home/parikshith/Documents/Backtests/data/processed/RELIANCE/daily_prices_nse.csv \
  --start 2000-01-01 --end 2026-11-20 --completed-through 2026-11-24
```

CSV columns: `symbol,open,high,low,close,volume` and either `session` or `session_date`. `series` defaults to EQ. Optional previous-close, exchange, currency and price-basis fields are checked. Missing price basis means the caller declares raw exchange prices; adjusted prices must not be declared raw. Optional `--calendar-json` accepts an ISO-date array. Optional `--actions-json` accepts observations with `ex_date`, optional `record_date`, and `purpose`. Imported files are declarations, not independently verified evidence. Missing action files do not certify absence of corporate actions. Import also accepts `--study-spec` and `--output`.

## Study interface

Each `StudySpec` declares runner identity, minimum history including its warm-up requirement, required price fields, capabilities and warning codes to reject. `StudyRegistry.register(spec, callable, version=...)` connects a research runner. `registry.run(store, dataset_id, runner_id)` verifies integrity and requirements before calling it. Prepared records and instrument identity are read-only. Handoffs/results carry dataset and preparation IDs; registry results also carry runner version. Archive study code/configuration separately.

Structural failures always block. Warnings are visible and each study can refuse them. Known issues are rechecked against the current issue registry, preventing old datasets from bypassing newly recorded conflicts. There is no automatic repair, forward fill, price adjustment, strategy fitting or parameter optimisation.

## Validation and storage

- Resolve exact exchange/symbol/series/ISIN identity. Initial coverage is current NSE EQ securities; renamed, delisted, non-EQ and cross-exchange histories require additional adapters.
- Check dates/cutoff, finite positive OHLC ranges and whole nonnegative volume. Quarantine malformed rows. Log identical duplicates; reject conflicting duplicates.
- Report missing/extra reference sessions, previous-close discontinuities, missing previous closes, zero volume, large overnight moves and known conflicts. A Nifty reference is not an exhaustive exchange calendar; absent calendars remain unverified.
- Preserve source bytes, request URL, timestamps and SHA256 fingerprints. Recheck raw and sealed-file hashes before study preparation.
- Cache successful windows. Rerunning an interrupted pull reuses them and retries missing requests. Failed jobs remain visible; requests are not silently skipped. Historical responses are cached until refresh; the master has a one-day cache lifetime. There is no scheduled auto-refresh.
- Store objects, capture records, jobs and sealed versions under `data/market_store/`, excluded from version control. Back up this cache when retaining reproducible studies.

The network adapter uses public NSE history, corporate-action and reference-index endpoints. Schema changes, refusals or outages stop the pull. There is no challenge bypass or fabricated fallback. The provider interface permits later licensed/Kite adapters without replacing validation and study contracts.

## Verification

All **136 tests pass**: 121 existing tests and 15 foundation checks. Coverage includes identity, cutoffs/windows, corruption, invalid/duplicate bars, cache refresh, HTTP refusal, interrupted-pull resume, schema/truncation, field conflicts and study/engine admission.

Actual smoke evidence: `outputs/data-foundation-v1/verification.json`.

| Input | Rows | Range | Result |
|---|---:|---|---|
| ITC, live NSE pull | 15 | 2–20 November 2026 | No structural errors; calendar reference-only |
| Reliance, stored raw CSV import | 6,686 | 3 January 2000–20 November 2026 | No structural errors; conflict/action warnings retained |

A repeat ITC pull/export succeeded from cache without network. Both datasets reached a registered close-data diagnostic. Reliance's low-field handoff correctly failed for the unresolved 10 July 2017 conflict. The original Reliance SHA256 remains `91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98`.

## Remaining admission work

The foundation is ready for pulling, loading, validation and declared research-input handoff. **Historical execution/P&L remains blocked** pending admitted event treatment, dated costs, settlement and relevant source discrepancies. Action observations are not complete causal replay terms. Raw closes across bonuses/demergers are not an adjusted total-return series. Independent source checks remain necessary for each real study; Reliance's manual archival verification does not automatically apply to other stocks.

The existing synthetic engine rejects historical-origin bars. No historical strategy or walk-forward result was produced. Milestone 3 remains in progress; four original milestones remain.
