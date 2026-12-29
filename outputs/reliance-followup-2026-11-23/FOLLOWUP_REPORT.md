# Reliance follow-up: source reconciliation and entitlement accounting

23 November 2026. One stock, daily timeframe. No strategy, parameter search or walk-forward study was run. This report supersedes the outstanding-access and six-disagreement statuses in the earlier verification report; that earlier report remains unchanged as an audit snapshot.

## Price verification

The previously denied archive route became available on a bounded retry. All **3,811** outstanding files were obtained and compared. Together with the original 2,875 comparisons, **all 6,686 post-2000 records have now been checked** against a separately published NSE archive.

| Field | Matching records | Remaining observation |
|---|---:|---|
| Open | 6,686 / 6,686 | None found |
| High | 6,686 / 6,686 | None found |
| Close | 6,686 / 6,686 | None found |
| Previous close | 6,686 / 6,686 | None found |
| Volume | 6,686 / 6,686 | Exact quantity comparisons |
| Low | 6,685 / 6,686 | Conflicting NSE publications on 10 July 2017 |
| Turnover | 6,685 strict matches | One whole-rupee rounding-compatible difference |

There are **6,684 complete strict matches** across all seven compared fields. No original prices were overwritten. The earlier calendar reconciliation still holds: all 6,685 Nifty-history sessions are present, plus the independently documented special live session on 2 March 2024. Different distributions of the same exchange's data are useful cross-checks, not independent observations of the market or a guarantee of error-free data.

## Six earlier Yahoo disagreements

Separately downloaded NSE end-of-day press ZIPs contain dated `Pd` security-price files. Their normal-market `RELIANCE / EQ` rows agree with the stored NSE history on the previously disputed fields on all six dates. The 2015 Yahoo closing-price values match NSE's last-traded-price field after scale reconciliation, which explains their numerical difference from official close. This observation does not establish Yahoo's internal methodology.

| Date | NSE official close | Finding |
|---|---:|---|
| 15 September 2015 | 868.15 | Yahoo-implied close 867.00 matches NSE last trade |
| 16 October 2015 | 912.15 | Yahoo-implied close 914.80 matches NSE last trade |
| 30 November 2015 | 965.85 | Yahoo-implied close 967.10 matches NSE last trade |
| 10 July 2017 | 1,492.85 | Press file confirms the stored open/high; the full legacy-bhavcopy check exposes a separate low conflict below |
| 18 March 2025 | 1,238.80 | NSE press file confirms stored OHLC |
| 2 May 2025 | 1,422.40 | NSE press file confirms stored close |

See `six_disputed_dates_resolved.csv` for exact fields, values and source URLs. Yahoo remains a comparison source; it has not replaced the exchange series.

## One unresolved price-field conflict

**10 July 2017 low:** the NSE history and the dated NSE `Pd` press file both show **INR 1,489.10**, while the legacy daily bhavcopy shows **INR 1,412.00**. All three records are retained. There is no exchange correction notice in the collected evidence establishing why they differ.

The prepared data retains its original 1,489.10 with a source-conflict flag. Do not silently select the more profitable interpretation, delete the day, or call the low verified. A study using this low for signals, stops or fills needs either authoritative resolution or an explicitly reported sensitivity run under both values. A close-only data check is not evidence that an intraday-low-sensitive strategy is robust.

**13 July 2020 turnover:** history and press publication agree on **INR 61,905,840,822.60**. The legacy bhavcopy reports **61,905,840,823**. That is consistent with whole-rupee rounding, with a difference of INR 0.40. Prices and volume agree. The original turnover is retained and the rounding observation is disclosed rather than changing the general tolerance or discarding the source.

## Accounting component added

The new immutable entitlement component implements and tests:

- Bonus claims that affect economic value without assuming immediate tradability.
- Dividend receivables that become spendable cash only at an evidenced payment date, without double counting.
- Separate demerger-security claims; absent child prices raise an error rather than becoming zero.
- Separate rights entitlements; receiving a right never creates a free fully paid parent share.
- Event/release idempotence, historical knowledge dates, chronological state, future/stale-price guards and explicit failures for unsupported fractional allocations or unknown dates.

The accounting contract is in `docs/CORPORATE_ACTION_ACCOUNTING.md`. **Twenty-two tests pass:** sixteen entitlement-accounting cases plus six source-parsing/action-arithmetic checks. These are synthetic known-answer and parsing tests, not strategy backtests or a historical Reliance replay.

Rights subscription, staged calls, expiry, short borrow, cost-basis/realised-profit calculations, orders, commissions and fills are not implemented by this component. The 2020/2021 issuer call notices were captured as evidence for future implementation. No corporate-action-adjusted performance series has been declared valid merely because synthetic value-preservation examples pass.

## Remaining blockers

1. Resolve or explicitly bound the 10 July 2017 low before any strategy can depend on it.
2. Complete the historical event catalog: older exact dividend ex/payment dates, historical announcement/knowledge dates and verified bonus/child tradability dates. Five attempted pre-2005 press files returned 404; no ex-date was fabricated from the fiscal-year dividend table.
3. Implement and verify any rights subscription/conversion path or other unsupported action behaviour required by a historical replay.
4. Complete the simulation contract and its order/fill/accounting fixtures before choosing and testing strategy rules.

The broader pre-2000 issues, including the 1997 bonus-date conflict and unavailable original BSE lifetime history, remain outside this post-2000 verification. The website and personal mentorship project remain unchanged.

## Artifacts

| File | Purpose |
|---|---|
| `summary.json` | Current machine-readable status and per-field counts |
| `combined_archival_comparisons.csv` | All 6,686 price-archive comparisons |
| `publication_conflicts.json` | Exact conflicting source values |
| `six_disputed_dates_resolved.csv` | The six targeted press-file reconciliations |
| `daily_prices_post2000_source_checked.csv` | Original values plus explicit per-date verification and strategy-admission labels; conflicting fields remain flagged |
| `test_results.txt` | Recorded test run |
| `artifact_manifest.json` | Output fingerprints |

Raw sources and retrieval/hash metadata are preserved in `data/raw/RELIANCE/followup-2026-11-23/`. No strategy results exist. All six original implementation milestones remain incomplete; the raw-price audit portion of milestone 3 has advanced substantially.
