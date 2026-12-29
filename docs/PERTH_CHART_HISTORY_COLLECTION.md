# Gold and silver public chart-history collection

27 November 2026. Data collection/storage only; no strategy or execution study.

## Coverage added

Collected **21,912 quote observations** from the [Perth Mint's public spot-price chart](https://www.perthmint.com/invest/information-for-investors/metal-prices/) using its advertised five-year CSV download. This comprises gold and silver, USD and AUD, and three separately published fields: **Bid, Mid and Offer**.

| Metal | Currencies | Published fields | Dates | Observations |
|---|---|---|---|---:|
| Gold | USD, AUD | Bid, Mid, Offer | 27 November 2021–26 November 2026 | 10,956 |
| Silver | USD, AUD | Bid, Mid, Offer | 27 November 2021–26 November 2026 | 10,956 |

There are **12 series with 1,826 source dates each**, not 21,912 independent trading sessions. Series IDs follow `SPOT:<METAL>:PERTH_CHART:<CURRENCY>:<BID|MID|OFFER>`.

The explicit request cutoff is 26 November 2026. This does not advance the separate saved BSE historical backfill horizon of 24 November. Downloads were retrieved on 27 November. The publisher's returned files stop on 26 November, and all returned priced rows through that cutoff were preserved.

## Discovery and definitions

The published page links a chart component whose JavaScript constructs the Download CSV URL. Its public app configuration identifies `/api/exchangerate/metal/retail/priceHistoryCSV`, and the chart offers a five-year range. The exact requested parameters are `currency=USD|AUD`, `metal=Gold|Silver`, `timeSpanShort=false` and `range=5 years`. The page, loader, chart component and app configuration were preserved as immutable discovery evidence; no account or protected customer endpoint was used.

CSV headers are `DateTime,Offer,Mid,Bid`. Their original timestamps are retained exactly. The files provide one row per calendar date, including repeated weekend values. No exchange calendar or additional independent trading session is inferred. The Mid column is the publisher's supplied value; it is not recomputed from Bid and Offer.

The timestamps carry no declared timezone. The CSV also does not explicitly state its mass unit. Those limitations remain in metadata and exports; values are labelled native currency per source quotation unit. No UTC/Perth/India timezone conversion or ounce/gram conversion was applied. This acquisition does **not** resolve the earlier mass-unit review or certify inputs for a trading study.

## Why the earlier daily-average series were not extended

The archived CSVs collected previously explicitly label their values daily averages. The chart export uses timestamped Bid/Mid/Offer fields without declaring the same aggregation convention. Across 240 overlapping bid/ask–bid/offer comparisons, only one value matches exactly. The different values are preserved in `overlap_comparison.json`; they were not averaged, shifted to neighbouring dates or overwritten to force agreement.

The new chart series therefore remain separate from the historical `PERTH:...:DAILY_AVERAGE` series. Their overlap is an unresolved definition/time-source difference, not proof that one publication is incorrect. Futures, World Bank monthly data and EIA oil assessments are also unchanged.

## Verification

- **254 tests passed**, including exact timestamp/field parsing, missing Mid preservation, calendar-date retention, duplicate-date/schema guards, crossed-quote flagging and CSV timestamp/aggregation export.
- An independent CSV/date extraction reconciled all **21,912** stored quote cells, source timestamps, original row numbers and request metal/currency/range identity. Four source bodies and capture metadata hashes passed.
- All **4,651,257 prior source versions** retain their pre-import fingerprint: `15d9bc66b235ce64621afa60755bd2f958c5d55d40a5fb14dc065d22f62823cc`.
- Full storage verification passed **18,185** registered raw-source payloads, **4,673,169** observation payloads, SQLite integrity and source references.
- Cached replay inserted zero observations. The local Backtests server was reloaded after verifying its process identity, and all twelve live CSV downloads expose original timestamps, quote fields and aggregation limitations. Close cells remain empty.

Current warehouse: **4,671,209 distinct series/date observations**, **4,673,169 source versions**, **18,185 registered raw-source payloads**. Counts span different instruments, quote fields, providers and frequencies; they do not measure unique trading sessions or certified inception completeness.

Artifacts: `outputs/perth-spot-current-20261127/` contains discovery/source captures, the pre-import baseline, collection/replay results, independent verification, overlap pairs, storage verification, regression tests and live export checks. Supporting objects/capture metadata remain under `data/public_collection/metals_research/`. The normal macro collection path includes this public chart source. The run artifact refuses to replace an existing baseline; use the collector's cached replay separately.

Next: a primary publisher definition linking mass units and timestamp/aggregation conventions to these specific files; earlier daily copper access remains unresolved. **One collection milestone remains open; four original research milestones remain deferred.**
