# Synthetic rights-to-execution bridge contract

Declared before integration, 25 November 2026. One synthetic rights issue per execution run, with the previous-close/T+0 eligibility policy explicitly selected. Historical mode remains prohibited. Other corporate-action replay cannot be combined with this first bridge.

## Single cash account

Execution owns economic cash and spendable cash. The rights component receives a funding view equal to current spendable cash plus its own reserved cash; unsettled sale proceeds are excluded. This view is not added to account equity. Each rights step exports only its cash and reserve changes:

`execution economic delta = rights cash delta`

`execution spendable delta = rights cash delta − rights reserve delta`.

All batch effects are checked against nonnegative available/economic cash before commitment. A failed lifecycle operation aborts the run with no result; immutable inputs remain unchanged. No partial subscription, future borrowing, silent lapse fallback or extra initial cash injection is allowed.

## Timing and supported scope

At the ex-open, fix eligibility and owning parent entry from the preceding close. Release due execution sale proceeds before funding that day's subscription/calls. Process already known notices, explicit rights credit, application, partly-paid delivery, due calls and evidenced conversion before ordinary orders. Date-only call notices first become usable after their known date; notices dated on a session may be registered at that close for later payment. An application decision must be known before its execution date. A subscription is never chosen based on future returns.

Unexercised rights expire after orders at the deadline close; when the deadline falls between supplied sessions, expiry is processed before the first later open. Missing delivery or conversion remains pending. All payment/application dates inside the study must be supplied sessions; no convenient date shifting. Unknown future call timing is not invented.

The entitled parent position must remain continuously held until rights lapse or full conversion. Active brackets and parent exits during an unresolved rights lifecycle fail explicitly; this initial bridge does not implement retained rights after parent disposal. Ex-day parent purchases receive no entitlement. A fully resolved old issue must not change a later parent trade's quantity or cost.

## Inventory, marks and cost

Only explicit fully paid conversion increases parent quantity. Rights and partly paid marks are separate dated observations with the same missing/future/stale checks as the lifecycle component. Account equity includes their values but excludes the component's cash and parent value, which execution already owns.

Subscription and call cash paid by the owning position are separately recorded as `subscription_cost`. Completed trade price-only gross = exit notional − original purchase notional − paid subscription capital. Net adds any supported distributions and subtracts entry/exit fees. Open-position marked P&L likewise includes rights/partly-paid assets and deducts paid subscription capital. Converting shares cannot create free profit or duplicate their value. This is synthetic accounting, without actual taxes/charges or a historical execution claim.

## Predeclared integrated references

Capital2000; buy10parent at120, fee1/fill, no slippage. Ex-parent110, rights1:5, full issue60 paid20+20+20. These invented terms are not Reliance's issue.

| Path | Manual result |
|---|---|
| Subscribe, pay both calls, convert, sell12parent at110 | Total subscription120; final cash1998; price gross0, net−2 |
| Predeclared lapse, then sell10parent | Rights value100 expires; final cash1898; gross−100, net−102 |
| All calls paid, conversion notice absent | Parent stays10; cash679 + parent1100 + partly-paid220 =1999; no completed trade |
| Buy on ex-date, then sell10parent | No entitlement or subscription; final cash1998; net−2 |
| Capital1250, initial payment affordable but whole issue not funded | Buy leaves49; application40 cannot reserve the full120; run fails explicitly |

Fixed per-session expected arrays are saved in data/fixtures/rights_execution_known_answers.json before implementation. Additional checks cover existing settlement locks, original input immutability, reserve reconciliation, notice causality, unresolved exits, future-data mutation, scenario-wrapper reuse and unchanged earlier references.
