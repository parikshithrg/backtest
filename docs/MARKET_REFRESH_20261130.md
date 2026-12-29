# Public market-feed refresh — 30 November 2026

Collection and storage only. Requested cutoff: **27 November 2026**, the last completed weekday before this run. This is a bounded forex/commodity refresh, not an update of every stock or a claim of complete inception coverage.

## New observed periods

| Series | Newly collected periods | Latest observed period |
|---|---:|---|
| Gold futures — Yahoo | 2 | 27 November 2026 |
| Silver futures — Yahoo | 2 | 27 November 2026 |
| WTI futures — Yahoo | 2 | 27 November 2026 |
| Brent futures — Yahoo | 2 | 27 November 2026 |
| Copper futures — Yahoo | 2 | 27 November 2026 |
| EUR/INR — ECB direct reference | 3 | 27 November 2026 |
| USD/INR — same-date ECB reference cross | 3 | 27 November 2026 |
| Fed USD/INR and same-date EUR/INR cross | 0 | 20 November 2026 |
| EIA WTI and Brent spot assessments | 0 | 24 November 2026 |

**16 new distinct series/date observations** were added. Source publication cutoffs are preserved: feeds returning older observations are not filled to the requested date. Futures yielded 25 and 27 November; no observation for the intervening date was manufactured. A calendar-date distance is not a certified missing-session count.

The download retained **40,346 new source versions**: 16 on new dates and 40,330 on existing dates. Full refreshed source snapshots are stored, so a new source-version count is not the number of newly available market days. All **4,673,411 prior versions** retain their original fingerprint `af2e8a31dce0b6b38a3039dfe6e58e4d11aecb948f6f79dde687cb3ebd86664c`.

## Detected revisions

The refreshed Yahoo snapshots revise volume on **24 November 2026** for all five futures series. Price fields did not change. These are provider revisions, with no asserted explanation or corrected authoritative value. Both original and refreshed versions remain available.

| Futures series | Prior published volume | Refreshed published volume |
|---|---:|---:|
| Gold | 263,138 | 221,635 |
| Silver | 252 | 82 |
| WTI | 252,638 | 228,554 |
| Brent | 22,160 | 20,934 |
| Copper | 1,115 | 497 |

The field comparison covers value, open, high, low, close and volume for all 40,330 new source versions on previously collected dates. It compares each new field set with every existing version for that series/date. No previous records were replaced and no canonical preferred version was silently chosen. Complete old/new payloads and hashes are in `revision_review.json`.

## Verification

- ECB ZIP/CSV and public historical XML match on all **9,172** available direct/cross values. This is consistency between two formats of one publisher, not independent price accuracy.
- FRED source dates/values were reproduced from raw CSV. The Fed EUR/INR cross was recomputed from same-date Decimal inputs; no nearest-date substitution.
- EIA/FRED complete available-date and value agreement passed for both spot series, using the existing guarded collector. These publications share the EIA origin.
- All refreshed futures timestamps and OHLCV fields matched the raw chart arrays after exchange-timezone and completed-session cutoffs.
- Captured-source checksums, stored payload hashes, date cutoffs and **11 affected-series all-version CSV exports** passed.
- Cached replay of **10 feed groups** made no network requests and inserted **zero** observations.
- Full storage checks passed **18,194 source payloads**, **4,713,757 observation payloads**, SQLite integrity and source references. No errors.
- No production code changed. The existing 257-test regression result remains the previous run's result; it was not rerun or presented as a new check here.

Current warehouse: **4,671,467 distinct series/period observations**, **4,713,757 source versions**, **1,040 registered series**, of which **1,039 have observations**. These include daily, monthly and annual frequencies. The unpriced index placeholder is not a fabricated traded instrument.

## Coverage inventory and remaining work

`all_series_coverage.csv` inventories all 1,040 series: frequency, provider, units, price basis, earliest/latest observations, previous cutoff, new periods and daily calendar distance from the requested cutoff. These fields describe collected availability; they do not certify original listing coverage or an exchange calendar. `coverage_review.json` lists the seven expanded series.

Stocks, Perth quotes, monthly benchmarks and annual copper were not refreshed in this bounded run. Their individual source dates remain visible in the inventory. No BSE/NSE prices were spliced, no annual/monthly observations expanded into daily prices, and no strategies or studies were developed.

**One collection milestone remains open; four research milestones remain deferred.** Next collection work: advance the stock/archive tail and investigate unresolved historical identities/gaps; continue source-definition work for Perth mass units/time/aggregation and earlier unrestricted daily copper. This run does not resolve those limitations.

Artifacts: `outputs/market-refresh-20261130/` contains frozen baseline, run log, raw capture references, before/after coverage, field revisions, preservation checks, complete storage verification, source/export verification, cached replay and the coverage CSV. Raw bytes remain in the content-addressed warehouse; no private broker data was used.
