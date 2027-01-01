# Corrected results by stock and year — ₹1 lakh / ₹25,000 including charges

Read-only split of the eight existing ALL_IN_25K accounts:500stocks ×2setups ×2costs ×2symbolpriorities, grouped into2024,2025andpartial2026. No strategy, fee, funding, sizing or execution rule changed; no new backtest ran. Accounts carry positions, cash and profits across years. No annual cash reset or forced year-end sale.

**Each stock/year/cost/priority cell reports profit factor, closed-trade count and net profit after charges.** Closed results are assigned by exit year, including trades entered in earlier years. These figures are not that stock’s calendar-year mark-to-market return. Year-end open positions and their marked P&L are separate; future exit charges are not deducted until a sale. Portfolio equity changes are carried forward separately.

- [Candidate: all500stocks, yearly side-by-side comparison](nonpositive_rs_yearly_wide.csv).
- [Comparator: all500stocks, yearly side-by-side comparison](sector200_leader_yearly_wide.csv).
- [Both setups: complete detailed12,000rows](all_stock_year_results.csv).
- [Both setups:3,000stock/year comparison rows](all_stock_year_comparison.csv).
- [Portfolio-year closed P&L and carried equity](portfolio_years.csv).
- [Original closed trades and exit-year assignment](closed_trade_ledger.csv).

There are four separate case files per setup (CENTRAL/HEAVY × ASC/DESC), each1,500stock-yearrows. CENTRAL retains0.10%slippage;HEAVY0.25%; both retain identical corrected Zerodha-guided cash availability and verified current-fee scenarios. Capital is₹1,00,000initially, maximum₹25,000entryoutlayincludingfees, maximum4concurrentpositions, no borrowing. Both frozen setups retain20/50SMAcross,sector200leadership,stock20sectorleadership,nextopen,5%stop,10%target,bearishcross exit andSTOP_FIRST;candidate retains nonpositive sectorRS gate.

## Sample flags and dates

`NO_CLOSED_TRADES` distinguishes zero closes from losing trades; PF is blank. `SMALL_SAMPLE` flags1–19closes using the existing administrative20trade threshold, not a significance test. **Every annual cell is small or empty; maximum annual sample is4closedtrades.** INF means no recorded closed losses, not demonstrated reliability. `year_end_open_position` is that year’s actual saved final snapshot, not the2026ending flag copied backwards. Cross-year trade counts, full-run final opens, year-end locks/staleness and original source review flags are retained. 2026 ends24December and is explicitly partial.

## Candidate examples

Fixed explanatory examples include positive, losing and unfunded cells; no new selection rule. Each cell is **PF / closes / net₹**. All populated cells below are SMALL_SAMPLE; a dash is no closed trades.


### GLAND

| Exit year | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| 2024 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |
| 2025 | 6.92 / 2 / +2,010.59 | 6.92 / 2 / +2,010.59 | 5.73 / 2 / +1,943.29 | 5.73 / 2 / +1,943.29 |
| 2026 | INF / 1 / +2,404.71 | INF / 1 / +2,404.71 | INF / 1 / +2,408.21 | INF / 1 / +2,408.21 |

### WHIRLPOOL

| Exit year | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| 2024 | INF / 1 / +152.26 | INF / 1 / +152.26 | INF / 1 / +79.36 | INF / 1 / +79.36 |
| 2025 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |
| 2026 | INF / 1 / +2,454.00 | INF / 1 / +2,454.00 | INF / 1 / +2,458.33 | INF / 1 / +2,458.33 |

### VIJAYA

| Exit year | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| 2024 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |
| 2025 | 0.00 / 2 / -2,646.95 | 0.00 / 2 / -2,646.95 | 0.00 / 2 / -2,719.81 | 0.00 / 2 / -2,719.81 |
| 2026 | 1.82 / 2 / +1,070.78 | INF / 1 / +2,377.44 | 1.77 / 2 / +1,037.43 | 1.77 / 2 / +1,037.43 |

### GRANULES

| Exit year | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| 2024 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |
| 2025 | 0.00 / 1 / -1,315.51 | 0.00 / 1 / -1,315.51 | 0.00 / 1 / -1,352.21 | 0.00 / 1 / -1,352.21 |
| 2026 | 0.00 / 1 / -1,322.83 | 0.00 / 1 / -1,322.83 | 0.00 / 1 / -1,358.53 | — / 0 / 0.00 |

### CASTROLIND

| Exit year | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| 2024 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |
| 2025 | 0.00 / 1 / -1,340.88 | 0.00 / 1 / -1,340.88 | 0.00 / 1 / -1,375.39 | 0.00 / 1 / -1,375.39 |
| 2026 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |

### RELIANCE

| Exit year | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| 2024 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |
| 2025 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 | — / 0 / 0.00 |
| 2026 | — / 0 / 0.00 | INF / 1 / +2,394.28 | — / 0 / 0.00 | INF / 1 / +2,398.53 |

## Verification and limits

Publication is independently reconciled to every original saved trade and year-end account mark; see verification.json. All original data/economic-code and corrected parent artifacts remain pinned and untouched. Full historical adjustment, corporate-action, membership/survivorship, distributions, publication-time and exact broker payout/EPI latency uncertainties remain. No freshOOS or stock-wise edge claim is made from this regrouping. See the [parent funding model report](../zerodha-cash-availability-v1/REPORT.md).

Requested yearly split complete:0remaining tasks. Four original research roadmap items remain conditional, prospective observation inactive; product0remaining. Collection0/4remaining=0%by milestonecount, not historical-data cleanliness.
