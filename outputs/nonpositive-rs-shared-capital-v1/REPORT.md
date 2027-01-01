# Nonpositive sector RS versus sector-200 leadership: shared capital

**Decision: PAUSE — the unchanged shared model cannot provide a usable economic comparison on this long-history input configuration. Do not promote either setup.** All eight requested runs completed; all candidate accounts end with four unresolved data-boundary positions and all comparator accounts with three. This is a modeling/data-continuity blockage, not proof that the stocks were unsellable in the real market or that the RS idea has no edge.

## Contract and unchanged rules

Existing 500-stock universe; no top-ten or historical-PF selection. Comparator: stock 20/50 fresh bullish cross, actual mapped sector>SMA200, stock 20 return > sector 20 return at the same established endpoints. Candidate adds sector 20/Nifty growth ratio<=1, equality included and unknown blocked. Next observed open, 5% stop, 10% target, bearish-cross exit, STOP_FIRST, NATIVE. One ₹100,000 account, ₹25,000 entry notional, max 4 positions, no borrowing or capital/position resets. Full requested period 1 January 2000–24 December 2026. Both symbol priorities are sensitivities, not a choice of a winner.

CENTRAL: 0.10% adverse slippage/five retained-stock-observation cash credit. HEAVY: 0.25%/ten observations. Same verified current Zerodha/NSE tariff used by the prior sector-RS study, including same-day reclassification; not actual historical contract-note fees. HEAVY changes both fills and funding timing. The old shared routine was preserved; only its fee calls were adapted in an isolated offline copy. Eighteen fixtures include exact old-mode parity, fee/cash parity against the verified single-stock engine, derivation proof and the decision criteria. No product/API/UI/strategy expansion occurred.

## Actual account cases

**Closed net is not whole-account profit. Frozen marked values and drawdowns below are model reference diagnostics, not valid economic values or bounds on the unresolved positions.**

| Setup | Cost | Priority | Closed trades | Closed net₹ | Cash₹ | Locked slots | Locked reference mark₹ | Reference equity₹ | Recent closed trades |
|---|---|---|---|---|---|---|---|---|---|
| NONPOSITIVE_RS | CENTRAL | SYMBOL_ASC | 5 | -3,313.73 | 311.34 | 4 | 96,390.15 | 96,701.49 | 0 |
| NONPOSITIVE_RS | CENTRAL | SYMBOL_DESC | 5 | -3,313.73 | 311.34 | 4 | 96,390.15 | 96,701.49 | 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_ASC | 8 | -3,491.68 | 127.15 | 4 | 96,791.85 | 96,919.00 | 0 |
| NONPOSITIVE_RS | HEAVY | SYMBOL_DESC | 8 | -3,519.31 | 2,279.10 | 4 | 93,915.75 | 96,194.85 | 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_ASC | 10 | -19,665.20 | 5,956.54 | 3 | 75,610.75 | 81,567.29 | 0 |
| SECTOR200_LEADER | CENTRAL | SYMBOL_DESC | 13 | -22,749.22 | 2,724.47 | 3 | 75,710.85 | 78,435.32 | 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_ASC | 61 | -25,179.29 | 671.15 | 3 | 77,226.45 | 77,897.60 | 0 |
| SECTOR200_LEADER | HEAVY | SYMBOL_DESC | 78 | -13,746.75 | 12,469.61 | 3 | 74,769.95 | 87,239.56 | 2 |

The candidate’s later reference-equity change is zero because its slots are frozen, not because the strategy generated a reliable zero return. Most comparator later cases also cannot trade; only HEAVY/DESC has two 2024 closes (recent closed net −₹1,459.52). The larger comparator HEAVY trade counts do not mean costs improved the strategy: different early fills/funding changed which names occupied or froze slots.

## The actual blockage

The saved daily inputs are segmented at **MISSING_PUBLISHED_DAILY_RESEARCH_ROW** barriers. The unchanged shared policy freezes any held position at such a segment boundary, retains its last reference price, releases no cash and keeps the slot occupied. Later data do not reconnect that holding under this policy. These are model/data locks, not observed broker settlement claims or evidence of real-world selling restrictions. No hypothetical exit or recovered capital was inserted.

| Affected stock | Boundary date | Underlying saved reason |
|---|---|---|
| ASIANPAINT | 2012-09-08 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| BIOCON | 2015-02-28 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| BOSCHLTD | 2014-03-22 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| CANBK | 2005-06-04 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| HEROMOTOCO | 2005-06-04 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| ICICIBANK | 2005-06-04 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| IDBI | 2005-06-04 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| ITC | 2015-02-28 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| KOTAKBANK | 2005-11-26 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| SBIN | 2005-06-04 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| TATACONSUM | 2005-06-04 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |
| WIPRO | 2005-11-26 | MISSING_PUBLISHED_DAILY_RESEARCH_ROW |

Candidate CENTRAL ASC/DESC is fully frozen by 8 September 2012. HEAVY ASC is also fully frozen then; HEAVY DESC by 22 March 2014. Its last closed trade in every case is 20 August 2010. Therefore, these runs cannot test the candidate’s 2024–2026 shared-capital economics. The independent-stock studies reset cash between unsupported episodes, while this shared account does not. That distinction explains why independent trade counts and profits do not translate into this account.

## Clear continue / retire / pause criteria

| Gate frozen before outcomes | Observed result | Decision |
|---|---|---|
| No unresolved/stale account valuations in any of eight cases | FAIL: Candidate4locked each;comparator3locked each | PAUSE_UNPRICEABLE_NOT_DEPLOYABLE |
| Positive candidate full/recent economics under every cost/priority | NOT_ECONOMICALLY_DECIDABLE: Unresolved marks are not certified;closed candidate5/8trades only,zero recent | Do not promote;reference marked changes are diagnostic only |
| Positive recent incremental advantage and no worse drawdown in every pair | NOT_ECONOMICALLY_DECIDABLE: Locked positions invalidate economic marked-return/drawdown comparison | Do not select favorable priority or claim superiority |
| At least20recent closed trades and2active recentyears in each candidate case | FAIL: 0recent candidate trades in all4cases | No meaningful recent shared-capital evidence |

If accounts are priceable under the declared model, retire the candidate if any cost/priority case has nonpositive full-history or recent account change. If absolute profitability passes but the candidate fails to add positive recent account value or has worse full-history drawdown in any matched pair, retire the extra RS gate. If economics pass but fewer than 20 recent closes or fewer than 2 active recent years occur in any candidate case, pause as sample-limited; those counts are administrative research minima, not statistical proof. Continue only if every gate passes across both costs and both priorities, and only to design genuinely unseen observation. No paper/live activation is implied.

**Applied decision:** the valuation/continuity gate fails first. Retire this long-history test configuration as usable evidence for deployment. Keep the RS strategy hypothesis unresolved; do not claim it passed or definitively failed economically. Stop parameter searching on this run.

## Stock-wise evidence and limitations

- stock_results.csv contains all 500 stocks × 8 cases, individual PF, closed net P&L/count, source status/flags, open/locked quantities and rejections. A zero filled count is not evidence of zero expectancy.
- stock_period_results.csv splits each funded stock contribution before 2024 and during 2024–2026. stock_year_results.csv retains all 27 exit years. No pooled PF is used to select stocks.
- locked_positions.csv and ending_positions.csv list each remaining model position. portfolio_years.csv separates cash, active marks, locked marks, closed-trade net and reference account changes.
- Current membership/sector mapping, retrospectively adjusted signal prices, missing publication/calendar/action coverage, omitted distributions and delayed-credit/sellability/capacity assumptions remain. All historical periods were already inspected; this is not fresh OOS. A locked last mark is not a conservative economic value bound.

## Next decision

Do not keep adding filters, waive the barriers, delete locked holdings, or silently reset this account. If the user elects another bounded test, a **separately declared 2024-start, initially flat account** can answer a recent-start question using the same existing engine/rules, without inheriting 2005 locks. It must be labelled a new initial-condition diagnostic, preserve this failure and its complete trial family, and retain any new gaps/claims. It would not repair or validate this long-history run, nor become unseen evidence. This supplemental run was not executed here.

## Verification and progress

Independent audit PASS: {'actual_entry_permissions': 216, 'annual_portfolio_carry_checks': 216, 'boundary_reason_checks': 28, 'case_endings': 8, 'closed_trade_accounts': 188, 'credit_clock_checks': 188, 'paired_case_comparisons': 4, 'shared_daily_cash_inventory_marks': 53672, 'source_admission_flags': 33110, 'source_symbols': 500, 'stock_period_checks': 8000, 'stock_results': 4000, 'stock_year_rows': 108000, 'verified_fee_fills': 404}. All 9,098 source/core/prior-result pins preserved. Model-accounting checks do not certify economic valuations. No second independent execution engine claimed. Test logs and adapter_derivation.json retain the exact integration proof.

The requested contract and shared-capital test are complete with an explicit pause decision. In the earlier eight-step sequence, steps 1, 2 and 5 now have completed outputs; 5 conditional steps remain (3,4,6,7,8), and progression is paused rather than an obligation to perform five more studies. Product 0; original collection 0/4 remaining (0% by milestone count, not historical-data cleanliness). Prospective reservation remains INACTIVE.

Files: analysis_plan.json, manifest.json, portfolio_cases.csv, paired_comparisons.csv, decision_scorecard.csv, stock_results.csv, stock_period_results.csv, stock_year_results.csv, portfolio_years.csv, locked_positions.csv, execution_fills.csv, execution_rejections.csv, cases/*.json.gz, independent_verification.json and receipt.json.
