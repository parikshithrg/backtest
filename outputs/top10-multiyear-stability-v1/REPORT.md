# Stock/strategy profitability across years

**Read-only comparison of the existing trades. Rules, fills, fees, cash timing and source data are unchanged.** Main comparison: calendar exit year; companion entry-year cohorts are retained. Earlier means the saved start through 2023; recent means 2024–24 December 2026.

## Definitions fixed before this aggregation

- A positive year requires at least one closed trade in each cost case and strictly positive closed net P&L in both. Missing/no-trade years do not count as wins.
- Multi-year means at least two such years over the saved history. Period continuity additionally requires positive aggregate net P&L under both costs in both the earlier and recent periods.
- Recent repeatability additionally requires at least two positive recent years. All three recent years positive is shown separately. These are descriptive labels, not strategy admission or statistical tests.
- Period PF is reconstructed from total annual gains and losses, never an average of yearly PFs. Cells below are **PF / closed trades / closed net profit ₹**. C=central, H=higher-cost case.
- Daily CENTRAL retains 0.10% adverse slippage/five-observation cash release; HEAVY retains 0.25%/ten observations. Intraday uses 0.10%/0.25% with the same intraday cash clock. Saved current-fee historical scenarios are unchanged; HEAVY is not a pure fee deduction from CENTRAL trades.
- Every period/year below 20 closed trades is flagged in the CSVs. Twenty is not a statistical validation threshold. ∞ means no closed losses, not certainty. No-trade PF is undefined.
- The snapshot unresolved/open columns are retrospective full-account context. Their unknown P&L is excluded from closed net results. Period-end positions and original coverage/source flags remain in the yearly source and sign export.

## Counts, primary nine available names

| Scope | Combinations | ≥2 positive years | Earlier and recent positive | Also ≥2 recent positive years | All 3 recent years positive | Continuity and no known claims | Continuity and no unclosed positions |
|---|---|---|---|---|---|---|---|
| PRIMARY | 117 | 59 | 10 | 8 | 1 | 4 | 4 |
| SUPPLEMENT | 13 | 6 | 0 | 0 | 0 | 0 | 0 |

Primary has 9 available stocks ×13 strategy/directional books. Kotak rank eleven is supplemental. The 13 Jio combinations remain unestimated and excluded from these denominators. These books share market paths and often trades; they are not independent tests.

## Earlier and recent periods remain positive under both costs

| Stock / strategy | Earlier C: PF/n/net ₹ | Earlier H: PF/n/net ₹ | 2024–26 C: PF/n/net ₹ | 2024–26 H: PF/n/net ₹ | Positive recent years, both costs | Snapshot unresolved C/H; terminal open C/H |
|---|---|---|---|---|---|---|
| HDFCBANK / LEADER_REFERENCE | 2.23 / 20 / 12,224.89 | 1.88 / 21 / 10,319.03 | 2.29 / 6 / 3,956.86 | 2.10 / 6 / 3,686.75 | 2024, 2025, 2026 | 1/1; 0/0 |
| HDFCBANK / NONPOSITIVE_RS | 2.81 / 6 / 4,741.44 | 2.72 / 6 / 4,610.23 | ∞ / 2 / 4,667.33 | ∞ / 2 / 4,673.43 | 2024, 2026 | 0/0; 0/0 |
| HDFCBANK / SECTOR200_LEADER | 1.60 / 11 / 3,919.91 | 1.54 / 11 / 3,606.00 | 2.50 / 4 / 2,797.77 | 2.36 / 4 / 2,695.86 | 2024, 2026 | 1/1; 0/0 |
| HDFCBANK / SMA20_50 | 1.57 / 36 / 12,362.33 | 1.39 / 37 / 9,561.90 | 2.36 / 9 / 5,995.09 | 2.19 / 9 / 5,614.07 | 2024, 2025 | 3/2; 0/0 |
| BAJFINANCE / CLOSE_CHANNEL20_10 | 1.56 / 106 / 33,801.35 | 1.38 / 104 / 24,234.19 | 1.18 / 23 / 2,214.84 | 1.04 / 22 / 472.23 | 2025, 2026 | 7/7; 0/0 |
| BAJFINANCE / NONPOSITIVE_RS | 1.83 / 4 / 2,157.39 | 2.04 / 4 / 2,431.23 | ∞ / 1 / 2,328.77 | ∞ / 1 / 2,332.37 | 2025 | 0/0; 0/0 |
| SUNPHARMA / LEADER_REFERENCE | 1.19 / 24 / 3,217.23 | 1.00 / 26 / 47.07 | 2.42 / 5 / 4,122.09 | 2.34 / 5 / 4,028.48 | 2024, 2025 | 1/1; 0/0 |
| SUNPHARMA / NONPOSITIVE_RS | 1.89 / 5 / 2,358.93 | 1.82 / 5 / 2,217.97 | ∞ / 1 / 2,412.21 | ∞ / 1 / 2,415.96 | 2025 | 0/0; 0/0 |
| SUNPHARMA / SECTOR200_LEADER | 1.04 / 16 / 432.16 | 1.01 / 16 / 180.05 | 1.66 / 4 / 1,919.41 | 1.61 / 4 / 1,822.31 | 2024, 2025 | 0/0; 0/0 |
| SUNPHARMA / SMA20_50 | 1.75 / 40 / 16,982.76 | 1.44 / 43 / 11,983.01 | 2.14 / 9 / 6,291.03 | 2.08 / 9 / 6,131.10 | 2024, 2025 | 1/1; 0/0 |

## Stronger recent-year repetition

| Stock / strategy | Earlier C: PF/n/net ₹ | Earlier H: PF/n/net ₹ | 2024–26 C: PF/n/net ₹ | 2024–26 H: PF/n/net ₹ | Positive recent years, both costs | Snapshot unresolved C/H; terminal open C/H |
|---|---|---|---|---|---|---|
| HDFCBANK / LEADER_REFERENCE | 2.23 / 20 / 12,224.89 | 1.88 / 21 / 10,319.03 | 2.29 / 6 / 3,956.86 | 2.10 / 6 / 3,686.75 | 2024, 2025, 2026 | 1/1; 0/0 |
| HDFCBANK / NONPOSITIVE_RS | 2.81 / 6 / 4,741.44 | 2.72 / 6 / 4,610.23 | ∞ / 2 / 4,667.33 | ∞ / 2 / 4,673.43 | 2024, 2026 | 0/0; 0/0 |
| HDFCBANK / SECTOR200_LEADER | 1.60 / 11 / 3,919.91 | 1.54 / 11 / 3,606.00 | 2.50 / 4 / 2,797.77 | 2.36 / 4 / 2,695.86 | 2024, 2026 | 1/1; 0/0 |
| HDFCBANK / SMA20_50 | 1.57 / 36 / 12,362.33 | 1.39 / 37 / 9,561.90 | 2.36 / 9 / 5,995.09 | 2.19 / 9 / 5,614.07 | 2024, 2025 | 3/2; 0/0 |
| BAJFINANCE / CLOSE_CHANNEL20_10 | 1.56 / 106 / 33,801.35 | 1.38 / 104 / 24,234.19 | 1.18 / 23 / 2,214.84 | 1.04 / 22 / 472.23 | 2025, 2026 | 7/7; 0/0 |
| SUNPHARMA / LEADER_REFERENCE | 1.19 / 24 / 3,217.23 | 1.00 / 26 / 47.07 | 2.42 / 5 / 4,122.09 | 2.34 / 5 / 4,028.48 | 2024, 2025 | 1/1; 0/0 |
| SUNPHARMA / SECTOR200_LEADER | 1.04 / 16 / 432.16 | 1.01 / 16 / 180.05 | 1.66 / 4 / 1,919.41 | 1.61 / 4 / 1,822.31 | 2024, 2025 | 0/0; 0/0 |
| SUNPHARMA / SMA20_50 | 1.75 / 40 / 16,982.76 | 1.44 / 43 / 11,983.01 | 2.14 / 9 / 6,291.03 | 2.08 / 9 / 6,131.10 | 2024, 2025 | 1/1; 0/0 |

## Earlier profits that do not persist in 2024–2026

| Stock / strategy | Earlier C: PF/n/net ₹ | Earlier H: PF/n/net ₹ | 2024–26 C: PF/n/net ₹ | 2024–26 H: PF/n/net ₹ | Positive recent years, both costs | Snapshot unresolved C/H; terminal open C/H |
|---|---|---|---|---|---|---|
| RELIANCE / LEADER_REFERENCE | 1.14 / 36 / 3,878.33 | 1.13 / 38 / 3,866.39 | 0.58 / 5 / -1,729.50 | 0.56 / 5 / -1,904.11 | None | 0/0; 0/0 |
| RELIANCE / SMA20_50 | 1.35 / 62 / 15,079.71 | 1.36 / 63 / 15,723.88 | 0.69 / 9 / -2,157.69 | 0.65 / 9 / -2,536.91 | 2024 | 0/0; 0/0 |
| SBIN / LEADER_REFERENCE | 1.41 / 27 / 7,809.50 | 1.21 / 25 / 4,170.83 | 0.00 / 3 / -4,106.62 | 0.00 / 3 / -4,251.77 | None | 3/3; 1/1 |
| SBIN / POSITIVE_RS | 2.61 / 13 / 10,653.31 | 2.09 / 11 / 7,405.18 | 0.00 / 3 / -4,106.62 | 0.00 / 3 / -4,251.77 | None | 2/2; 1/1 |
| SBIN / SECTOR200_LEADER | 1.67 / 20 / 8,816.26 | 1.40 / 18 / 5,392.58 | 0.00 / 3 / -4,106.62 | 0.00 / 3 / -4,251.77 | None | 3/3; 1/1 |
| SBIN / SMA20_50 | 1.20 / 33 / 4,881.54 | 1.04 / 31 / 1,018.11 | 0.58 / 4 / -1,715.89 | 0.56 / 4 / -1,857.04 | 2024 | 3/3; 1/1 |
| BAJFINANCE / LEADER_REFERENCE | 2.16 / 17 / 10,682.15 | 2.16 / 17 / 10,701.16 | 0.87 / 9 / -960.52 | 0.85 / 9 / -1,194.13 | 2025 | 0/0; 0/0 |
| BAJFINANCE / POSITIVE_RS | 2.18 / 8 / 4,534.64 | 2.09 / 8 / 4,379.66 | 0.32 / 6 / -4,286.53 | 0.31 / 6 / -4,489.84 | 2025 | 0/0; 0/0 |
| BAJFINANCE / SECTOR200_LEADER | 2.04 / 12 / 6,692.03 | 2.08 / 12 / 6,810.89 | 0.69 / 7 / -1,957.76 | 0.67 / 7 / -2,157.47 | 2025 | 0/0; 0/0 |
| BAJFINANCE / SMA20_50 | 1.71 / 19 / 8,265.77 | 1.70 / 19 / 8,215.76 | 0.75 / 10 / -2,162.59 | 0.73 / 10 / -2,429.80 | 2025 | 1/1; 0/0 |
| LT / CLOSE_CHANNEL20_10 | 1.16 / 125 / 12,998.24 | 1.05 / 124 / 3,859.08 | 0.38 / 21 / -7,818.29 | 0.34 / 21 / -8,949.40 | None | 7/7; 1/1 |
| LT / SMA20_50 | 1.92 / 34 / 18,242.38 | 1.52 / 33 / 11,278.44 | 0.17 / 10 / -9,966.84 | 0.19 / 10 / -9,074.54 | None | 1/1; 1/1 |

## Every positive and losing year for continuity combinations

### HDFCBANK / LEADER_REFERENCE

Earlier positive years (both): 2009, 2011, 2015, 2017, 2018, 2020, 2021. Recent positive years (both): 2024, 2025, 2026. Losing years (both): 2010, 2016, 2019, 2022, 2023. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 15; positive years: 10. Per-period sample/account flags: RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;CENTRAL_SNAPSHOT_UNRESOLVED_POSITIONS_1;HEAVY_SNAPSHOT_UNRESOLVED_POSITIONS_1;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### HDFCBANK / NONPOSITIVE_RS

Earlier positive years (both): 2009, 2017, 2019, 2021. Recent positive years (both): 2024, 2026. Losing years (both): 2023. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 7; positive years: 6. Per-period sample/account flags: EARLIER_CENTRAL_SMALL_SAMPLE_LT20;EARLIER_HEAVY_SMALL_SAMPLE_LT20;RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### HDFCBANK / SECTOR200_LEADER

Earlier positive years (both): 2009, 2017, 2018, 2021. Recent positive years (both): 2024, 2026. Losing years (both): 2010, 2019, 2022, 2023, 2025. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 11; positive years: 6. Per-period sample/account flags: EARLIER_CENTRAL_SMALL_SAMPLE_LT20;EARLIER_HEAVY_SMALL_SAMPLE_LT20;RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;CENTRAL_SNAPSHOT_UNRESOLVED_POSITIONS_1;HEAVY_SNAPSHOT_UNRESOLVED_POSITIONS_1;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### HDFCBANK / SMA20_50

Earlier positive years (both): 2007, 2011, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021. Recent positive years (both): 2024, 2025. Losing years (both): 2005, 2008, 2009, 2010, 2022, 2023, 2026. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 20; positive years: 13. Per-period sample/account flags: RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;CENTRAL_SNAPSHOT_UNRESOLVED_POSITIONS_3;HEAVY_SNAPSHOT_UNRESOLVED_POSITIONS_2;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### BAJFINANCE / CLOSE_CHANNEL20_10

Earlier positive years (both): 2007, 2009, 2010, 2011, 2012, 2015, 2016, 2017, 2018, 2020, 2022, 2023. Recent positive years (both): 2025, 2026. Losing years (both): 2008, 2013, 2014, 2021, 2024. Cost-sensitive/zero years with trades in both: 2019.

Active years with closed trades in both costs: 20; positive years: 14. Per-period sample/account flags: CENTRAL_SNAPSHOT_UNRESOLVED_POSITIONS_7;HEAVY_SNAPSHOT_UNRESOLVED_POSITIONS_7;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### BAJFINANCE / NONPOSITIVE_RS

Earlier positive years (both): 2017, 2018. Recent positive years (both): 2025. Losing years (both): 2023. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 4; positive years: 3. Per-period sample/account flags: EARLIER_CENTRAL_SMALL_SAMPLE_LT20;EARLIER_HEAVY_SMALL_SAMPLE_LT20;RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### SUNPHARMA / LEADER_REFERENCE

Earlier positive years (both): 2008, 2010, 2013, 2016, 2019, 2020, 2022. Recent positive years (both): 2024, 2025. Losing years (both): 2007, 2009, 2011, 2014, 2015, 2018, 2026. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 16; positive years: 9. Per-period sample/account flags: RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;CENTRAL_SNAPSHOT_UNRESOLVED_POSITIONS_1;HEAVY_SNAPSHOT_UNRESOLVED_POSITIONS_1;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### SUNPHARMA / NONPOSITIVE_RS

Earlier positive years (both): 2010, 2013, 2020. Recent positive years (both): 2025. Losing years (both): 2015. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 5; positive years: 4. Per-period sample/account flags: EARLIER_CENTRAL_SMALL_SAMPLE_LT20;EARLIER_HEAVY_SMALL_SAMPLE_LT20;RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### SUNPHARMA / SECTOR200_LEADER

Earlier positive years (both): 2007, 2010, 2013, 2020, 2022. Recent positive years (both): 2024, 2025. Losing years (both): 2011, 2014, 2015, 2018, 2026. Cost-sensitive/zero years with trades in both: None.

Active years with closed trades in both costs: 12; positive years: 7. Per-period sample/account flags: EARLIER_CENTRAL_SMALL_SAMPLE_LT20;EARLIER_HEAVY_SMALL_SAMPLE_LT20;RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

### SUNPHARMA / SMA20_50

Earlier positive years (both): 2004, 2008, 2009, 2010, 2013, 2016, 2019, 2021, 2022. Recent positive years (both): 2024, 2025. Losing years (both): 2007, 2011, 2015, 2017, 2018, 2020, 2026. Cost-sensitive/zero years with trades in both: 2012, 2014, 2023.

Active years with closed trades in both costs: 21; positive years: 11. Per-period sample/account flags: RECENT_CENTRAL_SMALL_SAMPLE_LT20;RECENT_HEAVY_SMALL_SAMPLE_LT20;CENTRAL_SNAPSHOT_UNRESOLVED_POSITIONS_1;HEAVY_SNAPSHOT_UNRESOLVED_POSITIONS_1;PARTIAL_2026_THROUGH_DEC24;DESCRIPTIVE_POSTHOC_NOT_TRADING_ADMISSION;CLOSED_PNL_ONLY_UNRESOLVED_PNL_UNKNOWN;NONINDEPENDENT_YEARS_AND_OVERLAPPING_METHODS.

## Supplemental Kotak Bank

| Stock / strategy | Earlier C: PF/n/net ₹ | Earlier H: PF/n/net ₹ | 2024–26 C: PF/n/net ₹ | 2024–26 H: PF/n/net ₹ | Positive recent years, both costs | Snapshot unresolved C/H; terminal open C/H |
|---|---|---|---|---|---|---|

## Candidate results in each recent year

| Stock / strategy | Year | CENTRAL: PF/n/net ₹ | HEAVY: PF/n/net ₹ | Year result | Open at year-end C/H; unresolved C/H |
|---|---|---|---|---|---|
| HDFCBANK / SMA20_50 | 2024 | 4.27 / 4 / 4,323.03 | 4.11 / 4 / 4,217.87 | POSITIVE_BOTH | 0/0; 3/2 |
| HDFCBANK / SMA20_50 | 2025 | 4.32 / 2 / 1,818.61 | 3.82 / 2 / 1,750.11 | POSITIVE_BOTH | 0/0; 3/2 |
| HDFCBANK / SMA20_50 | 2026* | 0.94 / 3 / -146.55 | 0.87 / 3 / -353.91 | NEGATIVE_BOTH | 0/0; 3/2 |
| HDFCBANK / LEADER_REFERENCE | 2024 | 1.72 / 2 / 945.20 | 1.67 / 2 / 912.19 | POSITIVE_BOTH | 0/0; 1/1 |
| HDFCBANK / LEADER_REFERENCE | 2025 | 4.32 / 2 / 1,818.61 | 3.82 / 2 / 1,750.11 | POSITIVE_BOTH | 0/0; 1/1 |
| HDFCBANK / LEADER_REFERENCE | 2026* | 1.99 / 2 / 1,193.05 | 1.74 / 2 / 1,024.45 | POSITIVE_BOTH | 0/0; 1/1 |
| HDFCBANK / SECTOR200_LEADER | 2024 | 1.72 / 2 / 945.20 | 1.67 / 2 / 912.19 | POSITIVE_BOTH | 0/0; 1/1 |
| HDFCBANK / SECTOR200_LEADER | 2025 | 0.00 / 1 / -547.94 | 0.00 / 1 / -619.94 | NEGATIVE_BOTH | 0/0; 1/1 |
| HDFCBANK / SECTOR200_LEADER | 2026* | ∞ / 1 / 2,400.51 | ∞ / 1 / 2,403.61 | POSITIVE_BOTH | 0/0; 1/1 |
| HDFCBANK / NONPOSITIVE_RS | 2024 | ∞ / 1 / 2,266.82 | ∞ / 1 / 2,269.82 | POSITIVE_BOTH | 0/0; 0/0 |
| HDFCBANK / NONPOSITIVE_RS | 2025 | — / 0 / 0.00 | — / 0 / 0.00 | NOT_ACTIVE_BOTH_COSTS | 0/0; 0/0 |
| HDFCBANK / NONPOSITIVE_RS | 2026* | ∞ / 1 / 2,400.51 | ∞ / 1 / 2,403.61 | POSITIVE_BOTH | 0/0; 0/0 |
| BAJFINANCE / NONPOSITIVE_RS | 2024 | — / 0 / 0.00 | — / 0 / 0.00 | NOT_ACTIVE_BOTH_COSTS | 0/0; 0/0 |
| BAJFINANCE / NONPOSITIVE_RS | 2025 | ∞ / 1 / 2,328.77 | ∞ / 1 / 2,332.37 | POSITIVE_BOTH | 0/0; 0/0 |
| BAJFINANCE / NONPOSITIVE_RS | 2026* | — / 0 / 0.00 | — / 0 / 0.00 | NOT_ACTIVE_BOTH_COSTS | 0/0; 0/0 |
| BAJFINANCE / CLOSE_CHANNEL20_10 | 2024 | 0.48 / 9 / -3,249.09 | 0.44 / 9 / -3,667.61 | NEGATIVE_BOTH | 0/0; 6/6 |
| BAJFINANCE / CLOSE_CHANNEL20_10 | 2025 | 2.02 / 8 / 2,905.98 | 1.76 / 7 / 1,865.95 | POSITIVE_BOTH | 0/0; 7/7 |
| BAJFINANCE / CLOSE_CHANNEL20_10 | 2026* | 1.84 / 6 / 2,557.95 | 1.70 / 6 / 2,273.89 | POSITIVE_BOTH | 0/0; 7/7 |
| SUNPHARMA / SMA20_50 | 2024 | ∞ / 2 / 4,795.90 | ∞ / 2 / 4,802.24 | POSITIVE_BOTH | 0/0; 1/1 |
| SUNPHARMA / SMA20_50 | 2025 | 1.78 / 4 / 2,019.35 | 1.73 / 4 / 1,953.83 | POSITIVE_BOTH | 0/0; 1/1 |
| SUNPHARMA / SMA20_50 | 2026* | 0.82 / 3 / -524.22 | 0.79 / 3 / -624.97 | NEGATIVE_BOTH | 0/0; 1/1 |
| SUNPHARMA / LEADER_REFERENCE | 2024 | ∞ / 1 / 2,409.96 | ∞ / 1 / 2,413.11 | POSITIVE_BOTH | 0/0; 1/1 |
| SUNPHARMA / LEADER_REFERENCE | 2025 | ∞ / 2 / 4,614.89 | ∞ / 2 / 4,622.13 | POSITIVE_BOTH | 0/0; 1/1 |
| SUNPHARMA / LEADER_REFERENCE | 2026* | 0.00 / 2 / -2,902.76 | 0.00 / 2 / -3,006.76 | NEGATIVE_BOTH | 0/0; 1/1 |
| SUNPHARMA / SECTOR200_LEADER | 2024 | ∞ / 1 / 2,409.96 | ∞ / 1 / 2,413.11 | POSITIVE_BOTH | 0/0; 0/0 |
| SUNPHARMA / SECTOR200_LEADER | 2025 | ∞ / 1 / 2,412.21 | ∞ / 1 / 2,415.96 | POSITIVE_BOTH | 0/0; 0/0 |
| SUNPHARMA / SECTOR200_LEADER | 2026* | 0.00 / 2 / -2,902.76 | 0.00 / 2 / -3,006.76 | NEGATIVE_BOTH | 0/0; 0/0 |
| SUNPHARMA / NONPOSITIVE_RS | 2024 | — / 0 / 0.00 | — / 0 / 0.00 | NOT_ACTIVE_BOTH_COSTS | 0/0; 0/0 |
| SUNPHARMA / NONPOSITIVE_RS | 2025 | ∞ / 1 / 2,412.21 | ∞ / 1 / 2,415.96 | POSITIVE_BOTH | 0/0; 0/0 |
| SUNPHARMA / NONPOSITIVE_RS | 2026* | — / 0 / 0.00 | — / 0 / 0.00 | NOT_ACTIVE_BOTH_COSTS | 0/0; 0/0 |

All candidate active individual-year samples are below 20 closed trades per cost case; even the channel method reaches 20 only after adding several years. The combined recent period does not imply that 2024, 2025 and 2026 were each profitable.

## Interpretation

- HDFCBANK leadership reference is the only primary combination positive in each of 2024, 2025 and 2026 under both costs. It has only two closed trades per year, six recent in total, and one unresolved historical entry per cost. It remains conditional closed-trade evidence.
- BAJFINANCE close-channel has 23/22 recent closed trades, but HEAVY PF is only 1.04 and closed net is ₹472.23. Seven unresolved entries per cost prevent a complete-account conclusion; 2024 itself lost money.
- Four continuity combinations have no known unresolved or terminal-open positions: HDFCBANK nonpositive RS, BAJFINANCE nonpositive RS, SUNPHARMA nonpositive RS, and SUNPHARMA sector-200 leadership. Their recent samples are 2, 1, 1 and 4 closed trades respectively. No claim-free continuity combination reaches 20 recent closed trades in either case.
- SUNPHARMA sector-200 leadership passes the exit-year period split but fails the entry-year split. Its earlier closed profit under HEAVY is only ₹180.05 by exit year; attribution changes reveal fragility. The other nine continuity combinations pass both period attribution views. These are the same trades, not independent replications.
- SUNPHARMA leadership reference has only ₹47.07 earlier HEAVY closed profit; the PF rounds to 1.00 in the table. Treat that as a marginal result, not a comfortable cushion.
- No primary RSI2 or intraday strategy/direction passes both-period continuity. RELIANCE and LT simple crossovers, among others, show earlier profit followed by recent loss. Some intraday earlier-period coverage is absent, so nonqualification is not automatically a negative result. No deployable stock-specific edge is established; do not retune filters to rescue failed combinations.

## Attribution and limitations

The full candidate lists and all negative/missing combinations are exported. Check entry_exit_attribution_comparison.csv before interpreting persistence: an earlier entry exiting after 2024 can shift profit between periods. The two bases are accounting views of the same trades, not independent confirmations.

No new earlier-only stock selection was simulated. All combinations were inspected retrospectively in a current-market-cap cohort. Positive combinations are descriptions, not a deployable stock list; ranking the best method per stock here would add selection bias. Annual regimes, overlapping methods, small samples, partial 2026 and different available windows remain. Source availability gates for intraday are retrospective and sector history excludes BHARTIARTL/LT in those books. Gross/closed profit excludes open and unresolved economic claims and is not a funded portfolio return.

## Files

- [All combinations, exit-year findings](exit_year_combinations.csv)
- [Every period, individual cost case](exit_year_period_results.csv)
- [Every year, both costs and position flags](exit_year_signs.csv)
- [Entry-year companion findings](entry_year_combinations.csv)
- [Entry/exit attribution comparison](entry_exit_attribution_comparison.csv)
- [All 59 primary combinations with multiple positive years](primary_multi_year_positive_years.csv)
- [Candidate 2024–2026 year-by-year details](candidate_recent_yearly.csv)
- [Primary continuity list](primary_continuity_candidates.csv)
- [Primary recent-repeatability list](primary_recent_repeatability.csv)
- [Earlier profitable / recent failing](primary_earlier_profit_later_failure.csv)

Requested comparison complete. This regrouping does not complete the next frozen-contract milestone. Seven steps remain in the earlier research sequence; product 0; collection 0/4 remaining (0% by milestone count, not historical-data cleanliness). Prospective observation remains inactive.

## Verification

Twelve known-answer fixtures PASS. Independent original trade-attribution audit PASS: 1,716 period metric checks; 5,742 yearly sign/source-flag checks; 1,716 combination-to-period joins; 286 combination classification checks; 143 entry/exit attribution comparisons; and 30 recent candidate-year rows. All 58 prior annual artifact pins and 9,062 original source/core pins are unchanged. No economic engine was rerun. [Audit](independent_verification.json) · [Tests](tests.log).
