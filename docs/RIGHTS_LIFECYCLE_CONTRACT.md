# Synthetic rights lifecycle contract

Declared before implementation, 25 November 2026. Scope: a separate immutable, single-issue accounting component for rights entitlement, full exercise, staged calls, expiry and fully paid conversion. This component is not yet connected to execution.run. It does not admit historical Reliance data or claim actual broker charges, settlement, allotment or tax treatment.

Subsequent bridge: RIGHTS_EXECUTION_CONTRACT.md adds single-issue synthetic integration and supersedes only the initial standalone status. The original lifecycle assumptions and references remain intact.

## Assets and commitment

An external synthetic previous-close/T+0 snapshot supplies eligible parent holdings. Eligibility is fixed at the ex-date. Whole entitlements only. Parent, rights entitlement and partly paid security have distinct symbols. Rights credit, partly paid delivery and fully paid conversion have explicit dates; no date is inferred from a market quote or the last cash payment.

The original parent holdings remain in this isolated component. Parent trading and rights/partly-paid sales are unsupported. Subscription is an explicitly dated all-or-nothing decision known before its execution date, with guaranteed synthetic one-for-one allotment per exercised entitlement. It requires credited rights and must occur no later than the application deadline. Applications that may be rejected, refunded or scaled back require another model.

Subscription debits the initial payment and reserves cash for **all remaining subscription capital**, using the full issue price disclosed before the ex-date. Reserving cash reduces spendable cash, not economic cash or equity. Each call later debits economic cash and releases the matching reserve. No borrowing, future deposit, automatic partial exercise or silent default is permitted. If full funding is unavailable, exercise fails without changing the input state.

Call notices enter the state only when explicitly announced at or after their known date. Payment requires an already announced call, known before its due date, and executes exactly on that date. Missing a due call stops later operations/close valuation rather than assuming forfeiture, a refund or free conversion. Call amounts may be announced after subscription; reserving the original full issue commitment does not require knowing future call timing. Duplicate calls/payments and cumulative amounts above the disclosed issue price fail.

Fully paid conversion requires all cash paid, no outstanding reserve, delivered partly paid shares and a separately known conversion/delivery notice. It transfers the subscribed quantity and paid subscription cost to the parent; it does not create cash or realised profit. Unknown conversion/delivery remains pending. Fractional rights, purchased rights, renunciation/sale, multiple exercise applications, penalties/forfeiture and taxes/fees are outside this initial component.

## Marks and expiry

Rights marks value the entitlement. Partly paid marks represent the security/allotment claim **net of remaining calls**. Never substitute the fully paid parent price or subtract remaining calls twice. Pending allotments remain explicitly pending even when economically marked. Marks require the matching symbol, source, basis and date; future/missing/stale required marks fail. Reference marks never authorise trading. The default stale allowance is zero calendar days.

Unexercised rights expire via an explicit end-of-deadline-session operation (or the first later dated operation). Expiry removes only the rights, not parent holdings or cash. A close valuation at or after the deadline rejects still-unexpired rights until expiry is recorded. Subscription on the deadline is permitted before that close; expiry cannot then be reversed by a same-date application.

Equity = cash + parent value + unexercised rights value + partly paid/allotment-claim value. Reserved cash is already part of cash, so it is not deducted again. Cost basis is recorded for reconciliation, not used as a market mark or a tax calculation.

## Manual references established first

The synthetic fixture starts after buying10 parent shares at120 with fee1 from capital2000: cash799, original parent basis1201, marked equity1999. Rights1:5 give2 entitlements. Full subscription60 per new share is paid20 initially and20 in each of two later calls. Ex-parent mark110 and rights mark50 conserve economic value. These are invented prices, not Reliance's issue terms.

| Stage | Cash | Reserved | Spendable | Assets besides cash | Equity |
|---|---:|---:|---:|---|---:|
| Ex-date |799|0|799|Parent1100 + rights100|1999|
| Subscribe2, initial payment40 |759|80|679|Parent1100 + partly-paid140|1999|
| First call40 |719|40|679|Parent1100 + partly-paid180|1999|
| Final call40 |679|0|679|Parent1100 + fully-paid-value claim220|1999|
| Explicit conversion/delivery |679|0|679|Parent12×110=1320|1999|
| Unexercised rights lapse, separate path |799|0|799|Parent1100|1899|

Fixed references in data/fixtures/rights_lifecycle_known_answers.json cover staged exercise, lapse, unknown partly-paid delivery and insufficient full funding. Tests must also cover no eligibility, fractions, future/same-day knowledge, missing notices, duplicate/missed calls, unknown conversion, wrong/future/stale marks, earlier-input immutability and double-counting of reserved cash. There is no strategy selection or optimisation in these checks.
