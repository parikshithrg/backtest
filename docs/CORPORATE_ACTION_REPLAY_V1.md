# Corporate-action replay v1 · 500 NSE stocks

**Decision. Keep the strategy at research status.** The candidate's marked account change improved in all four shared simulations. Its full-history closed contribution in units of risk remained slightly below the reference under central costs. Under heavy execution it was higher, but the 2025–26 candidate cohort was still negative. Conditional entitlements and blocked exits make the comparison provisional.

## Shared accounts · 1 January 2024 to 24 December 2026

Starting cash ₹100,000. Fee-inclusive entry cap ₹25,000, maximum four positions. ASC and DESC are alternative symbol priorities. Each row is a separate simulation. Base and final returns include end marks. Price-only replay shows the new fill path before adding gross receivables. No dividend became spendable.

|Book|Cost and order|Original return|Replay price-only|Receivable ₹|Conditional return|Original → conditional max drawdown|Closed count before → after|
|---|---|---:|---:|---:|---:|---:|---:|
|Candidate|Central ASC|8.10%|10.97%|7,779.20|18.75%|20.32 → 15.24%|136 → 136|
|Candidate|Central DESC|24.66%|24.66%|1,466.35|26.12%|13.67 → 13.50%|138 → 138|
|Candidate|Heavy ASC|5.46%|8.39%|7,910.95|16.30%|18.31 → 16.79%|137 → 137|
|Candidate|Heavy DESC|24.57%|24.57%|1,847.95|26.41%|13.39 → 13.22%|141 → 141|
|Reference|Central ASC|−25.72%|−31.37%|7,654.10|−23.71%|36.45 → 29.80%|213 → 191|
|Reference|Central DESC|−5.89%|−5.89%|3,834.65|−2.06%|28.14 → 26.06%|228 → 228|
|Reference|Heavy ASC|−22.68%|−22.68%|1,417.10|−21.26%|28.27 → 27.50%|208 → 208|
|Reference|Heavy DESC|1.94%|1.94%|3,666.45|5.61%|26.12 → 24.21%|229 → 229|

Candidate closed P&L including associated claims changed from ₹8,125.02 to ₹18,777.62, ₹22,537.08 to ₹24,003.43, ₹5,523.89 to ₹16,365.56 and ₹22,607.48 to ₹24,455.43 in row order. ASC retains one open position and DESC four. Central ASC excludes uncertain NESTLEIND dividend terms. Marked returns include conditional gross claims and omit future exit costs on open positions.

### Why the account changed
Only ASTERDM, BALRAMCHIN and BIOCON fills changed in the two candidate ASC cases. DESC candidate fills matched exactly. In heavy ASC, shifting the ASTERDM stop from ₹497 to ₹379 and target from ₹575.50 to ₹457.50 moved the sale from 23 to 25 April 2024. The price-based loss increased from ₹6,041 to ₹6,883.62, leaving a ₹1,337.62 economic loss after the provisional ₹5,546 distribution. The account skipped a ₹1,356.13 BALRAMCHIN loss and added a ₹2,417.21 BIOCON gain. Net execution effect +₹2,930.72 before distributions. This path sensitivity precludes choosing a preferred alphabetical ordering using these results.

## Independent stock histories · observed coverage from 2000 to 24 December 2026

These totals sum separate episodes. They are not portfolio returns. R divides each trade's net economic contribution by its original risk. Unfinished trades do not count as zero outcomes.

|Book|Cost|Original ₹|Prior fixed-fill estimate ₹|Replay incl. claims ₹|Closed count|Original → conditional R|
|---|---|---:|---:|---:|---:|---:|
|Candidate|Central|146,247.75|171,377.36|169,082.62|1,158 → 1,156|122.35 → 140.98|
|Candidate|Heavy|95,123.31|121,137.79|118,912.55|1,160 → 1,158|79.05 → 98.44|
|Reference|Central|114,207.68|169,622.09|168,918.03|3,154 → 3,148|99.09 → 144.08|
|Reference|Heavy|−6,588.12|49,806.76|49,386.76|3,134 → 3,128|−3.04 → 42.94|

The conditional candidate has 42 central and 43 heavy pending records. Reference has 124 and 126. Differences include foregone entries after a blocked exit. For 2025–26 entries only, candidate closed R changed from +10.14 to +9.01 central and −1.17 to −2.29 heavy. Full accounts remain unresolved.

## Seven work items
1. Entitlements use the position held immediately before ex-date orders as a proxy. Entry on that date is ineligible. No confirmed settlement history is inferred. Duplicate notices, percentages without an evidenced historical basis, combined bonus and cash dates and ambiguous terms remain flagged. 723 nominal accrual records and 29 unpriced records across repeated scenarios.
2. The cash journal releases verified amounts once on the first observed session on or after the supplied payment date. No matched payment and eligibility proof was supplied by the saved files. All simulated dividends remained separate gross receivables. No tax, spending or compounding credit assumed.
3. As a sensitivity, lower both standing brackets by the explicit special component, rounded upward to ₹0.05. Ordinary payouts do not change orders. No adjustment to signals or entry parameters. This is a researcher-defined economic treatment. Actual historical order amendments and announcement timing are unverified. The final rerun recognizes ITC's ₹2 component within ₹8.50 once.
4. Separate bonus units from available units. Without evidenced tradability, block a full-position sale rather than sell uncredited units or fabricate a release date. This affects 14 independent paths across AIIL, GICRE, TATAELXSI, TCS and WIPRO. Further execution in that position is unresolved. Two TCS dividend matches on 17 July 2018 after prior blocks remain excluded. No shared-account bonus exit was blocked.
5. Reconcile 33 split/bonus overlaps with recorded quantities. Screen for merger, demerger and rights events and quarantine unsupported claims. No such classified event occurred inside a retained holding period. No subscriptions, successor valuations or synthetic sales were introduced. Existing episode boundaries remain in force. The 267 archived boundary claims are provided separately. No-event records and current symbol mappings do not establish complete action histories.
6. Replayed the native daily candidate NONPOSITIVE_RS and SECTOR200_LEADER reference using frozen admissions, 20/50 crossover, original sector rules, next open, 5% stop, 10% target, bearish exit, stop-first handling, cost assumptions and shared funding calendar. Controls matched archived execution fills and independent trade net outcomes, plus all shared trades and daily marks. No January extension, optimization, intraday runs, live orders or dashboard replacement.
7. Separate verification recomputed share movement, nominal amounts, trade P&L, cash and marked account identities, including 11,856 daily marks and 6,000 stock-case rows. This is an independent reconciliation, not a second exchange simulator. All 13 focused fixtures and 1,270 existing tests passed. Remaining limitations include unconfirmed ownership, payment dates, bonus liquidity, historic terms, source gaps, retrospective constituents and reused historical observations. No confirmed total-return or prospective edge claim.

## Files and reproduction
Read comparison.csv for closed outcomes and portfolio.csv for marked accounts. stocks.csv includes original and conditional profit factors, counts and unpriced cases across all symbols. Blank PF is undefined and INF indicates gains without losses. trades.csv pairs closed entries by date. Its conditional_net is execution P&L before the separate receivable field. Missing exits remain blank. claims.csv and exceptions.csv disclose event handling. risk.csv covers independent R. equity.csv shows shared daily cash and receivables. Original audit inputs are events.csv, stock_cases.csv, summary.csv, boundaries.csv and inputs.csv.

Use Python 3.14 on Linux. Copy the code and CSV inputs into a fresh directory beside the restored project environment. The scripts resolve ~/Documents/Backtests. Use the supplied generated kernels, or rebuild from the original frozen files with python3 derive.py. Run python3 -m unittest test_accounting, python3 replay.py control, python3 replay.py conditional, then python3 reconcile.py. Use normal Python with assertions enabled. The two simulation directories must be absent before launching a new run. Reconciliation regenerates derived tables. No original files are overwritten. The saved research implementation is separate from the default execution engine.
