# Daily oil spot-history expansion

27 November 2026. Collection milestone 4: historical coverage expansion. No strategies or backtest studies.

## Collected

| Separate series | Definition | First observation | Last observation | Observations |
|---|---|---|---|---:|
| SPOT:WTI:EIA_FRED | EIA Cushing, Oklahoma WTI spot assessment, USD/barrel | 2 January 1986 | 24 November 2026 | 9,552 |
| SPOT:BRENT:EIA_FRED | EIA Europe Brent spot assessment, USD/barrel | 20 May 1987 | 24 November 2026 | 9,137 |

Added **18,689 daily observations**. Warehouse totals are **4,561,391 distinct series/date observations**, **4,563,351 source versions** and **18,177 raw source payloads**. The request cutoff remains 24 November 2026 for this historical expansion. Source captures were retrieved on 27 November; an observation date is not its download date.

These histories add earlier daily oil benchmarks alongside the existing futures histories, which start in August 2000 for WTI and July 2007 for Brent. Spot assessments are not futures settlements, executable contract OHLCV or reconstructed futures returns. Existing futures and World Bank monthly series remain separate. No monthly averages were expanded into daily values, no futures series was extended using spot prices, and no currency conversion was applied.

## Sources and validation

The [FRED WTI series](https://fred.stlouisfed.org/series/DCOILWTICO) and [FRED Brent series](https://fred.stlouisfed.org/series/DCOILBRENTEU) identify EIA as the source, daily frequency and USD/barrel units. The CSV downloads are compared to EIA's separately published [WTI daily table](https://www.eia.gov/dnav/pet/hist/RWTCD.htm) and [Brent daily table](https://www.eia.gov/dnav/pet/hist/RBRTED.htm).

Every nonmissing date and value through the cutoff matches between the corresponding CSV and HTML publications. The collector refuses an import when those sets differ; it does not select the publication that produces a longer or smoother history. These publications share EIA as their origin, so agreement is publication consistency, not independent provider confirmation of price accuracy.

Source blanks remain missing: 1,117 WTI and 1,173 Brent CSV rows through the cutoff contain no price. Their source bytes and missing-value issue records are retained; no holiday, nontrading or failed-download cause is inferred. The WTI source includes a negative price; it is retained and flagged `NONPOSITIVE_SOURCE_SPOT_VALUE`, not replaced or rejected merely for its sign. No daily open/high/low/close, volume or assessment timestamp was invented.

The adapter checks exact CSV series/schema, duplicate dates, finite numeric values and date cutoffs. The HTML parser validates weekday table shape and handles weeks crossing year boundaries. Six new tests include missing values, negative prices, invalid schemas, duplicate/nonfinite values, year-boundary mapping and an import-gate test proving that a publication mismatch imports no rows. The matching test series is idempotent on replay. The normal macro collection path now includes both spot feeds.

## Checks completed

- All **242 project tests passed**.
- A separate CSV/HTML extraction reconciled all 18,689 stored dates and values without using the collector's HTML parser.
- Immutable capture metadata/body hashes passed for all four source publications.
- All **4,544,662 earlier source versions** retain their previous observation fingerprint: `c4cb35efb80915f4b1905641a9f9ad31586794379c3fb7e5e14f6d88845dd3b1`.
- Full storage verification passed all 18,177 source hashes, 4,563,351 stored observation payload hashes, SQLite integrity and source references.
- A cached replay inserted zero observations. The local API and both native-unit CSV downloads passed checks; exported close/OHLCV cells are empty rather than pretending a spot assessment is a daily traded close.

Artifacts: `outputs/oil-spot-expansion-20261127/collection_result.json`, `raw_verification.json`, `storage_integrity.json`, `replay_result.json`, `site_verification.json`, `regression_tests.log`, and the retained run/verification scripts. Raw publications and retrieval metadata live in the public warehouse's content-addressed store.

## Remaining work

This completes the oil-spot expansion task within the existing historical collection milestone. It does not certify commodity-market inception coverage or resolve the recorded stock gaps. Gold, silver and copper still have monthly benchmarks back to 1960, while the currently collected daily futures histories begin in 2000. The next useful source investigation is earlier daily metal benchmarks, preserving market definitions and any licensing/access limits. Existing USD/INR and EUR/INR reference histories remain unchanged.

**One collection milestone remains open; four original research milestones remain deferred.**
