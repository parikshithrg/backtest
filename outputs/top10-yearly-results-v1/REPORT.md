# Annual results — every stock, strategy and cost case

**Rules unchanged. No backtest was rerun.** This release regroups the saved native STOP_FIRST trade ledgers from the top-market-cap strategy batch.

## How to read the tables

- Main tables use **exit year**: each completed trade’s full net P&L, including both entry and exit charges, is booked to the calendar year of closure. This is not a mark-to-market annual account return or an annual tax statement.
- Companion entry-year tables group eventual closed outcomes by entry date, matching the earlier report convention; later exits are included and open outcomes remain right-censored.
- Daily years: 2000–2026. Five-minute years: 2015–2026. Each stock retains its actual source windows; **2026 is partial through 24 December**.
- Both CENTRAL and HEAVY keep their original fills, fees, funding clocks, stops and targets. No yearly cash reset, invented exit or extra trade was introduced.
- PF is the sum of positive net closed trade P&L divided by the absolute sum of negative net closed P&L. ∞ means no losing closed trade, not certain profitability. Empty/no-trade PF is undefined. PFs across years must not be averaged.
- **Small sample: fewer than 20 closed trades in that stock/strategy/cost/year.** This is a visibility threshold, not a statistical validation standard.
- Open and unresolved positions are counted separately at each period end using saved entry/exit dates and existing modeled claim known_on clocks. Their P&L is unknown and excluded from closed net profit, not assumed zero. Full-snapshot account claims are also retained, explicitly retrospective.
- No source observations, excluded sector admission, no qualified sector crossover evidence or no admitted intraday sessions produces blank performance when there are no outcome/held-position records. Source-supported no-trade books show zero closed trades and zero closed net P&L with undefined PF. A stock-year with some coverage is not necessarily a complete year.
- Nine primary top-ten NSE names were available; Jio Platforms remains missing and is not JIOFIN. Kotak Bank remains a rank-eleven supplement.

## Stock-wise tables

| Rank | Stock | Scope | Readable tables | Both-cost CSV |
|---|---|---|---|---|
| 1 | RELIANCE | PRIMARY_NSE_TOP10 | [Annual tables](stocks/RELIANCE.md) | [CSV](stocks/RELIANCE.csv) |
| 2 | HDFCBANK | PRIMARY_NSE_TOP10 | [Annual tables](stocks/HDFCBANK.md) | [CSV](stocks/HDFCBANK.csv) |
| 3 | JIO_PLATFORMS_UNAVAILABLE | PRIMARY_NSE_TOP10 | [Annual tables](stocks/JIO_PLATFORMS_UNAVAILABLE.md) | [CSV](stocks/JIO_PLATFORMS_UNAVAILABLE.csv) |
| 4 | BHARTIARTL | PRIMARY_NSE_TOP10 | [Annual tables](stocks/BHARTIARTL.md) | [CSV](stocks/BHARTIARTL.csv) |
| 5 | ICICIBANK | PRIMARY_NSE_TOP10 | [Annual tables](stocks/ICICIBANK.md) | [CSV](stocks/ICICIBANK.csv) |
| 6 | SBIN | PRIMARY_NSE_TOP10 | [Annual tables](stocks/SBIN.md) | [CSV](stocks/SBIN.csv) |
| 7 | TCS | PRIMARY_NSE_TOP10 | [Annual tables](stocks/TCS.md) | [CSV](stocks/TCS.csv) |
| 8 | BAJFINANCE | PRIMARY_NSE_TOP10 | [Annual tables](stocks/BAJFINANCE.md) | [CSV](stocks/BAJFINANCE.csv) |
| 9 | LT | PRIMARY_NSE_TOP10 | [Annual tables](stocks/LT.md) | [CSV](stocks/LT.csv) |
| 10 | SUNPHARMA | PRIMARY_NSE_TOP10 | [Annual tables](stocks/SUNPHARMA.md) | [CSV](stocks/SUNPHARMA.csv) |
| 11 | KOTAKBANK | SUPPLEMENTAL_NEXT_AVAILABLE_NOT_REPLACEMENT | [Annual tables](stocks/KOTAKBANK.md) | [CSV](stocks/KOTAKBANK.csv) |

## Complete exports

- [Calendar exit-year results, both costs side by side](yearly_exit_both_costs.csv)
- [Entry-year cohort results, both costs side by side](yearly_entry_both_costs.csv)
- [Exit-year long-form rows](yearly_exit_long.csv)
- [Entry-year long-form rows](yearly_entry_long.csv)
- [Exact closed-trade attribution ledger](closed_trade_attribution.csv)
- [Open and unresolved positions](pending_positions.csv)
- [Source reconciliation](full_history_reconciliation.csv)

## Limits and progress

Original current-market-cap/survivorship selection, source adjustments, corporate-action and cash-distribution gaps, sector-history exclusions, independent daily episode cash resets and conditional intraday price-basis/shortability assumptions remain unchanged. Different strategies have different available coverage; these annual tables do not constitute a new matched-coverage selection test. No stock or strategy is promoted based on the yearly split.

Requested annual split complete. Seven steps remain in the earlier edge-research sequence; Step 2 is not advanced by this regrouping. Product 0; original collection 0/4 remaining (0% by milestone count, not historical-data cleanliness). Prospective observation remains inactive.

## Verification

Eleven known-answer accounting/clock tests and the independent original-ledger audit passed. All 520 full-history reconciliations match source PF, trade counts and net profit exactly; 28,125 source trade records and 280 pending-position records are retained across the independent strategy/cost/direction books. These are alternative modeled accounts, not independent observations or one shared portfolio. The prior release’s 83 artifact pins and 9,062 source/core pins remain unchanged. See [audit](independent_verification.json) and [test log](tests.log).
