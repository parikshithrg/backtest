# Reliance Industries - daily data collection

Collected 23 November 2026. Scope: one stock, daily prices and corporate-action evidence only. Backtests run: **0**.

## Coverage

| Item | Result |
|---|---|
| Security | Reliance Industries Limited, NSE: RELIANCE, EQ series |
| ISIN / currency | INE002A01018 / INR |
| NSE listing date | 29 November 1995, confirmed by NSE's security master |
| Collected NSE price range | 29 November 1995 to 20 November 2026 |
| Daily observations | 7,706 unique dates |
| Price basis | Exchange-reported historical OHLC; no new corporate-action adjustment applied |
| Current session | 23 November 2026 excluded because it was still in progress when collected |
| Original public offering | 1977, per Reliance's company history |
| Original BSE listing | January 1978, per the company's 2000-01 annual report; exact day not established |
| Earlier daily BSE history | Not obtained; the dataset must not be called a complete lifetime history |

The original public offer, original BSE listing and subsequent NSE listing are different events. Do not describe the NSE observations as prices from the original 1977 public offer. No BSE quotes have been spliced into the NSE dataset. No synthetic early history has been created.

## Files to use

All prepared CSVs are in `data/processed/RELIANCE/` from the Backtests project root.

| File | Contents |
|---|---|
| `daily_prices_nse.csv` | 7,706 daily NSE observations, source references and price-basis labels |
| `nse_corporate_actions.csv` | 28 NSE observations: 22 cash dividends, 3 bonuses, one rights issue, one demerger and one meeting notice |
| `bonus_history.csv` | All 6 bonus issues listed in the issuer's capital history; allotment dates distinguished from ex-dates |
| `company_capital_changes.csv` | 96 issuer capital-register rows: rights, mergers, conversions, allotments, buybacks, forfeitures and other changes |
| `company_dividends_by_financial_year.csv` | 36 dividend rows from FY 1989-90 to FY 2022-23, including separate partly paid-up entries; these are not ex-dated payments |
| `major_reorganisations_and_rights.csv` | 2005/2006 demerger, 2020 rights issue and 2023 Jio Financial demerger details |
| `bhavcopy_crosschecks.csv` | 17 comparisons of the historical API with separately published exchange bhavcopies |
| `previous_close_discrepancies.csv` | 3 source discrepancies retained for review |
| `weekday_absences_for_calendar_review.csv` | Dates without observations; candidates for calendar review, not a list of proven missing trading sessions |
| `daily_prices_yahoo_comparison_only.csv` | Secondary provider-adjusted series, quarantined from backtesting |

Raw API responses, bhavcopy ZIPs, official PDFs and retrieval metadata are preserved in `data/raw/RELIANCE/2026-11-23/`. Each successful download has a URL, retrieval timestamp and SHA-256 hash. `source_manifest.json` and `data_quality.json` are saved beside this report. Unsuccessful source requests are recorded in their metadata; no failed response is treated as data.

## Corporate-action evidence

| Action | Evidence captured | Limitation |
|---|---|---|
| 1980 bonus | 3:5; allotment 19 September 1980 | Exact ex-date not obtained; before NSE history |
| 1983 bonus | 6:10; allotment 30 September 1983 | Exact ex-date not obtained; before NSE history |
| 1997 bonus | 1:1; allotment 20 December 1997 | Vendor event date 27 October conflicts with NSE's roughly half-price transition on 5 November; legal ex-date remains unresolved |
| 2009 bonus | 1:1; NSE ex-date 26 November 2009 | No adjustment applied in this collection step |
| 2017 bonus | 1:1; NSE ex-date 7 September 2017 | No adjustment applied in this collection step |
| 2024 bonus | 1:1; NSE ex-date 28 October 2024 | No adjustment applied in this collection step |
| 2005/2006 demerger | Effective 21 December 2005; special price-discovery session 18 January 2006; record date 25 January 2006 | The resulting companies' value must be considered before treating the parent-price gap as a shareholder return |
| 2020 rights | Ex-date 13 May; record date 14 May; 1:15 at INR 1,257, payable in stages | Subscription cash and transferable entitlements are different from a bonus distribution |
| 2023 demerger | 1 RSIL/Jio Financial share per RIL share; ex/record date 20 July 2023 | No resulting-company total-return reconstruction performed |

No separate face-value stock split was identified in the retrieved records. This is not proof that every historical record is complete. Yahoo labels the four later 1:1 bonuses as 2:1 splits for its adjustment machinery; that vendor code must not be mistaken for the legal action type.

The issuer capital register contains earlier rights issues and merger allotments, including Reliance Petrochemicals, Reliance Polypropylene/Polyethylene, Reliance Petroleum and IPCL, plus GDR issues, warrant/debt conversions, employee allotments and buybacks. These change capital or business composition but are not automatically a proportional adjustment to every existing share. An allotment date is not a substitute for an ex-date.

## Checks performed

- All 151 historical API request windows form a continuous requested range, with bounded responses below the observed response cap. The 1995 portion absent from the API was recovered from 22 daily exchange bhavcopies.
- Three identical duplicate API rows were removed from the prepared series; original responses remain intact. No conflicting duplicate rows were found.
- All 7,706 retained OHLC rows have positive prices and satisfy low <= open/close <= high. No negative trading volumes were found.
- Seventeen overlapping dates, including major corporate-action windows, match the separate bhavcopy publication for OHLC, previous close, traded quantity and turnover. This checks two publications from the same exchange; it is not a complete independent audit of every observation.
- The 96 extracted capital-change rows sum to **13,532,538,722 shares**, exactly the issuer's total as at 16 April 2026. This is an extraction reconciliation, not evidence of strategy performance.
- Raw source hashes were checked; prepared CSVs were reopened successfully.

## Open issues - data not yet admitted for backtesting

1. **Lifetime coverage is incomplete.** Daily BSE prices from January 1978 until the NSE listing have not been obtained. The NSE series covers the requested NSE listing date onward, but calendar completeness is not independently certified.
2. **The 1997 bonus date needs reconciliation.** Yahoo's date creates a conspicuous adjustment discontinuity relative to the exchange records. The vendor series is retained only as a comparison source; it is not silently adopted or repaired.
3. **Three previous-close anomalies remain.** 8 July 1996 reports zero previous close; 22 July 1996 and 1 March 1997 report previous closes that differ from the preceding observed close. Separate bhavcopies repeat these values. They remain flagged rather than overwritten.
4. **Exchange-calendar review remains open.** There are 419 weekday absences across the range, many potentially holidays or other non-trading days. They have not been labelled as missing sessions and no prices were forward-filled. The 116 Yahoo-only dates all have zero volume, so they were not used to fill the NSE series.
5. **Adjustment accounting remains open.** No new bonus, rights, demerger or dividend factors have been applied. Exchange quotes, adjusted analytics and total-return series must remain distinct. The earlier dividend ex/payment dates and distributions before FY 1989-90 are incomplete.
6. **Corporate coverage has limits.** The share-capital register runs through 16 April 2026; later issuance coverage is not asserted. Corporate actions are not an exhaustive list of news, earnings, policy or business developments that may influence market prices.

## Reproduce this collection

The collection script uses public endpoints and `requests`; it does not use broker credentials or modify the website database. Existing successful downloads are reused. Run from the Backtests project parent with Python and `requests` available:

```bash
python3 Backtests/scripts/collect_reliance_sources.py --history
python3 Backtests/scripts/collect_reliance_sources.py --archives
python3 Backtests/scripts/collect_reliance_sources.py --documents
```

Then run `python3 Backtests/scripts/prepare_reliance_data.py`. It uses the installed `pdftotext -layout` utility to extract the issuer tables and performs data checks only, never strategies. The snapshot date and cut-off are fixed deliberately; collecting a later snapshot requires a new dated folder and explicit cut-off review.

## Primary references

- [NSE equity security master](https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv)
- [NSE historical data](https://www.nseindia.com/report-detail/eq_security)
- [Reliance share-capital history](https://rilstaticasset.akamaized.net/sites/default/files/reports/Build-up-of-Equity-Share-Capital.pdf)
- [Reliance dividend history](https://rilstaticasset.akamaized.net/sites/default/files/2024-05/RIL-dividend-history-since-1990_0.pdf)
- [Reliance 2000-01 annual report, archived by BSE](https://www.bseindia.com/HIS_ANN_RPT/HISTANNR/2001/RELIANCE_INDS_LTD-500325-MARCH-2001.PDF)
- [NSE 2006 demerger circular](https://archives.nseindia.com/content/circulars/cmtr7014.htm)
- [Reliance 2023 demerger disclosure](https://www.ril.com/sites/default/files/2023-08/Update%20on%20the%20Scheme%20of%20Arrangement.pdf)
- [NSE 2023 demerger circular](https://nsearchives.nseindia.com/content/circulars/FAOP57525.pdf)

## Work boundary

No strategy rules were chosen, no parameters were searched, no backtests or walk-forward validations were run, and no live trades were placed. The website and personal mentorship projects were not modified. The six implementation milestones remain open; this is a separately requested data-collection step.
