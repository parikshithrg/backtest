# Reliance post-2000 verification

Audit date: 23 November 2026. Data period: 3 January 2000 through 20 November 2026. Scope: source verification and action arithmetic only. **No backtest or parameter search was run.**

## Decision

The 6,686 daily observations pass the basic checks and session-date reconciliation. The dataset is **not fully cleared for strategy backtesting**: archival verification is incomplete because of exchange access denials, six cross-provider disagreements remain unresolved, and corporate-action execution accounting must be specified before returns are simulated.

## Results

| Verification | Result |
|---|---|
| Missing core OHLC/volume fields | 0 |
| Invalid OHLC ranges or negative/non-integer volumes | 0 |
| Duplicate dates in prepared data | 0; the earlier three identical source duplicates remain documented |
| Previous-close continuity discrepancies after 2000 | 0 |
| Sessions in bounded NSE Nifty history | 6,685 |
| Missing Reliance observations on those index dates | 0 |
| Extra Reliance date | 2 March 2024, confirmed as an NSE special live trading session |
| Separate bhavcopy comparisons obtained | 2,875; all match |
| Retained records without downloadable bhavcopies | 3,811; not labelled verified |
| Yahoo OHLC comparisons after scale reconciliation | 6,646 dates compared; 19 have disagreements |
| Yahoo missing/blank records on Reliance dates | 40; not used to fill or delete NSE observations |
| Disagreements where bhavcopy supports NSE | 13 |
| Disagreements unresolved for lack of archive | 6 |
| Raw source hash failures | 0 |
| Known-answer parser and action-arithmetic tests | 5 passed |

The bhavcopy comparison checks open, high, low, **closing price**, previous close, volume and turnover. Volume must match exactly; currency values allow INR 0.011 to accommodate representation/rounding. Last-traded and settlement prices are not substituted for the exchange closing price. The publications come from the same exchange, so matching them checks distribution/normalisation consistency rather than providing an independent market measurement.

## Session completeness

The official index history was requested in **131 contiguous windows**. The annual probe responses were capped and were not used as evidence of complete years. The bounded responses were checked for date range and response size.

Every observed Nifty-session date has a Reliance observation. The only Reliance date absent from that index publication is Saturday **2 March 2024**. [NSE circular MSD60942](https://nsearchives.nseindia.com/content/circulars/MSD60942.pdf), dated 1 March 2024, confirms special live trading in equity and equity derivatives that day. The circular's text was verified through the web source; direct PDF download was denied. Its evidence method is recorded in `special_session_evidence.json`.

This establishes session alignment against those two official references for this period. It is not a claim that an index history is a formal calendar for every market segment. Weekend dates were retained when supported by actual sessions; absent weekdays were not automatically treated as missing prices. No synthetic or forward-filled prices were introduced.

## Archive access and cross-provider disagreements

The audit attempted bhavcopy retrieval across the date range, including absent weekdays and remaining weekends. A 403 response means **access denied**, not holiday or data absence. The acquisition metadata preserves these failures. Available original snapshot bhavcopies were reused without alteration.

Of the 19 differences against Yahoo, 13 are in 2007 and the downloaded exchange bhavcopies support the NSE history. The six unresolved dates are:

| Date | Field(s) differing after scale reconciliation |
|---|---|
| 15 September 2015 | Close |
| 16 October 2015 | Close |
| 30 November 2015 | Close |
| 10 July 2017 | Open, high |
| 18 March 2025 | Open, high, low |
| 2 May 2025 | Close |

The audit also attempted NSE's separate security-wise delivery reports on these and the missing-secondary dates: all 46 requests were denied. No alternate values have been invented or silently selected. NSE values are retained with source labels, and the Yahoo comparison series stays quarantined.

Yahoo and exchange OHLC are on different adjustment bases. For comparison only, the audit records one fixed observed scale at the start of each known action segment, then compares every overlapping OHLC record using that fixed scale. A raw-price-equivalent discrepancy above INR 0.051 is flagged. These scales are **not asserted legal corporate-action factors**, are not optimised strategy parameters and are not used to create an admitted trading series. Provider volume is not compared as nominal volume because the vendor also adjusts it.

## Corporate actions

| Event | Verified | Still required before a simulator uses it |
|---|---|---|
| 2009, 2017, 2024 bonuses | Official NSE ex-dates and 1:1 entitlements; analytical price factor 0.5 | Actual share entitlements, cost-basis/quantity handling and a consistent signal-price basis |
| 2020 rights issue | 1:15 at INR 1,257; 13 May ex-date; last cum close INR 1,479.25; exact formula agrees with published 0.990610 factor to six decimal places | Policy for receiving/selling entitlements or subscribing, payment calls and cash requirements |
| 2006 demerger | Date and four resulting-company entitlements in the original official evidence | Treatment of resulting securities and the interval before they become tradable; a parent-only gap is not the full shareholder return |
| 2023 Jio Financial demerger | Ex-date and 1:1 entitlement in the original official evidence | Treatment of distributed shares and subsequent listing; do not substitute tax allocation for market value |
| Dividends | Nominal issuer dividend schedule and official NSE ex-dates from 2005 onward | Earlier exact ex/payment dates remain incomplete; receivables and payment/reinvestment rules must be explicit |

The rights reference is [NSE FAOP44356](https://nsearchives.nseindia.com/content/circulars/FAOP44356.pdf), Annexure 1:

```
Theoretical ex-rights price = (15 × 1479.25 + 1257) / 16
                           = INR 1465.359375
Reference price factor     = 1465.359375 / 1479.25
                           = 0.990609683961... (published: 0.990610)
```

This is a theoretical reference for price rebasing, not an executed stock price or a free share distribution. The source is an F&O adjustment circular; it corroborates the entitlement and arithmetic, but does not itself specify how an equity strategy must manage rights.

The issuer's 2023 tax cost-allocation notice assigns 95.32% to RIL and 4.68% to RSIL. Those are acquisition-cost proportions for taxation; they have **not** been applied as market-price adjustments. A directly retrieved [Zerodha explanation](https://support.zerodha.com/category/trading-and-markets/charts-and-orders/charts/articles/kite-charts-not-matching-as-per-the-records-in-nse-or-bse) also documents why vendor adjustment methodologies can differ.

The targeted official NSE action query for 2000-2004 returned no rows. This is not proof that there were no dividends; the issuer's fiscal-year schedule confirms dividends but does not supply every ex/payment date. No nominal amount was reconstructed from Yahoo's adjusted dividend amounts.

## Files and controls

- `daily_prices_post2000_audited.csv`: all 6,686 original observations with session evidence, per-date archival verification status and an explicit blocked strategy-admission label.
- `all_bhavcopy_comparisons.csv`: every successful archival price comparison.
- `unverified_archive_dates.csv`: the 3,811 unavailable archival checks, with request status and URL.
- `secondary_price_disagreements.csv`, `secondary_missing_dates.csv`, `secondary_scale_anchors.csv`: full comparison trail and scale assumptions.
- `verified_session_dates.csv`: official index dates plus the documented special session.
- `corporate_action_verification.csv`: confirmed facts and factors, separate from unresolved execution policy.
- `summary.json`: machine-readable outcome and readiness status.

Sources are preserved in `data/raw/RELIANCE/verification-2026-11-23/`; the original collection remains unchanged. File fingerprints are included in `artifact_manifest.json`. The website and Trading Mentorship projects were not modified.

To reproduce with sources already saved:

```bash
python3 scripts/audit_reliance_post2000.py
python3 -m unittest discover -s tests -p 'test_reliance_data_verification.py' -v
```

## Remaining work

1. Obtain another admissible publication for the six unresolved disagreement dates and the outstanding archival checks. Repeated access-denied responses are a source-access limitation, not evidence that the stored NSE rows are wrong.
2. Resolve older dividend ex/payment dates, or explicitly constrain any future study's treatment and eligible dates without silently omitting distributions.
3. Write and verify the corporate-action execution/entitlement policy before running performance calculations. Keep raw execution quotes, analytical adjusted prices and total-return accounting distinct.

All six original implementation milestones remain incomplete. Historical-data audit milestone 3 has progressed, but is not marked complete. This audit makes no claim that a trading strategy has an edge.
