# Simple mean-reversion experiment — 28 December 2026

One frozen daily long-only RSI(2) pullback hypothesis was evaluated across all **500 stocks** using four parallel stock workers. There was no threshold/period search. All existing costs, sizing, stops/targets, source windows and execution mechanics remain unchanged. The result contains1,000primary stock/book rows,1,002including the retained alternative-LOW path, and5,500annual selection rows.

**The stock-level results below pass the descriptive PF>1 /20+closed-trade screen. They are research candidates, not validated edges.** The sample threshold is practical, not a statistical significance test. Selection across500stocks and all previously tried hypotheses has not yet been adjusted for multiple testing; this historical data has already been viewed. No pooled universe PF or total profit is used to identify stocks.

## Actual stock-wise candidates

| Stock | Selected-policy PF | Closed trades | Net expectancy R/trade | Closed net P&L ₹ | Actual2026 PF / trades |
| --- | --- | --- | --- | --- | --- |
| AEGISLOG | 1.05 | 24 | 0.020 | 507.83 | 0.87 / 7 |
| MUTHOOTFIN | 1.26 | 44 | 0.065 | 3266.65 | 3.92 / 6 |
| NEULANDLAB | 1.15 | 32 | 0.007 | 1515.83 | 0.38 / 8 |

Policy figures cover entries permitted by annual earlier-only selection from2016through24December2026. They combine independent stock episodes, not one shared-capital account. Actual2026numbers are exit-year closed-trade results; carried-in trades are counted separately in the exports. Ordinary terminal holdings remain open and are not automatically liquidated. Net expectancy R divides each net trade P&L by its original quantity×(entry price−initial stop), so gaps and costs can produce losses beyond−1R.

## Selection and sample counts

| Book | Stocks with closed trades | Complete PF>1 /20+trades | Stocks with unresolved boundaries |
| --- | --- | --- | --- |
| SHADOW | 483 | 16 | 101 |
| SELECTED | 43 | 3 | 0 |

Before1January2026,21stocks passed the earlier-only selection rule. Ofthose,20had2026closed policy trades and3had2026PFabove1. No-trade stocks are not counted as winners. These counts do not establish stability or a superior strategy.

## Earlier-selected examples, including later losses

Displayed in descending **training PF before2026**, never sorted on later performance:

| Stock | Earlier PF / trades | Actual2026 PF / trades |
| --- | --- | --- |
| ZENTEC | 1.63 / 37 | 0.92 / 10 |
| AEGISLOG | 1.41 / 38 | 0.87 / 7 |
| NEULANDLAB | 1.38 / 44 | 0.38 / 8 |
| SHRIPISTON | 1.37 / 21 | 0.62 / 14 |
| STLTECH | 1.33 / 44 | 0.45 / 8 |
| POLICYBZR | 1.28 / 25 | 0.69 / 2 |
| KSB | 1.24 / 36 | 0.02 / 4 |
| PRIVISCL | 1.21 / 23 | 0.47 / 13 |
| MUTHOOTFIN | 1.21 / 63 | 3.92 / 6 |
| AIAENG | 1.20 / 56 | 0.98 / 9 |

## Frozen trading rules

- **Signal data:** existing Kite daily research closes. **Fills, sizing and marks:** existing raw-NSE OHLCV. Indicators reset at each retained episode; no price interpolation or cross-boundary history is invented.
- Wilder RSI(2) uses the mean of the first two gain/loss changes as its seed; subsequent averages use half the prior value plus half the new change. RSI is50when gain and loss are both zero and100when gains are positive with no loss. Arithmetic uses60-digit precision.
- After201completed source closes, enter only on an RSI downcross from>=10to<10 while the stock closes strictly above its200-close SMA. Submit the buy for the next observed session's open. A rejected cross is not retried while RSI simply remains below10.
- A close strictly above the5-close SMA creates an exit for the next observed open. Exit takes precedence if entry/exit conditions coincide. Existing sticky exit/liquidity, 5% stop,10% target, stop-first ambiguity, adverse slippage, fees, whole-share sizing and modeled cash-release rules are unchanged. There is no added maximum holding period or forced final sale.
- ₹25,000 entry notional, ₹1lakh per independent episode, long-only. No broad-market/sector filter and no intraday data. The legacy execution adapter's old `SMA_sticky_exit` label is retained as provenance under `execution_adapter_reason`; new ledgers call the signal exit `MEAN_REVERSION_STICKY_EXIT`.
- Each Jan1from2016through2026, select stocks using only same-strategy shadow trades enteredANDclosed strictly before that date: PF>1,atleast20trades,no already-known unresolved boundary position. Then **actually resimulate** selected entry permissions. Existing holdings keep their exits through deselection; no later outcome chooses the earlier list.

## Verification and limitations

Independent checks passed for all500stocks and every source indicator/signal record, accepted entry clock, annual training cutoff, stock PF/expectancy and ledger arithmetic. Counts: **1,873,261source observations, 544,922signal records, 20,757accepted entry records, 20,602closed-trade records and 3,746,522primary daily marks. This audits the implementation; it is not a second simulation of every rejected fill or statistical evidence of profitability. **1042tests passed.**

113primary boundary-claim rows affect101distinct stocks. The selected book has no realized boundary claims in this run; shadow claims remain visible and disqualify selection only after their known date. The three trusts remain excluded. Unsupported source boundaries still produce independent episode resets; their held positions are not silently liquidated or economically resolved. Current-constituent survivorship, provider retrospective adjustments, historical identity/action/calendar/publication uncertainty, missing dividends and modeled fees/fills remain flags. No freshOOS, corrected p-value, confidence-bound edge, cost robustness or shared-capital profitability claim is made. Do not compare this directly with the trend study as if eligibility were identical: that study additionally required market/sector-proxy coverage.

## Files and remaining work

[500-stock scorecard](stock_scorecard.csv) · [Research candidates](research_candidates.csv) · [Primary stock results](primary_stock_results.csv) · [All paths](stock_wise_results.csv) · [Annual selections](annual_earlier_selection.csv) · [2026follow-through](selection_2026_followthrough.csv) · [Unresolved claims](unresolved_boundary_claims.csv) · [Independent checks](independent_verification.json).

**Two research campaign milestones remain:** chance/multiple-testing/robustness and shared-capital confirmation; prospective shadow observation(inactive). Product milestones0remaining;collection0/4remaining(0%by milestone count), not historical cleanliness. No live orders or prospective observation were activated.
