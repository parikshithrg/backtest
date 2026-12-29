# NIFTY 500 quality assessment and dataset publication

**Complete: 500/500 stocks assessed with six offline worker processes; daily and native five-minute research datasets published.**

| Timeframe | Native source rows | Structurally valid observed | Strict usable rows | Invalid source rows quarantined | Identical copies removed |
|---|---:|---:|---:|---:|---:|
| Daily | 1,899,915 | 1,899,275 | 1,899,275 | 636 | 4 |
| Five-minute | 86,407,477 | 86,385,351 | 82,705,800 | 22,126 | 0 |

## Usability and limits

- All 500 constituents have published usable analytical observations in both timeframes: 497 ordinary equities and three reference-only REIT securities. The BE member and historical intraday long/short eligibility remain flagged.
- Daily usable observations span 3 January 2000–24 December 2026 across the universe; five-minute usable observations span 2 February 2015–24 December 2026. Individual start/end dates and windows vary.
- The five-minute strict stream retains 95.716% of native rows. It excludes malformed, incomplete and nonstandard sessions as a whole; those exclusions are not a declaration that all special-session or missing-template cases are provider errors.
- 116,693 stock/session daily-versus-intraday range differences remain flagged in each timeframe. They block treating the two price bases as interchangeable; they do not remove otherwise valid independent single-timeframe observations.
- HDFCBANK/INFY 18 and 23 September 2019 remain excluded from strict five-minute study windows, including the hidden one-minute absence retained from the pilot. RELIANCE 2017 basis differences remain visible.
- No candles were interpolated or prices rescaled. Identical daily copies are removed only from normalized streams with source pointers retained in audit records. Every native source capture remains unchanged.
- Known rights/merger/demerger boundaries, excluded sessions and internally absent raw-NSE-observed stock sessions reset analytical windows. Longest windows and actual counts are in stock_quality.csv; no strategy-specific minimum or profitability screen was applied.
- These are **conditional single-timeframe analytical research datasets, not execution-certified inputs**. Historical traded-price units, cash distributions, fees, liquidity, calendars, corporate-action completeness, information timing and shorting eligibility remain separate limitations. Current constituent selection is retrospective.

## Validation

- All 24,500 successful source responses were SHA-verified, re-parsed and matched to their native request bindings and row counts.
- Coordinator verified all per-stock output checksums before publishing READY and the separate latest pointer.
- Four known-answer tests passed for structural rejection, duplicate handling, gap/window segmentation and native checksum failures.
- Independent verification reconciled all 1,000 stock/timeframe assessments and their window totals. It counted selected full CSV streams and replayed 54 deterministic source rows across nine stocks and both timeframes. This does not claim a second independent replay of every output row.
- Old active raw-NSE backtest pointer, prior research manifest and collection plan/completion receipt checksums are unchanged. No strategy runs or backtest-engine activation occurred.

## Artifacts

- [Daily profile](/home/parikshith/Documents/Backtests/data/kite_datasets/versions/8f9cbfda4268eecc9ffd370d2c79c3374549a09241b9839ebf949e5c6d3d3c35/day_profile.json)
- [Five-minute profile](/home/parikshith/Documents/Backtests/data/kite_datasets/versions/8f9cbfda4268eecc9ffd370d2c79c3374549a09241b9839ebf949e5c6d3d3c35/5minute_profile.json)
- [Version manifest](/home/parikshith/Documents/Backtests/data/kite_datasets/versions/8f9cbfda4268eecc9ffd370d2c79c3374549a09241b9839ebf949e5c6d3d3c35/manifest.json)
- [Stock-wise quality table](/home/parikshith/Documents/Backtests/outputs/kite-quality-20261227/stock_quality.csv)
- [Independent verification](/home/parikshith/Documents/Backtests/outputs/kite-quality-20261227/independent_verification.json)
- [Frozen policy](/home/parikshith/Documents/Backtests/config/kite_quality_policy_v1.json)
- [Input/code capsule](/home/parikshith/Documents/Backtests/outputs/kite-quality-20261227/input_capsule/manifest.json)

## Next and remaining milestones

Priorities 1 and 2 are complete. Recommended next task: connect the published daily analytical stream to the existing raw-price delivery backend through an explicit versioned adapter; then implement five-minute intraday long/short execution and stock-wise result inspection.
Three existing product milestones remain: reliable background backtest jobs, results website, release verification. The standalone collector and this offline publisher do not complete the general backtest-job milestone. One prospective research milestone remains separate and inactive.
Collection requests: 0/24,500 remaining (0% by request count). This assessment batch: 0/500 stocks remaining (0% by stock count). Neither is a percentage of resolved data uncertainty.
