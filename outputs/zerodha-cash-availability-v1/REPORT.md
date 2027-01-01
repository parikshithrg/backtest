# Zerodha-guided cash availability: unchanged sector-trend setups

**The 5/10-stock-session delays were operational stress assumptions, not Zerodha settlement rules.** They should not have served as the realistic funding baseline. The old runs and their stress-contract retirement result remain intact. This separately registered correction uses the same broker-guided funding rules for CENTRAL and HEAVY. The unchanged candidate is positive in all corrected cost/priority cases, materially changing the earlier realistic-deployability assessment; it is still not a validated stock-wise edge.

## Verified broker rules and model implementation

| Sale type | Broker-guided reuse implemented |
| --- | --- |
| Settled demat holdings, before 7 October 2024 | 80% of gross sale value less full sale fee immediately; remainder next settlement day |
| Settled demat holdings, from 7 October 2024 | Full net proceeds immediately |
| T1 / unsettled purchase holdings | No immediate sale-credit reuse; defer to next settlement after sale |
| Same-day round trip | Recover entry outlay after net losses/charges immediately; defer positive net trading profit |
| Settlement-holiday sale | Conservatively defer full net sale proceeds to next settlement day |

Sources: [Zerodha effective-date and T1 rules](https://support.zerodha.com/category/trading-and-markets/margins/margin-leverage-and-product-and-order-types/articles/sell-holdings-credit), [T1/BTST and holiday restrictions](https://support.zerodha.com/category/trading-and-markets/general-kite/kite-holdings/articles/t1-holdings-proceeds), [intraday principal versus profit](https://support.zerodha.com/category/trading-and-markets/margins/margin-leverage-and-product-and-order-types/articles/upfront-margin-requirements). This is trading buying power; withdrawal availability is different.

The common calendar uses [NCL T+1 working-day rules](https://www.nseclearing.in/introduction), annual settlement calendars [2024](https://nsearchives.nseindia.com/content/circulars/CMPT59922.pdf), [2025](https://nsearchives.nseindia.com/content/circulars/CMPT65916.pdf), [2026](https://nsearchives.nseindia.com/content/circulars/CMPT71904.pdf), the [September 2024 amendment](https://nsearchives.nseindia.com/content/circulars/CMPT63955.pdf), [September 2025 amendment](https://nsearchives.nseindia.com/content/circulars/CMPT70039.pdf), and preserved documented trading closures. It excludes weekends. It no longer depends on whether an individual stock happens to have a subsequent bar.

**Execution limits:** this is broker-guided, not a reproduction of historical broker statements or all monthly settlement-number/payout timestamps. Entry stock is treated as unsettled through its modeled settlement day. Deferred cash becomes spendable at the next modeled opening on/after its due date; actual payout timing and EPI processing latency are not independently certified. All opening exits precede opening entries; later intraday sales cannot fund earlier opens. Settlement-holiday reuse is conservative. Historical short delivery/auction and bonus-unit demat delays remain unresolved original execution assumptions; no strategy exit was delayed or changed to conceal those limits.

## Frozen strategy and explicit capital cases

Both setups, all 500 current-universe stocks, 1 January 2024 flat account through 24 December 2026 (partial), same pre-2024 warmup and exact saved pre-entry eligibility. Stock20/50 SMA cross; sector above200SMA; stock20return above sector20return; candidate adds nonpositive sector20 RS versus Nifty. Next observed open; 5% stop,10% target,bearish-cross exit,STOP_FIRST,NATIVE. No selection, parameter search, borrowing, mid-study resets, data repairs or feature expansion.

The requested ₹1 lakh / ₹25,000 / four-stock case was already the existing capital contract. We retain it and add an explicit fee-inclusive allocation case:

| Case | Cash | Entry cap | Slots | Sizing |
| --- | --- | --- | --- | --- |
| NOTIONAL_25K | ₹1,00,000 | ₹25,000 purchase value; charges extra | Maximum4 | Existing prior-close whole-share sizing, including original opening-gap cap |
| ALL_IN_25K | ₹1,00,000 | ₹25,000 including entry charges | Maximum4 | Same prior-close quantity upper bound; reduce whole shares only if required by fee-inclusive cap; retain original gap-cap rejection |

Four positions are possible, not compulsory. Signals, losses, fees, gaps and unavailable buying power can leave fewer. It is an entry-allocation cap, not continual rebalancing of winners or a ban on market-value growth above ₹25,000. The main NOTIONAL comparison changes funding only; the additional ALL_IN case explicitly changes the entry budget interpretation. CENTRAL retains0.10% adverse slippage; HEAVY0.25%; same verified current Zerodha/NSE fee tariff as before, applied as a historical scenario. Legacy scenario credit_delay fields are preserved as provenance but ignored by this adapter.

## Actual account results

Amounts in rupees; closed net includes fees and slippage. Account change additionally includes ordinary open marks after entry fees, with no future exit fee. No pooled PF is used for stock selection.


### NOTIONAL_25K

| Setup | Cost | Priority | Closed n | Closed net₹ | Account change₹ | Max DD% | Open / locked | Max slots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NONPOSITIVE_RS | CENTRAL | ASC | 136 | +8,116.68 | +8,087.58 | 20.36 | 1 / 0 | 4 |
| NONPOSITIVE_RS | CENTRAL | DESC | 138 | +22,751.33 | +24,871.08 | 13.71 | 4 / 0 | 4 |
| NONPOSITIVE_RS | HEAVY | ASC | 137 | +5,640.05 | +5,576.95 | 18.31 | 1 / 0 | 4 |
| NONPOSITIVE_RS | HEAVY | DESC | 141 | +22,661.73 | +24,645.28 | 13.39 | 4 / 0 | 4 |
| SECTOR200_LEADER | CENTRAL | ASC | 212 | -20,182.83 | -20,731.74 | 33.09 | 2 / 0 | 4 |
| SECTOR200_LEADER | CENTRAL | DESC | 228 | -5,604.10 | -5,856.97 | 28.17 | 3 / 0 | 4 |
| SECTOR200_LEADER | HEAVY | ASC | 199 | -19,540.23 | -20,155.89 | 25.95 | 2 / 0 | 4 |
| SECTOR200_LEADER | HEAVY | DESC | 229 | +2,204.69 | +1,854.87 | 26.20 | 3 / 0 | 4 |

### ALL_IN_25K

| Setup | Cost | Priority | Closed n | Closed net₹ | Account change₹ | Max DD% | Open / locked | Max slots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NONPOSITIVE_RS | CENTRAL | ASC | 136 | +8,125.02 | +8,095.92 | 20.32 | 1 / 0 | 4 |
| NONPOSITIVE_RS | CENTRAL | DESC | 138 | +22,537.08 | +24,656.83 | 13.67 | 4 / 0 | 4 |
| NONPOSITIVE_RS | HEAVY | ASC | 137 | +5,523.89 | +5,460.79 | 18.31 | 1 / 0 | 4 |
| NONPOSITIVE_RS | HEAVY | DESC | 141 | +22,607.48 | +24,565.79 | 13.39 | 4 / 0 | 4 |
| SECTOR200_LEADER | CENTRAL | ASC | 213 | -25,170.09 | -25,719.00 | 36.45 | 2 / 0 | 4 |
| SECTOR200_LEADER | CENTRAL | DESC | 228 | -5,640.90 | -5,893.77 | 28.14 | 3 / 0 | 4 |
| SECTOR200_LEADER | HEAVY | ASC | 208 | -22,065.91 | -22,681.57 | 28.27 | 2 / 0 | 4 |
| SECTOR200_LEADER | HEAVY | DESC | 229 | +2,289.09 | +1,939.27 | 26.12 | 3 / 0 | 4 |

## Change versus the preserved stress-funding results

Same strategy, universe, capital, entry sizing and fees; only credit availability changed. This is a model correction, not new OOS.

| Setup | Cost | Order | Old closed net | Corrected closed net | Old account change | Corrected account change |
| --- | --- | --- | --- | --- | --- | --- |
| NONPOSITIVE_RS | CENTRAL | ASC | +4,047.72 | +8,116.68 | +4,179.46 | +8,087.58 |
| NONPOSITIVE_RS | CENTRAL | DESC | +37,747.63 | +22,751.33 | +38,217.06 | +24,871.08 |
| NONPOSITIVE_RS | HEAVY | ASC | -3,712.13 | +5,640.05 | -3,775.23 | +5,576.95 |
| NONPOSITIVE_RS | HEAVY | DESC | +13,785.61 | +22,661.73 | +13,722.51 | +24,645.28 |
| SECTOR200_LEADER | CENTRAL | ASC | -51,644.05 | -20,182.83 | -51,483.21 | -20,731.74 |
| SECTOR200_LEADER | CENTRAL | DESC | -32,565.04 | -5,604.10 | -32,634.63 | -5,856.97 |
| SECTOR200_LEADER | HEAVY | ASC | -15,290.34 | -19,540.23 | -14,367.92 | -20,155.89 |
| SECTOR200_LEADER | HEAVY | DESC | -880.20 | +2,204.69 | -1,458.84 | +1,854.87 |

## Stock-wise results under both costs and priorities

The complete [wide comparison](stock_comparison_wide.csv) contains all500stocks × bothsetups × bothallocationcases, with separate PF, closed count, net and ending-position flags for allfour cost/priority combinations. The [long table](stock_results.csv) has8,000rows and source flags. [Yearly stock results](stock_year_results.csv) contain24,000rows. No-trade cells are not zero expectancy; INF means no recorded closed losses, not strong statistical evidence.


### Candidate NOTIONAL_25K — descriptive examples

31stocks have positive closed net in allfour corrected cost/priority cases; **every individual stock/case has at most five closes**. This is an inspected-history description, not an admission list. Examples below are sorted by minimum net across the four cells; all500 names remain in the CSV. Each cell is **PF / closes / net₹**.

| Stock | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| GLAND | 13.99 / 3 / +4,415.30 | 13.99 / 3 / +4,415.30 | 11.60 / 3 / +4,351.50 | 11.60 / 3 / +4,351.50 |
| WHIRLPOOL | INF / 2 / +2,606.26 | INF / 2 / +2,606.26 | INF / 2 / +2,537.69 | INF / 2 / +2,537.69 |
| MOTILALOFS | INF / 1 / +2,422.70 | INF / 1 / +2,422.70 | INF / 1 / +2,426.60 | INF / 1 / +2,426.60 |
| BBOX | INF / 1 / +2,417.71 | INF / 1 / +2,417.71 | INF / 1 / +2,422.40 | INF / 1 / +2,422.40 |
| SUNPHARMA | INF / 1 / +2,412.21 | INF / 1 / +2,412.21 | INF / 1 / +2,415.96 | INF / 1 / +2,415.96 |
| ZENSARTECH | INF / 1 / +2,408.91 | INF / 1 / +2,408.91 | INF / 1 / +2,411.01 | INF / 1 / +2,411.01 |
| SYNGENE | INF / 1 / +2,404.71 | INF / 2 / +4,791.94 | INF / 2 / +4,798.44 | INF / 2 / +4,798.44 |
| UNIONBANK | INF / 1 / +2,401.73 | INF / 1 / +2,401.73 | INF / 1 / +2,401.71 | INF / 1 / +2,401.71 |
| HINDALCO | INF / 1 / +2,390.93 | INF / 1 / +2,390.93 | INF / 1 / +2,394.63 | INF / 1 / +2,394.63 |
| CIEINDIA | INF / 1 / +2,386.74 | INF / 1 / +2,386.74 | INF / 1 / +2,389.73 | INF / 1 / +2,389.73 |

### Candidate ALL_IN_25K — descriptive examples

31stocks have positive closed net in allfour corrected cost/priority cases; **every individual stock/case has at most five closes**. This is an inspected-history description, not an admission list. Examples below are sorted by minimum net across the four cells; all500 names remain in the CSV. Each cell is **PF / closes / net₹**.

| Stock | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| GLAND | 13.99 / 3 / +4,415.30 | 13.99 / 3 / +4,415.30 | 11.60 / 3 / +4,351.50 | 11.60 / 3 / +4,351.50 |
| WHIRLPOOL | INF / 2 / +2,606.26 | INF / 2 / +2,606.26 | INF / 2 / +2,537.69 | INF / 2 / +2,537.69 |
| BBOX | INF / 1 / +2,417.71 | INF / 1 / +2,417.71 | INF / 1 / +2,422.40 | INF / 1 / +2,422.40 |
| SUNPHARMA | INF / 1 / +2,412.21 | INF / 1 / +2,412.21 | INF / 1 / +2,415.96 | INF / 1 / +2,415.96 |
| ZENSARTECH | INF / 1 / +2,408.91 | INF / 1 / +2,408.91 | INF / 1 / +2,411.01 | INF / 1 / +2,411.01 |
| SYNGENE | INF / 1 / +2,404.71 | INF / 2 / +4,791.94 | INF / 2 / +4,798.44 | INF / 2 / +4,798.44 |
| UNIONBANK | INF / 1 / +2,401.73 | INF / 1 / +2,401.73 | INF / 1 / +2,401.71 | INF / 1 / +2,401.71 |
| HINDALCO | INF / 1 / +2,390.93 | INF / 1 / +2,390.93 | INF / 1 / +2,394.63 | INF / 1 / +2,394.63 |
| CIEINDIA | INF / 1 / +2,386.74 | INF / 1 / +2,386.74 | INF / 1 / +2,389.73 | INF / 1 / +2,389.73 |
| OIL | INF / 1 / +2,377.99 | INF / 1 / +2,377.99 | INF / 1 / +2,382.49 | INF / 1 / +2,382.49 |

### Adverse stock examples — fee-inclusive candidate

Largest negative minimum net across the same four cells, with no omission of adverse outcomes. All samples remain small.

| Stock | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| ASTERDM | 0.00 / 1 / -5,975.20 | — / 0 / +0.00 | 0.00 / 1 / -6,041.00 | — / 0 / +0.00 |
| GMDCLTD | 0.00 / 1 / -1,333.93 | 0.00 / 1 / -1,333.93 | 0.00 / 1 / -1,372.98 | 0.00 / 2 / -2,735.51 |
| ZYDUSLIFE | 0.00 / 1 / -1,339.15 | 0.00 / 2 / -1,931.30 | 0.00 / 2 / -2,733.88 | 0.00 / 2 / -2,733.88 |
| RKFORGE | 0.00 / 2 / -2,645.59 | 0.00 / 2 / -2,645.59 | 0.00 / 2 / -2,720.29 | 0.00 / 2 / -2,720.29 |
| GRANULES | 0.00 / 2 / -2,638.34 | 0.00 / 2 / -2,638.34 | 0.00 / 2 / -2,710.74 | 0.00 / 1 / -1,352.21 |
| LAURUSLABS | 0.00 / 1 / -1,287.53 | 0.00 / 2 / -2,582.55 | 1.77 / 2 / +1,020.67 | 0.00 / 2 / -2,658.62 |
| PRESTIGE | 0.00 / 1 / -1,308.51 | 0.00 / 2 / -2,589.48 | 0.00 / 1 / -1,344.91 | 0.00 / 1 / -1,344.91 |
| TATAELXSI | 0.00 / 1 / -1,219.99 | 0.00 / 1 / -1,219.99 | 0.00 / 2 / -2,586.78 | 0.00 / 1 / -1,254.19 |
| ACUTAAS | 0.00 / 2 / -2,510.12 | 0.00 / 2 / -2,510.12 | 0.00 / 2 / -2,579.72 | 0.00 / 2 / -2,579.72 |
| RADICO | 0.00 / 1 / -1,282.31 | 0.00 / 2 / -2,528.39 | — / 0 / +0.00 | — / 0 / +0.00 |

## Candidate yearly closed results — fee-inclusive case

Each cell is closed count / net₹ by exit year. Full portfolio year-to-year equity carries forward separately in [portfolio_years.csv](portfolio_years.csv); 2026 is partial.

| Year | Central ASC | Central DESC | Heavy ASC | Heavy DESC |
| --- | --- | --- | --- | --- |
| 2024 | 60 / +12,072.66 | 60 / +17,689.81 | 60 / +13,500.48 | 61 / +17,507.97 |
| 2025 | 40 / -2,681.08 | 39 / -1,417.88 | 41 / -5,887.76 | 39 / -1,459.75 |
| 2026 | 36 / -1,266.56 | 39 / +6,265.15 | 36 / -2,088.83 | 41 / +6,559.26 |

## Decision and remaining limitations

Both budget interpretations pass the unchanged administrative comparison criteria under the corrected funding model: **CONTINUE_TO_FUTURE_PROTOCOL_DESIGN_ONLY**. This supersedes interpreting the old cash-stress failure as a realistic-broker rejection. The old stress run and its own RETIRE_SETUP_CANDIDATE result remain valid records under that old contract. We have not chosen DESC retrospectively. Corrected candidate account changes still differ substantially between orders, so allocation sensitivity remains.

This is not a stock-wise edge claim: samples are1–5closes, historical outcomes have been repeatedly inspected, no freshOOS was created, and 31positive names are not a trade recommendation. Current-universe survivorship, price adjustment/corporate action, source/publication and distribution reviews persist. All16accounts have0known source-boundary locks and0stale final active marks;40ordinaryopenrecords across alternative accounts are explicitly marked, not forced closed. Their future exit fees and outcomes remain unknown.

No new product feature, live/paper activation or automatic new experiment is authorized. Requested reruns are complete (0remaining). Four original research roadmap items remain conditional; prospective observation remains inactive. Product0remaining; collection0/4remaining =0%by milestonecount, not a clean-history percentage.

## Validation and reproducibility

34focused tests passed (16newcashfixtures and18inheritedfee/2024regressions). The new fixtures cover: effective-date80/100% switch, BTST, intraday principal/profit, bank holidays, amendments, unknown-calendar rejection, four affordable allocations, no later-intraday funding of an earlier open, fee reclassification and AST proof that only cash-policy/optional budget transforms differ from the preserved adapter. Independent audit checked all500originalsources,7,348exactparentadmissionflags,2,890causalentries and entry-phase funding,5,740fees,2,850sale-credit/trade accounts,11,856dailycash/unit/markstates,8,000stockPF/count/netrows and24,000stockyears. All9,240manifestpins remain preserved. The independent cash replay does not constitute a second independent execution simulator or authenticate all historical economic inputs.

[Analysis plan](analysis_plan.json) · [Source register](sources/source_register.json) · [Calendar](settlement_calendar.json) · [Trade ledger](closed_trade_ledger.csv) · [Sale-credit ledger](sale_credit_ledger.csv) · [Ordinary opens](ending_positions.csv) · [Audit](independent_verification.json)
