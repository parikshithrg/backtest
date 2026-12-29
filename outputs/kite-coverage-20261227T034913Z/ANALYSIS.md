# Kite intraday coverage pilot — actual findings

Five-stock market-data test only. No strategy run, main-warehouse publication or NIFTY 500 collection.

| Stock | Earliest observed minute (IST), searched since 2000 | Recent sample sessions | NSE sessions absent | Candidate missing minutes |
|---|---|---:|---:|---:|
| DMART | 2017-03-21T09:44:00+0530 | 19 | 0 | 0 |
| HDFCBANK | 2015-02-02T09:15:00+0530 | 19 | 0 | 0 |
| INFY | 2015-02-02T09:15:00+0530 | 19 | 0 | 0 |
| ITC | 2015-02-02T09:15:00+0530 | 19 | 0 | 0 |
| RELIANCE | 2015-02-02T09:15:00+0530 | 19 | 0 | 0 |

## Corporate-action observations

| Stock | Source ex-date | Daily/raw ratio before | After | Ratio jump | Minute high/raw ratio jump |
|---|---|---:|---:|---:|---:|
| HDFCBANK | 2019-09-19 | 0.249983 | 0.499979 | 2.000049 | 2.000056 |
| INFY | 2018-09-04 | 0.478454 | 0.956861 | 1.999901 | 1.999868 |
| ITC | 2016-07-01 | 0.549748 | 0.824750 | 1.500233 | 1.499658 |
| RELIANCE | 2017-09-07 | 0.238308 | 0.476589 | 1.999886 | 2.000002 |
| RELIANCE | 2024-10-28 | 0.500000 | 1.000000 | 2.000000 | 2.000000 |

The original ITC candidate was centred on 4 July 2016. Stored NSE action evidence identifies 1 July 2016 as the bonus ex-date. The fetched window includes both sides of 1 July; analysis uses that source date, with the original request preserved.

## Exceptions requiring attention

- HDFCBANK 18 September 2019: 13:42 absent (374 returned bars).
- HDFCBANK 23 September 2019: 15:15 through 15:28 absent (361 returned bars). These 15 slots are absent from the returned payload; the cause is not established and no candles were filled.
- DMART listing day 21 March 2017 starts at 09:44, with 346 bars. The first minute matches the returned history; the 29 earlier regular-template slots are not automatically data errors on an IPO day.
- RELIANCE 1 November 2024 returns 60 bars at 18:00–18:59. This is an evening-session pattern, not evidence that 375 ordinary-session minutes were lost.
- RELIANCE 2017 event window: daily high exceeds the high aggregated from one-minute bars by a median 0.955% (range 0.936%–1.011%). This cannot be dismissed as an official-close versus final-minute-close difference; adjustment basis and/or intraday coverage needs reconciliation before these series are combined.

## Limits and collection recommendation

- Earliest date means first returned minute since 1 January 2000, after contiguous empty earlier request windows. Pre-2000 was not queried.
- Gap findings cover two recent sample windows plus separately retained earliest/event windows, not the complete intervening history.
- A missing 09:15–15:29 minute is a candidate absence, not proof of feed failure. Special sessions, suspensions and no-trade intervals require separate evidence.
- All five stocks are currently listed; historical delisted-universe coverage was not tested.
- Corporate-action ratio transitions are descriptive. Future events can change the historical basis. Source daily and intraday adjustment bases must not be assumed identical.
- The final minute close and official daily close need not agree. Compare OHLC bases and action ratios before attributing differences to missing data.
- Keep Kite snapshots separate from raw NSE bars; do not apply unit adjustments twice or size historical orders using today-adjusted prices as if they were historical rupee prices.
- Proceed with a separately approved, resumable intraday collection only after reviewing these findings. No full-universe collection was started.

Integrity: verified 494 request receipts and their raw response hashes. See verification.json and the accompanying CSV files.
