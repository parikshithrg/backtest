# Sector/year and relative-strength diagnostics

The unchanged sector-index SMA200 study is split by sector, stock, entry year and saved execution scenario. Source: `outputs/sector-index-sma200-v1`. Output: `outputs/sector-year-relative-strength-v1/REPORT.md`.

This work labels existing trades; it does not add an RS entry filter or rerun execution. Nifty is a relative-performance comparator, not a reinstated SMA200 market gate. The stock crossover, sector SMA200 gate, stock-vs-sector leadership, fees, fills and exits are unchanged.

## RS and clocks

At the exact saved source session before entry, use the existing 20-sector-observation return endpoints for both sector and Nifty:

`RS = (sector_end / sector_start) / (Nifty_end / Nifty_start) - 1`.

Positive means strictly greater than zero; equality is nonpositive. Missing or conflicted exact endpoint closes are unknown. No as-of fill or entry-day close is used. Positive relative performance can occur while both indices fall. The separate excess-return column is a percentage-point difference, not the growth-factor RS itself.

The existing stock-leadership gate means stocks outperform their sector over the same endpoints. Every positive-sector-RS saved trade therefore also outperforms Nifty over those endpoints; the implementation independently checks this.

Calendar-year sector/Nifty returns use the prior year's last Nifty session and the year's last retained Nifty session, requiring sector prices on both exact dates. First-year missing prior closes remain unknown. These annual values are context only, never entry labels. Partial2026 ends24December2026.

## Reading the outputs

- `sector_year_summary.csv`:486 compact sector/year rows, full and positive-RS slices under both cost cases, plus separate annual RS context.
- `stock_overview.csv`:all500 stocks, original coverage status, full and positive-RS PF/counts/P&L/claims/open positions and latest results.
- `stock_year_overview.csv`:13500 paired stock/year rows, with both execution scenarios and positive-RS diagnostics.
- The unchanged full-history closed-profit/no-known-claim list has100names. The positive-RS-only list has99without slice claims, including9with full-account claims outside the slice. Their intersection has72names. Three intersection names have a full-account open position elsewhere; none of the99has an open position inside its positive-RS slice.
- Only12of the99positive-RS survivors have10or more closed slice trades in both cases;none has20in both. These counts are sample warnings, not significance thresholds or a certified watchlist.
- ALL overlaps the POSITIVE/NONPOSITIVE/UNKNOWN components. Do not sum ALL with those components.

Positive sector closed P&L is a sum across independent stock/episode accounts, not a shared-capital return. Sector PF is not used as a headline. Closed rupee profit and average risk-normalized R can have different signs. All original open and economic boundary claims remain unpriced.

## Results and limits

Auto, Financial Services, FMCG, Media and Metal have positive full-history closed rupee P&L in both scenarios. Within pre-entry positive-RS entries, Auto, FMCG, Media and Metal remain positive in both; Financial Services does not. The broad positive-RS HEAVY slice has negative mean netR, so these inspected results do not establish a universally beneficial RS filter. Later-year results and no-trade cells remain visible.

The higher-stress case still combines0.25%slippage and10-observation cash release versus CENTRAL0.1%/5. Current verified fees applied to historical prices are not reconstructed actual historical charges. Current-industry exposure mapping, backcast index history, publication/source/calendar/identity/action uncertainty, omitted distributions and correlated entries remain.

Eight focused fixtures and independent exact Fraction RS/timing/accounting checks pass:55765sector dates,6288unchanged closed trades,240pending entries,4000stock/scenario/scope rows,27000stock/year rows,3888sector/year/scope rows and459calendar-context rows. All4049frozen source/result/policy/site pins are preserved. Code, tests and plan are in the output input capsule.

The positive-RS subset is not the backtest of an entry-filtered strategy: rejecting entries can change subsequent cash, occupancy, quantities and fills. No rule, selected filter, fresh holdout, calibrated probability, statistical edge or live/paper deployment is claimed.
