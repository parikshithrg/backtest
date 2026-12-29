# Gold and silver daily quote-history expansion

27 November 2026. Collection/storage work only. No strategy, optimisation, simulated trades or price adjustments.

## Coverage added

The Perth Mint's four public daily CSVs supplied **87,906 quote observations** across eight separate series. A quote observation is one metal/currency/side/date value; it is not an additional trading session.

| Metal | Currency | Dates observed | Observations per side |
|---|---|---|---:|
| Gold | AUD | 2 January 1975–31 December 2021 | 13,048 bid; 13,048 ask |
| Gold | USD | 21 June 1991–31 December 2021 | 8,930 bid; 8,930 ask |
| Silver | AUD | 2 January 1975–31 December 2021 | 13,045 bid; 13,045 ask |
| Silver | USD | 21 June 1991–31 December 2021 | 8,930 bid; 8,930 ask |

Series IDs follow `SPOT:<METAL>:PERTH:<CURRENCY>:<BID|ASK>:DAILY_AVERAGE`. The value is the source's **daily average** for the specified side. Source daily high and low remain separate fields; no close, open, volume or executable fill was invented. Currency/side/average definitions are verified from the five-row CSV headers. The CSV does not explicitly state the mass unit or observation timezone/cutoff: metadata and exports retain that limitation, with units labelled native currency per source quotation unit. Do not silently treat these as certified USD/troy-ounce closes.

The [publisher's historical-price page](https://www.perthmint.com/invest/information-for-investors/metal-prices/historical-metal-prices/) links the 1975–2015 and 2016–2021 daily files. The separate file labelled as history from 1968 is **monthly**, as confirmed by its month labels; it was preserved as discovery evidence and was not promoted to daily data. Blank calendar rows, including pre-history and trailing empty dates, are not prices. Source dates occurring on weekends were retained as publisher observations, not relabelled exchange sessions. USD history was not fabricated from earlier AUD quotes or converted using invented FX rates. JPY and unrelated metals remain in the preserved original files but were not added as new normalised series in this pass.

All four daily files end their priced coverage in 2021. Retrieval on 27 November 2026 does not imply a 2026 observation. Existing futures series and monthly World Bank benchmarks remain separate, with their own coverage dates.

## Source exceptions

The newer silver file uses `Silv` in its metal header. The initial strict parser rejected it before import. That failed result survives in `collection_result.json`; the exact documented abbreviation is now supported, retained in `raw_metal_header`, and tested. The later import is recorded separately in `header_followup.json`. No fuzzy header matching was introduced.

Two AUD gold quote cells on 29 October 2004 have a published bid average of 573.10 above the ask average of 572.97. Both original values are retained and flagged `SOURCE_AVERAGE_BID_ABOVE_ASK`; no price was selected, swapped or repaired. These are collection records with unresolved quality issues, not certified trading inputs.

## Copper and historical benchmark access

The [LME historical-data page](https://www.lme.com/en/Market-data/Accessing-market-data/Historical-data) offers older contract history for purchase and free delayed data for the current calendar year. That route does not provide unrestricted early daily copper history. No purchase, registration or licensed-data download was attempted. Copper's collected daily futures history still starts in August 2000; its World Bank monthly benchmark starts in 1960.

The [LBMA access notice](https://www.lbma.org.uk/articles/lbma-benchmark-prices-data-tables-are-moving), dated 12 November 2025, places historic benchmark tables in its portal, subject to access review/licence or qualifying use. It was preserved as access evidence; no portal or access-control bypass was attempted. Perth Mint bid/ask summaries are not relabelled as London auction fixes.

## Verification completed

- **249 tests passed**, including strict source schemas/abbreviation handling, two-digit date centuries, duplicate rejection, no monthly-to-daily conversion, no filling blank averages from highs/lows, anomaly retention and quote-definition CSV export.
- An independent ordinal-column CSV check reconciled all **87,906** normalised average values, source high/low cells, original row numbers, dates and source hashes without using the importer parser.
- The earlier **4,544,662** source versions retain fingerprint `c4cb35efb80915f4b1905641a9f9ad31586794379c3fb7e5e14f6d88845dd3b1`. All **18,689** subsequently collected oil rows still match their original retained CSVs and complete payload schema. Together these preserve all **4,563,351** prior versions.
- Full warehouse checks passed **18,181** registered raw-source hashes and **4,651,257** observation-payload hashes, SQLite integrity and source references.
- A cached replay added zero observations. The reloaded local API and all eight CSV downloads expose quote side, original high/low, native unit limitation and observation-time limitation. Close cells remain blank.

Current warehouse: **4,649,297 distinct series/date observations**, **4,651,257 source versions**, **18,181 registered raw sources**. This is not a count of unique market sessions or a claim of complete inception coverage.

Artifacts: `outputs/precious-metals-expansion-20261127/` includes discovery captures, original failed/import results, header follow-up, raw verification, storage integrity, regression tests, cached replay and live export verification. Immutable discovery objects/capture metadata are under `data/public_collection/metals_research/`. The normal macro collection path now includes these four public CSVs; the original files and failed attempts remain reproducible.

Next: verify the publisher's historical mass-unit convention and investigate its publicly linked graph download for the same spot definitions after 2021. Earlier daily copper and London benchmark access remain unresolved. **One collection milestone remains open; four original research milestones remain deferred.**
