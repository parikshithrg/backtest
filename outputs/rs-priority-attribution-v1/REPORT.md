# Why symbol priorities produce different outcomes

The alphabetical priority is an implicit allocation policy when several valid signals compete for spendable cash or position slots. A different first purchase changes holdings, exit dates, sale-credit availability and the next signals the account can fund. It is a path-dependent portfolio effect. It does not establish that descending symbols predict better returns.

This report attributes the eight saved 2024-start runs. Strategy, eligibility, prices, stops, targets, quantities and costs are unchanged; no strategy was rerun. The analysis protocol acknowledges that the parent results and first divergence had already been inspected. This is descriptive attribution, not a new blind test or a causal remove-one-trade experiment.

## Reconciliation across both setups and cost cases

All amounts below are rupees; differences mean DESC minus ASC. Closed net is after recorded trading charges and slippage in the fills. Ordinary open P&L includes entry fees but excludes a future exit fee.

| Setup / cost | ASC closed net (n) | DESC closed net (n) | Closed gap | Open gap | Ending equity gap | Exact common closes |
| --- | --- | --- | --- | --- | --- | --- |
| NONPOSITIVE_RS_CENTRAL | +4,047.72 (126) | +37,747.63 (128) | +33,699.91 | +337.69 | +34,037.60 | 89 |
| NONPOSITIVE_RS_HEAVY | -3,712.13 (99) | +13,785.61 (106) | +17,497.74 | +0.00 | +17,497.74 | 70 |
| SECTOR200_LEADER_CENTRAL | -51,644.05 (126) | -32,565.04 (134) | +19,079.01 | -230.43 | +18,848.58 | 64 |
| SECTOR200_LEADER_HEAVY | -15,290.34 (114) | -880.20 (136) | +14,410.14 | -1,501.06 | +12,909.08 | 49 |

All **272 common closed trades** have identical quantities, entry/exit prices, fees, exits and P&L within their cost pair. Divergent funded entries explain the differences. CENTRAL versus HEAVY is a joint slippage/funding-delay comparison, not a pure brokerage subtraction.

## The first higher-cost candidate split

On **14 February 2024**, the NONPOSITIVE_RS accounts had identical opening states: no holdings, four free slots, ₹99,388.23 accounting cash, but only **₹29,508.35 spendable**. ₹69,879.88 was awaiting the modeled sale-credit release. BSE needed ₹22,883.85 and WHIRLPOOL ₹24,029.20; their combined outlay exceeded spendable cash.

| Priority | Funded stock | Spendable after entry | Rejected stock | Exit | Closed net | Sale-credit due |
| --- | --- | --- | --- | --- | --- | --- |
| ASC | BSE | ₹6,624.50 | WHIRLPOOL | 22 Feb 2024 | −₹1,261.99 | 6 Mar 2024 |
| DESC | WHIRLPOOL | ₹5,479.15 | BSE | 15 Feb 2024 | +₹79.36 | 29 Feb 2024 |

The position cap was not binding at this first split. Spendable cash was. The **10 observed-stock-session sale-credit delay is the existing HEAVY stress assumption**, not a statement of current Zerodha settlement terms. It makes cash availability consequential even when the account holds no shares. The first pair contributes only ₹1,341.35 of the final ₹17,497.74 gap; later opportunities diverge as funding and holdings evolve.

## Higher-cost candidate: where ₹17,497.74 comes from

| Funded trade group | ASC closes | ASC closed net | DESC closes | DESC closed net |
| --- | --- | --- | --- | --- |
| Common entries | 70 | +₹1,938.45 | 70 | +₹1,938.45 |
| ASC-only entries | 29 | −₹5,650.58 | 0 | ₹0 |
| DESC-only entries | 0 | ₹0 | 36 | +₹11,847.16 |

One additional ordinary open entry is common and contributes −₹63.10 to each account. The 65 different closed entries, rather than simply seven extra trades, create the closed-P&L gap. DESC pays **₹578.01 more closed-trade fees**. Its gross-after-fill advantage is ₹18,075.75, leaving ₹17,497.74 after that fee difference.

## Individual stock contributions — higher-cost candidate

Sorted by absolute closed-P&L difference to include both favourable and adverse examples. Counts and PF are descriptive; every stock/case has at most four closes. An absent trade contributes zero to its saved ledger; zero is not an estimate of a hypothetical trade return. INF means no recorded closed losses, not a reliable infinite edge.

| Stock | ASC n / PF | ASC net | DESC n / PF | DESC net | DESC − ASC |
| --- | --- | --- | --- | --- | --- |
| GLAND | 0 /  | +0.00 | 2 / INF | +4,762.17 | +4,762.17 |
| WOCKPHARMA | 0 /  | +0.00 | 2 / INF | +4,595.60 | +4,595.60 |
| GRANULES | 2 / 0E+2 | -2,710.74 | 0 /  | +0.00 | +2,710.74 |
| VIJAYA | 2 / 1.75202461937155814706835114998380304502753482345319080012958 | +1,021.46 | 4 / 0.585836952133368782803068348547064094610695892785048201431765 | -1,682.38 | -2,703.84 |
| CASTROLIND | 2 / 1.76658983997266229942052799569576629174270570529086295523452 | +1,054.36 | 1 / 0E+2 | -1,375.39 | -2,429.75 |
| BANKINDIA | 0 /  | +0.00 | 1 / INF | +2,428.30 | +2,428.30 |
| ICICILIFE | 0 /  | +0.00 | 1 / INF | +2,417.61 | +2,417.61 |
| BALRAMCHIN | 1 / INF | +2,412.91 | 0 /  | +0.00 | -2,412.91 |
| ZENSARTECH | 0 /  | +0.00 | 1 / INF | +2,411.01 | +2,411.01 |
| HINDZINC | 0 /  | +0.00 | 1 / INF | +2,408.31 | +2,408.31 |
| UNIONBANK | 0 /  | +0.00 | 1 / INF | +2,401.71 | +2,401.71 |
| RELIANCE | 0 /  | +0.00 | 1 / INF | +2,398.53 | +2,398.53 |
| POONAWALLA | 0 /  | +0.00 | 1 / INF | +2,375.29 | +2,375.29 |
| MPHASIS | 0 /  | +0.00 | 1 / INF | +2,334.77 | +2,334.77 |
| BAJFINANCE | 1 / INF | +2,332.37 | 0 /  | +0.00 | -2,332.37 |

## Individual trade drivers — higher-cost candidate

Largest absolute closed-net differences. A dash means that entry was not funded in that account. The opposite-account rejection reason is preserved in the full CSV. These are observed ledger differences, not independent counterfactual trade effects.

| Stock | Entry | ASC exit / net | DESC exit / net | Difference |
| --- | --- | --- | --- | --- |
| CASTROLIND | 2024-06-28 | 2024-07-03 / +2,429.75 | — / +0.00 | -2,429.75 |
| BANKINDIA | 2025-09-15 | — / +0.00 | 2025-10-20 / +2,428.30 | +2,428.30 |
| ICICILIFE | 2024-03-02 | — / +0.00 | 2024-03-11 / +2,417.61 | +2,417.61 |
| BALRAMCHIN | 2024-06-10 | 2024-06-13 / +2,412.91 | — / +0.00 | -2,412.91 |
| ZENSARTECH | 2024-03-26 | — / +0.00 | 2024-05-03 / +2,411.01 | +2,411.01 |
| HINDZINC | 2025-12-15 | — / +0.00 | 2025-12-24 / +2,408.31 | +2,408.31 |
| GLAND | 2026-04-29 | — / +0.00 | 2026-05-11 / +2,408.21 | +2,408.21 |
| UNIONBANK | 2026-11-06 | — / +0.00 | 2026-11-16 / +2,401.71 | +2,401.71 |
| RELIANCE | 2025-10-24 | — / +0.00 | 2026-01-05 / +2,398.53 | +2,398.53 |
| POONAWALLA | 2025-09-22 | — / +0.00 | 2025-10-06 / +2,375.29 | +2,375.29 |
| GLAND | 2024-11-28 | — / +0.00 | 2025-01-03 / +2,353.96 | +2,353.96 |
| MFSL | 2024-02-26 | — / +0.00 | 2024-03-28 / +2,350.96 | +2,350.96 |
| WOCKPHARMA | 2025-06-09 | — / +0.00 | 2025-06-11 / +2,343.76 | +2,343.76 |
| MPHASIS | 2024-06-11 | — / +0.00 | 2024-07-08 / +2,334.77 | +2,334.77 |
| BAJFINANCE | 2025-09-15 | 2025-10-23 / +2,332.37 | — / +0.00 | -2,332.37 |

## Early propagation after the first split

These are chronological divergent entries, not all direct contests from identical account states. The saved opposite-case reason shows what prevented that entry.

| Entry | Stock | ASC net | DESC net | Opposite-case reason |
| --- | --- | --- | --- | --- |
| 2024-02-14 | BSE | -1,261.99 | +0.00 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-02-14 | WHIRLPOOL | +0.00 | +79.36 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-02-19 | CRISIL | -1,551.85 | +0.00 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-02-19 | SBILIFE | +0.00 | -625.94 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-02-26 | 360ONE | -1,357.73 | +0.00 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-02-26 | MFSL | +0.00 | +2,350.96 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-03-02 | ICICILIFE | +0.00 | +2,417.61 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-03-12 | NESTLEIND | -1,298.69 | +0.00 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-03-26 | ZENSARTECH | +0.00 | +2,411.01 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-04-05 | TATAELXSI | -1,332.59 | +0.00 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-04-15 | RADICO | +0.00 | -1,319.42 | INSUFFICIENT_SHARED_SPENDABLE_CASH |
| 2024-04-18 | GILLETTE | -103.38 | +0.00 | INSUFFICIENT_SHARED_SPENDABLE_CASH |

## Yearly accumulation — higher-cost candidate

Closed trades are assigned by exit year; account-equity gaps additionally include marked open positions. 2026 ends on 24 December and is partial.

| Year | ASC n / net | DESC n / net | Closed-net gap | Year-end equity gap |
| --- | --- | --- | --- | --- |
| 2024 | 44 / -1,815.78 | 44 / +5,793.46 | +7,609.24 | +7,901.45 |
| 2025 | 29 / -3,006.42 | 32 / +4,671.09 | +7,677.51 | +16,011.43 |
| 2026 | 26 / +1,110.07 | 30 / +3,321.06 | +2,210.99 | +17,497.74 |

## Why an entry was funded in only one account

Counts are unique funded entries missing from the other ledger, grouped by that other account’s recorded entry-phase outcome. They exclude ordinary signals rejected by both accounts. Holding-state differences can propagate earlier allocation choices; these categories are not isolated causal effects.

| Pair | Funded side | Opposite-account reason | Entries |
| --- | --- | --- | --- |
| NONPOSITIVE_RS_CENTRAL | ASC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 11 |
| NONPOSITIVE_RS_CENTRAL | ASC_ONLY | MAX_SHARED_POSITIONS | 27 |
| NONPOSITIVE_RS_CENTRAL | DESC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 27 |
| NONPOSITIVE_RS_CENTRAL | DESC_ONLY | MAX_SHARED_POSITIONS | 14 |
| NONPOSITIVE_RS_HEAVY | ASC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 27 |
| NONPOSITIVE_RS_HEAVY | ASC_ONLY | MAX_SHARED_POSITIONS | 2 |
| NONPOSITIVE_RS_HEAVY | DESC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 35 |
| NONPOSITIVE_RS_HEAVY | DESC_ONLY | MAX_SHARED_POSITIONS | 1 |
| SECTOR200_LEADER_CENTRAL | ASC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 55 |
| SECTOR200_LEADER_CENTRAL | ASC_ONLY | MAX_SHARED_POSITIONS | 8 |
| SECTOR200_LEADER_CENTRAL | DESC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 69 |
| SECTOR200_LEADER_CENTRAL | DESC_ONLY | MAX_SHARED_POSITIONS | 3 |
| SECTOR200_LEADER_HEAVY | ASC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 52 |
| SECTOR200_LEADER_HEAVY | ASC_ONLY | MAX_SHARED_POSITIONS | 16 |
| SECTOR200_LEADER_HEAVY | DESC_ONLY | INSUFFICIENT_SHARED_SPENDABLE_CASH | 85 |
| SECTOR200_LEADER_HEAVY | DESC_ONLY | MAX_SHARED_POSITIONS | 3 |

## Interpretation and retained limitations

The results are sensitive to an arbitrary allocation order. That weakens confidence that the unchanged setup produces a robust deployable edge with this shared-capital contract. Choosing DESC now, or selecting the profitable tickers shown here, would use the outcomes to choose the rule. The existing **RETIRE_SETUP_CANDIDATE** advancement decision remains unchanged; this diagnostic supplies an explanation, not a rescue rule.

All eight source accounts have zero known boundary locks and zero stale final active marks. Fourteen ordinary open records remain across the eight alternative accounts; they are not fourteen holdings in one portfolio. Historical identity, corporate-action, publication-time, price-adjustment and distribution reviews remain attached. A current-universe sample is not a historical survivorship-free universe. Accounting reconciliation does not certify those economic inputs. No stock-specific edge is established by one to four trades.

## Verification and files

Eleven known-answer attribution tests passed. An independent previous-close-plus-fill reconstruction verified 5,928 opening account states and 6,272 entry-phase decisions, 709 union entry records, 2,000 stock-pair rows, 12 yearly gaps and 2,964 daily equity gaps. The 500-row higher-cost stock table exactly matches the parent publication. All 57 parent-artifact pins and 9,150 original source/core pins remain preserved. This verifies the attribution against saved ledgers; it is not a second independent price-execution simulator.

- [All stocks, both costs and setups](stock_contributions.csv): individual counts, PF, net, ordinary-open contribution and sample flags.
- [All trade contributions](trade_contributions.csv): dates, exits, net contributions, opposite-case reasons and resource state.
- [Entry-phase resources](entry_phase_trace.csv), [first divergences](first_divergence.csv), [trade partitions](trade_set_partitions.csv).
- [Daily gaps](daily_account_gap.csv), [yearly gaps](priority_gap_by_exit_year.csv), [independent audit](independent_verification.json).

Requested diagnostic complete. **Zero mandatory further runs** remain for this retired candidate. Four earlier roadmap items (3, 4, 6, 7) remain inactive/conditional. Product milestones: zero. Collection: **0/4 remaining, 0% by milestone count**, not historical-data cleanliness. Prospective observation remains inactive. No feature expansion, new strategy selection, orders or Git publication occurred.
