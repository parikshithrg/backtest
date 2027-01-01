# Step 1: common-coverage evidence matrix

**Recommendation: continue research on the existing nonpositive-sector-RS setup without historical-PF stock admission, compared with the simpler sector 200/stock-leadership setup.** It is the only candidate here with positive closed net results in both cost cases over the full history and 2024–2026. This is a bounded choice of the next question, not an edge certification or permission to trade.

**Important recent weakness:** NONPOSITIVE_RS HEAVY entries from 2025–2026, excluding 2024, have 183 closed trades, −0.00639 mean net R and−₹1,904.77 closed net P&L. Full-history economics survive removal of 2024, but recent performance still depends materially on that year. Full accounts also remain incomplete.

## 1. What was consolidated

No economic engine was rerun. This report reads the original actual execution ledgers, source admissions, financial-path hashes and pending outcomes from three frozen releases. All existing rules, raw sources, original results and the website are unchanged. The prior stock-selection screen is summarized separately; it is not inserted into any of these four books.

| Book | Only relevant admission distinction |
|---|---|
| LEADER_REFERENCE | Leadership reference, no sector200 gate |
| SECTOR200_LEADER | Sector200 + stock leadership |
| POSITIVE_RS | Sector200 + leadership + positive RS |
| NONPOSITIVE_RS | Sector200 + leadership + nonpositive RS |

LEADER_REFERENCE retains stock 20 outperformance versus its sector and the same known sector 200/stock 20 endpoint coverage. It omits only the sector-above 200 gate. It is not a pure stock crossover. SECTOR200_LEADER adds sector>200 SMA. The last two add opposite signs of exact same-endpoint 20-observation sector RS versus Nifty; equality belongs to nonpositive, unknown is rejected. No Nifty SMA200 condition is used.

All books retain stock 20/50 bullish crosses, next observed open, ₹25,000 entry budget, ₹1 lakh independent episode cash,5% stop,10% target, bearish-cross exit and STOP_FIRST. CENTRAL is 0.10% slippage/5-observation cash release; HEAVY 0.25%/10. HEAVY changes both friction and funding delay. Current verified charges are a historical scenario, not actual historical broker bills.

## 2. Common coverage and comparison denominator

- Same 500 symbols, exact stock profile/source hashes, engine configuration and episode windows across the four books and both costs.
- 16,555 raw crossover records share identical source/order clocks.9,947 have the known sector 200 and same-episode stock/sector endpoints needed for comparison, plus exact Nifty endpoints for RS. No known sector crossover lacks the RS data in this snapshot.
- These span 329 stocks and 4,195 common known-crossover stock-year slots. Each book/cost uses that same denominator, including covered nonleader and zero-fill years. The domain is determined by common information availability, not whether a candidate won or traded.
- All original filled entries lie inside this common set. No saved trade was dropped, retimed or forced closed to manufacture common coverage. These remain actual separately resimulated source books with their original cash/occupancy paths.
- All 500 stocks and all 27 years remain in the dense output.171 names have no common known crossover:135 short-sector-history,20 unmapped,3 unsupported, and 13 otherwise-conditional names with no qualifying common-data crossover. These 13 are not silently called coverage-ready.

**Meaning of R/slot:** total closed net R divided by the same 4,195 known-crossover stock-years. R is P&L divided by initial modeled risk of that trade. It is an opportunity-normalized descriptive contribution, not annual return, capital-at-risk exposure or a portfolio profit factor. A stock-year with at least one known crossover can still be a partial-year/source window. No complete-year availability is implied.

Selection of a historical common-data domain is a retrospective research scope, not proof that current constituents, sector mapping, all source versions or backcast indices were known in real time. Those limitations remain.

## 3. Full-history evidence under both costs

| Book | Case | Closed | Mean netR/trade | NetR/common slot | Closed net₹ | Open / claims |
|---|---|---|---|---|---|---|
| LEADER_REFERENCE | CENTRAL | 4824 | 0.022 | 0.0257 | 121,238.34 | 23 / 128 |
| LEADER_REFERENCE | HEAVY | 4811 | -0.016 | -0.0179 | -96,919.86 | 23 / 132 |
| SECTOR200_LEADER | CENTRAL | 3154 | 0.031 | 0.0236 | 114,207.68 | 17 / 102 |
| SECTOR200_LEADER | HEAVY | 3134 | -0.001 | -0.0007 | -6,588.12 | 17 / 104 |
| POSITIVE_RS | CENTRAL | 1996 | -0.012 | -0.0055 | -32,040.07 | 7 / 72 |
| POSITIVE_RS | HEAVY | 1974 | -0.042 | -0.0196 | -101,711.43 | 7 / 73 |
| NONPOSITIVE_RS | CENTRAL | 1158 | 0.106 | 0.0292 | 146,247.75 | 10 / 30 |
| NONPOSITIVE_RS | HEAVY | 1160 | 0.068 | 0.0188 | 95,123.31 | 10 / 31 |

**Closed net rupees are sums across independent stock/episode accounts, not the profit of one₹1 lakh portfolio.** Claims are not assigned favorable exit values. Open positions and economic boundaries remain outside completed-trade P&L; positive closed sums do not certify full-account profitability.

The sector 200 gate slightly reduces central-cost total closed R per common slot while improving the higher-cost comparison. It does not produce positive HEAVY net economics by itself. The positive-RS gate makes both observed closed means negative. Nonpositive RS retains more favorable closed economics with fewer trades, but lower turnover and episode/stock concentration still require study.

## 4. Incremental paired effects on the same slots

| Candidate versus reference | Case | Δ netR/common slot | Stocks better / worse / equal |
|---|---|---|---|
| SECTOR200_LEADER vs LEADER_REFERENCE | CENTRAL | -0.0021 | 167 / 139 / 23 |
| SECTOR200_LEADER vs LEADER_REFERENCE | HEAVY | 0.0171 | 171 / 136 / 22 |
| POSITIVE_RS vs SECTOR200_LEADER | CENTRAL | -0.0292 | 125 / 151 / 53 |
| POSITIVE_RS vs SECTOR200_LEADER | HEAVY | -0.0188 | 134 / 141 / 54 |
| NONPOSITIVE_RS vs SECTOR200_LEADER | CENTRAL | 0.0055 | 158 / 138 / 33 |
| NONPOSITIVE_RS vs SECTOR200_LEADER | HEAVY | 0.0196 | 161 / 136 / 32 |

These are differences between the source actual accounts, not a counterfactual statement that removing a specific losing trade caused the result. The 329 covered-stock denominator includes zeros. Stock changes are heterogeneous:NONPOSITIVE_RS improves 161 names but worsens 136 under HEAVY versus SECTOR200_LEADER, with 32 unchanged. A positive aggregate difference does not prove a universal per-stock improvement.

## 5. Later results and 2024 dependence

| Book | Case | 2024–2026 closed | Mean netR | Closed net₹ | Open / claims |
|---|---|---|---|---|---|
| LEADER_REFERENCE | CENTRAL | 1565 | -0.094 | -178,352.42 | 23 / 0 |
| LEADER_REFERENCE | HEAVY | 1557 | -0.136 | -254,150.71 | 23 / 0 |
| SECTOR200_LEADER | CENTRAL | 989 | -0.050 | -61,656.90 | 17 / 0 |
| SECTOR200_LEADER | HEAVY | 983 | -0.086 | -102,117.88 | 17 / 0 |
| POSITIVE_RS | CENTRAL | 666 | -0.139 | -111,257.49 | 7 / 0 |
| POSITIVE_RS | HEAVY | 663 | -0.167 | -132,503.33 | 7 / 0 |
| NONPOSITIVE_RS | CENTRAL | 323 | 0.133 | 49,600.59 | 10 / 0 |
| NONPOSITIVE_RS | HEAVY | 320 | 0.082 | 30,385.45 | 10 / 0 |

All 2026 observations end 24 December; entry-year cohort outcomes are right-censored. The ten nonpositive recent open positions are retained; the lack of recent known claims is not a point-in-time source qualification.

| Without 2024 entries, full history | Case | Remaining closed | Mean netR | Closed net₹ |
|---|---|---|---|---|
| LEADER_REFERENCE | CENTRAL | 4385 | 0.019 | 90,908.01 |
| LEADER_REFERENCE | HEAVY | 4387 | -0.019 | -107,747.62 |
| SECTOR200_LEADER | CENTRAL | 2758 | 0.021 | 61,555.75 |
| SECTOR200_LEADER | HEAVY | 2751 | -0.009 | -35,290.85 |
| POSITIVE_RS | CENTRAL | 1740 | -0.019 | -46,079.34 |
| POSITIVE_RS | HEAVY | 1728 | -0.045 | -98,123.94 |
| NONPOSITIVE_RS | CENTRAL | 1018 | 0.088 | 107,635.09 |
| NONPOSITIVE_RS | HEAVY | 1023 | 0.051 | 62,833.09 |

NONPOSITIVE_RS remains positive after each of the 27 fixed full-history entry-year omissions under both costs. This includes sparse/no-trade years and is not 27 independent confirmations. Its minimum remaining HEAVY closed net across omissions is₹49,127.75. These are fixed-ledger sensitivity calculations, not new simulations with that calendar year absent.

| 2025–2026 only, excluding 2024 | Case | Closed | Mean netR | Closed net₹ |
|---|---|---|---|---|
| LEADER_REFERENCE | CENTRAL | 1126 | -0.15168 | -208,682.75 |
| LEADER_REFERENCE | HEAVY | 1133 | -0.19311 | -264,978.47 |
| SECTOR200_LEADER | CENTRAL | 593 | -0.15557 | -114,308.83 |
| SECTOR200_LEADER | HEAVY | 600 | -0.17856 | -130,820.61 |
| POSITIVE_RS | CENTRAL | 410 | -0.24975 | -125,296.76 |
| POSITIVE_RS | HEAVY | 417 | -0.25412 | -128,915.84 |
| NONPOSITIVE_RS | CENTRAL | 183 | 0.05542 | 10,987.93 |
| NONPOSITIVE_RS | HEAVY | 183 | -0.00639 | -1,904.77 |

**Do not confuse three scopes:** the unselected full setup without 2024 retains₹62,833.09 HEAVY closed net; its 2025–2026 cohort loses₹1,904.77; the previous annual PF-selected screen without 2024 lost₹1,907.52. The screens and periods are different. The failed PF-selection layer does not automatically invalidate the entire setup, and the full setup’s positive history does not rescue that screen.

## 6. Annual nonpositive results - every year retained

| Entry year | Central closed / meanR | Heavy closed / meanR | Central closed₹ | Heavy closed₹ |
|---|---|---|---|---|
| 2000 | 0 / — | 0 / — | 0.00 | 0.00 |
| 2001 | 0 / — | 0 / — | 0.00 | 0.00 |
| 2002 | 0 / — | 0 / — | 0.00 | 0.00 |
| 2003 | 1 / -1.076 | 1 / -1.106 | -1,337.05 | -1,373.96 |
| 2004 | 0 / — | 0 / — | 0.00 | 0.00 |
| 2005 | 3 / 0.218 | 3 / 0.188 | 725.02 | 612.92 |
| 2006 | 11 / -0.229 | 11 / -0.274 | -3,061.11 | -3,681.42 |
| 2007 | 34 / 0.123 | 37 / 0.060 | 4,765.29 | 2,240.06 |
| 2008 | 2 / -1.059 | 2 / -1.087 | -2,551.24 | -2,623.25 |
| 2009 | 11 / 0.973 | 10 / 1.161 | 13,134.50 | 14,257.62 |
| 2010 | 41 / 0.497 | 38 / 0.471 | 24,995.81 | 21,896.53 |
| 2011 | 11 / -0.526 | 11 / -0.552 | -7,085.07 | -7,396.44 |
| 2012 | 10 / -0.188 | 10 / -0.215 | -2,463.88 | -2,854.13 |
| 2013 | 14 / -0.362 | 14 / -0.394 | -6,199.26 | -6,753.21 |
| 2014 | 52 / 0.059 | 53 / 0.090 | 3,647.68 | 5,914.60 |
| 2015 | 53 / -0.160 | 54 / -0.209 | -10,494.77 | -13,941.80 |
| 2016 | 22 / -0.068 | 23 / -0.134 | -2,011.84 | -3,989.96 |
| 2017 | 59 / 0.511 | 59 / 0.404 | 36,534.37 | 28,902.83 |
| 2018 | 68 / -0.196 | 67 / -0.208 | -15,905.77 | -16,792.25 |
| 2019 | 42 / -0.072 | 44 / -0.029 | -3,948.93 | -1,798.85 |
| 2020 | 77 / 0.297 | 77 / 0.278 | 27,080.69 | 25,341.04 |
| 2021 | 123 / 0.274 | 122 / 0.310 | 40,797.74 | 45,995.56 |
| 2022 | 75 / -0.392 | 75 / -0.484 | -34,622.96 | -43,026.67 |
| 2023 | 126 / 0.221 | 129 / 0.145 | 34,647.94 | 23,808.64 |
| 2024 | 140 / 0.234 | 137 / 0.200 | 38,612.66 | 32,290.22 |
| 2025 | 98 / -0.037 | 99 / -0.054 | -3,960.11 | -5,830.83 |
| 2026 | 85 / 0.162 | 84 / 0.050 | 14,948.04 | 3,926.06 |

2022 and 2025 are retained losing cohorts. Partial 2026 is not a complete mature test season. Full annual tables for all four books, both costs, including zero years, are in yearly_evidence.csv; stock/year tables contain 108,000 rows.

## 7. Stock-wise comparisons, not retrospective stock admission

The following 12 names are fixed by highest minimum CENTRAL/HEAVY nonpositive closed-trade count, then symbol, not highest PF. Each cell shows CENTRAL PF(n) → HEAVY PF(n). No-loss cells would mean no observed closed loss, not infinite reliable edge. These are descriptive historical samples.

| Stock | Leadership reference | Sector200 leader | PositiveRS | NonpositiveRS | Nonpos Hlatest PF/n | Nonpos Hclaims |
|---|---|---|---|---|---|---|
| ASIANPAINT | 1.61 (26) → 1.54 (25) | 0.75 (16) → 0.73 (15) | 0.92 (4) → 0.94 (3) | 0.71 (12) → 0.68 (12) | 0.00 / 1 | 1 |
| BALRAMCHIN | 0.95 (19) → 0.61 (21) | 0.87 (17) → 0.57 (18) | 0.46 (5) → 0.00 (6) | 1.10 (12) → 1.06 (12) | 1.75 / 2 | 0 |
| EIDPARRY | 0.60 (23) → 0.55 (22) | 0.41 (19) → 0.36 (18) | 0.21 (6) → 0.21 (6) | 0.82 (13) → 0.69 (12) | No losses / 1 | 0 |
| NESTLEIND | 1.21 (28) → 1.15 (28) | 1.52 (20) → 1.45 (20) | 1.58 (8) → 1.50 (8) | 1.49 (12) → 1.43 (12) | 0.00 / 3 | 2 |
| IPCALAB | 1.02 (30) → 0.94 (29) | 0.87 (19) → 0.70 (19) | 0.61 (8) → 0.59 (8) | 1.11 (11) → 0.81 (11) | No losses / 1 | 0 |
| RELIANCE | 1.07 (41) → 1.06 (43) | 0.92 (26) → 0.93 (28) | 1.00 (15) → 0.96 (15) | 0.81 (11) → 0.90 (13) | 1.80 / 2 | 0 |
| DIVISLAB | 1.73 (29) → 1.53 (30) | 1.90 (16) → 1.75 (16) | 3.52 (6) → 3.42 (6) | 1.31 (10) → 1.19 (10) | 1.97 / 2 | 0 |
| GLENMARK | 1.03 (35) → 0.87 (35) | 1.46 (23) → 1.17 (23) | 1.13 (13) → 1.10 (13) | 2.08 (10) → 1.28 (10) | 11.82 / 3 | 1 |
| TECHM | 0.92 (33) → 0.85 (31) | 0.62 (20) → 0.60 (20) | 0.78 (10) → 0.76 (10) | 0.47 (10) → 0.45 (10) | — / 0 | 0 |
| UBL | 0.73 (29) → 0.74 (28) | 1.13 (19) → 1.21 (18) | 1.26 (8) → 1.22 (8) | 1.05 (11) → 1.21 (10) | No losses / 1 | 1 |
| COLPAL | 0.86 (28) → 0.72 (27) | 1.41 (18) → 1.16 (17) | 1.81 (8) → 1.76 (8) | 1.09 (10) → 0.69 (9) | 0.00 / 1 | 2 |
| WOCKPHARMA | 1.05 (32) → 1.06 (34) | 1.33 (21) → 1.28 (21) | 1.31 (12) → 1.28 (12) | 1.35 (9) → 1.29 (9) | 5.14 / 4 | 0 |

Important examples:
- BALRAMCHIN:NONPOSITIVE_RS HEAVY PF1.06/12 closed, no known full-book claim; latest PF1.75/2 closed. The margin is narrow and the later sample tiny.
- DIVISLAB:HEAVY1.19/10, no known claim; latest 1.97/2. These counts do not establish a reliable individual edge.
- ASIANPAINT:the leadership reference is profitable while NONPOSITIVE_RS falls to PF0.68/12 and retains a claim. Filtering does not help every stock.
- IPCALAB:NONPOSITIVE_RS changes from PF1.11/11 CENTRAL to 0.81/11 HEAVY. Higher execution stress erases the observed central closed profit.
- NESTLEIND:full NONPOSITIVE_RS PF1.43/12 HEAVY coexists with two unresolved claims and three latest closed losses. Do not use full PF alone.
- RELIANCE:NONPOSITIVE_RS full HEAVY PF0.90/13 despite a favorable latest 2-trade slice. Selecting on the latest slice would be hindsight.

| Book | Closed-profitable both | Also no known full claims | Of those:≥10closed each | Of those:≥20each | Still open among no-claim group |
|---|---|---|---|---|---|
| LEADER_REFERENCE | 144 | 104 | 59 | 17 | 5 |
| SECTOR200_LEADER | 137 | 100 | 38 | 5 | 3 |
| POSITIVE_RS | 128 | 99 | 12 | 0 | 0 |
| NONPOSITIVE_RS | 134 | 121 | 2 | 0 | 4 |

These groups are retrospective descriptions using full-result account status, not information available before earlier entries. Do not exclude future-known claims from old admissions. For NONPOSITIVE_RS, only BALRAMCHIN and DIVISLAB combine both-cost closed profit, no full known claim and at least 10 closed trades in both cases; none have 20 in both. Four of the 121 both-profit/no-claim names remain open. All 500 names, losers, zero-opportunity names and exclusions are published.

## 8. Gross behavior and cost drag

| Book | Case | Mean grossR after modeled fills | Mean feeR | Mean netR |
|---|---|---|---|---|
| LEADER_REFERENCE | CENTRAL | 0.079 | 0.056 | 0.022 |
| LEADER_REFERENCE | HEAVY | 0.040 | 0.056 | -0.016 |
| SECTOR200_LEADER | CENTRAL | 0.088 | 0.056 | 0.031 |
| SECTOR200_LEADER | HEAVY | 0.055 | 0.056 | -0.001 |
| POSITIVE_RS | CENTRAL | 0.045 | 0.056 | -0.012 |
| POSITIVE_RS | HEAVY | 0.015 | 0.056 | -0.042 |
| NONPOSITIVE_RS | CENTRAL | 0.162 | 0.056 | 0.106 |
| NONPOSITIVE_RS | HEAVY | 0.124 | 0.056 | 0.068 |

Gross here already reflects the source modeled fill prices and their slippage. It is not a pre-slippage signal return. The broad reference and sector 200 leader lose their small observed gross margin to fees under HEAVY; the positive-RS group has particularly weak raw-after-fill economics. The nonpositive group retains a larger margin in this closed sample, but unresolved accounts, capacity, dividends and actual future execution remain outside an edge claim. CENTRALminus HEAVY is not isolated slippage because funding delay also differs.

## 9. Sector detail and concentration

| Sector | Nonpos C closed /meanR | Nonpos H closed /meanR | Nonpos Hclosed₹ | Hopen /claims |
|---|---|---|---|---|
| NIFTY AUTO | 105 / 0.222 | 109 / 0.263 | 33,124.81 | 4 / 4 |
| NIFTY CHEMICALS | 10 / 0.433 | 10 / 0.418 | 4,458.80 | 2 / 0 |
| NIFTY CONSUMER DURABLES | 64 / -0.013 | 66 / -0.058 | -3,482.11 | 0 / 5 |
| NIFTY FINANCIAL SERVICES | 358 / 0.173 | 360 / 0.129 | 57,947.02 | 0 / 6 |
| NIFTY FMCG | 163 / 0.040 | 160 / -0.022 | -4,834.05 | 0 / 7 |
| NIFTY HEALTHCARE INDEX | 229 / 0.062 | 231 / -0.002 | -728.30 | 3 / 2 |
| NIFTY IT | 86 / 0.167 | 86 / 0.185 | 19,136.93 | 1 / 2 |
| NIFTY MEDIA | 10 / 0.148 | 7 / 0.169 | 1,236.16 | 0 / 2 |
| NIFTY METAL | 33 / 0.010 | 30 / -0.059 | -2,265.90 | 0 / 1 |
| NIFTY OIL & GAS | 71 / 0.074 | 70 / 0.023 | 1,939.40 | 0 / 1 |
| NIFTY REALTY | 29 / -0.298 | 31 / -0.308 | -11,409.45 | 0 / 1 |

Do not now restrict the candidate to the profitable sectors. The sector table describes what happened; choosing only its winners would be another hypothesis. Media/Chemicals have especially small trade samples. Sector aggregates also contain correlated stock entries and independent account resets, not diversified shared-capital returns.

## 10. Verification and limitations

| Independent consolidation check | Count |
|---|---|
| source_pins_preserved | 8846 |
| raw_signal_comparisons | 16555 |
| common_known_crossovers | 9947 |
| common_stock_year_slots | 4195 |
| common_stocks | 329 |
| source_episode_windows | 59176 |
| actual_native_buy_admissions | 22997 |
| actual_native_trade_accounts | 22211 |
| exact_pending_outcomes | 786 |
| stock_rows | 4000 |
| dense_stock_year_rows | 108000 |
| overall_rows | 8 |
| period_rows | 32 |
| year_rows | 216 |
| omission_rows | 216 |
| paired_stock_effects | 3000 |
| paired_overall_effects | 6 |
| sector_rows | 144 |
| paired_year_effects | 162 |

Ten known-answer aggregation/denominator/PF/pending/replay fixtures PASS. Independent reading of the source accounts reconciles 22,211 native closed trades, actual buy clocks, pending outcomes, individual PF,108,000 stock/year rows, all annual omissions and paired effects.29,592 unchanged sector 200 reference episode financial-path hashes across the two RS source releases support baseline identity. All 8,846 source/result/code pins remain unchanged. This is a read-only consolidation audit, not another economic engine or proof of statistical significance.

A first script attempt had an unclosed parenthesis and did not execute; the source and log are preserved. The syntax fix did not alter the frozen comparison design, economic source or strategy. No statistical trials were selected from alternative report attempts.

Retained limits:current constituent survivorship/current industry mapping rather than historical membership; sector backcasts/publication uncertainty; provider adjustment/identity/corporate-action/calendar continuity; omitted dividends/non-cash claims; observed rather than certified complete trading calendar; current fee scenario; independent episode cash; correlated outcomes and incomplete accounts. Existing alternate_LOW source rows remain separately available and are not silently mixed into native results. All history was viewed before this consolidation; no fresh OOS or calibrated per-stock probability is claimed.

## 11. Recommendation and next action

**NONPOSITIVE_RS deserves the next research step, conditionally.** It retains positive closed economics in both cases, has favorable 2024–2026 closed behavior relative to the other candidates, and remains positive under every single full-history year omission. The positive-RS candidate should not be advanced on these results; the sector 200/no-RS book remains the essential simpler comparator. The leadership-only reference is a context/control, not a newly discovered winning system.

The strongest unresolved questions are whether the nonpositive advantage survives complete account economics and shared capital, and whether its weak 2025–2026 higher-cost behavior improves or deteriorates on genuinely new observations. Fullstock PF, sparse later positives and retrospective sector winners are not admission rules.

**Next:Step 2 only - freeze the candidate and comparator experiment contract, with current rules intact.** Include the recent weakness, unresolved claims and declared current-cost scenario. Then follow the existing plan’s economic attribution and shared-capital steps if still justified. No new setup, exit optimization, classifier or live/paper activation is authorized by this report.

**Progress:**Step 1 of 8 complete; 7 proposed research steps remain, conditional on subsequent decisions. Product 0 remaining; originalcollection 0/4 remaining(0%by milestone count, not historical-data cleanliness). The existing prospective reservation remains INACTIVE and is not counted as a second additional project.

## Files

- stock_comparison_compact.csv:all 500 names with four books, both costs, individualPF/counts, contributions and flags.
- stock_wise_evidence.csv:4,000long-form stock/book/cost rows with common denominator, full coverage flags and account status.
- stock_year_evidence.csv:108,000stock/book/cost/year rows;common-slot indicator prevents unknown coverage from being presented as a zero-return year.
- overall_evidence.csv, period_evidence.csv, yearly_evidence.csv, sector_evidence.csv:matched summaries.
- paired_stock_effects.csv, paired_filter_effects.csv, paired_year_effects.csv:incremental differences on common slots.
- common_crossover_coverage.csv, known_crossover_opportunities.csv, common_slots.csv, stock_coverage.csv:auditable information domain.
- actual_source_trade_ledger.csv, pending_entries.csv, all_LOW_source_rows.csv:source outcomes without resimulation.
- all_year_omissions.csv, recent_without2024.csv, stock_sample_summary.csv:scope and small-sample diagnostics.
- analysis_plan.json, preservation_pins.json, execution_manifest.json, independent_verification.json, decision.json, input_capsule, receipt.json:design and provenance.

Sources:outputs/sector-index-sma200-v1;outputs/sector-positive-rs-backtest-v1;outputs/sector-nonpositive-rs-backtest-v1. PreviousPFselection:outputs/stock-selection-repeatability-v1. Plan:docs/EDGE_RESEARCH_PLAN.md.
