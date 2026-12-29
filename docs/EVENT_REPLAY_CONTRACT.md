# Synthetic corporate-action replay contract

Declared before integration, 23 November 2026. Extends the daily execution contract for synthetic dividends and same-instrument bonuses only. Historical mode remains prohibited.

Later extension: DEMERGER_REPLAY_CONTRACT.md adds passive child holdings/valuation and separately recorded parent disposals. Its demerger-specific rules supersede the initial demerger rejection below; the original dividend/bonus references remain unchanged.

## Explicit initial scope

The caller must select `synthetic_previous_close_t0`: eligibility is the parent quantity held at the preceding completed close, with synthetic T+0 share delivery. This is not a claim about historical settlement or actual record-date ownership. Events require ISO dates in the supplied chronological calendar, distinct IDs, a parent matching the instrument and terms known before the ex-session. Future payment/delivery dates in these artificial examples are assumed specified in that initial notice. Later notice amendments and real broker settlement are not modelled.

At each open: take one pre-event eligible snapshot; accrue all that session's entitlements from that snapshot; release claims with explicitly specified dates reached by that open; release due sale cash; process orders. An ex-day buy gets no entitlement. Cash payment and bonus delivery may occur on the first supplied session on or after their explicit release date. Unknown dates remain pending through the dataset end. Neither an issuer payment schedule nor a listing date is automatically converted to a release date.

A dividend becomes a receivable first, then economic and spendable cash on release. Selling the parent after the ex-date does not cancel that receivable. The entitlement is attributed to the position that earned it, even if paid while another position is held. Gross nominal dividends are used in synthetic examples; withholding and other investor taxes are not implemented.

A bonus creates pending shares valued at the current parent mark. Those shares cannot be sold before delivery. Once delivered, a full-position exit includes all delivered shares, preserving original purchase notional and entry fee. No fabricated cash profit is created by doubling units when the price halves. Partial sales while bonus delivery is pending, fractional bonuses and bonus adjustments to active brackets are unsupported and fail explicitly. Orders are not silently resized. Demergers and rights are also rejected by this integration until their price, cost-basis and execution paths are implemented.

## Accounting and reporting

Execution cash remains the authoritative cash balance, including separately tracked unsettled sale proceeds. The entitlement ledger carries zero cash outside the temporary release operation and owns only parent holdings/claims. Each released cash claim is credited exactly once to execution cash, preventing two cash ledgers from counting it twice.

Snapshot equity = economic execution cash + tradable parent value + pending bonus value + dividend receivables. `units` means tradable shares; `pending_units` and `cash_receivables` are separate. `unrealised_net` is marked share value less original purchase notional and entry fee; `position_distribution_income` separately reports gross dividends earned by the open position. Do not label their sum purely unrealised trading P&L.

Closed trade `gross` remains price-only gross P&L, calculated from exit notional minus original entry notional; quantities may differ after a bonus. `distributions` is the gross dividend entitlement earned while held. `net` = price-only gross + distributions - entry fee - exit fee. Unpaid dividends remain separately visible receivables rather than spendable cash. This is synthetic economic P&L, not an all-in after-tax historical return.

Event records preserve accrual/release stages and eligible/tradable/pending quantities. Dividend cash movements reference their claim IDs. Final unreleased entitlements remain marked and displayed; they are not silently removed or liquidated.

## Fixed manual references

`data/fixtures/event_execution_known_answers.json` was established before integration. Capital2000, buy10 at100, fee1 per fill, zero slippage; all dates/prices/actions are artificial. Five dated sessions correspond to6–10 January2020 without asserting a historical exchange calendar.

| Case | Manual final outcome |
|---|---|
| Dividend2/share, ex-price98, payment before exit | Price P&L−20, dividend20, fees2; cash/equity1998 |
| Sell on ex-date before payment | Cash1978 plus receivable20 before payment; final cash1998 |
| Same dividend paid while a second two-share trade is open | First net−2, second net−2; final cash1996; second trade earns no old dividend |
| Bonus1:1, ex-price50, delivery before full20-share exit | Price P&L0, fees2; final cash1998 |
| Bonus1:1 with unknown delivery | Cash999, tradable10, pending10, marked equity1999 |
| Buy on ex-date at98 | Cash1019, ten shares980, no dividend entitlement; equity1999 |

Additional tests must cover incomplete release dates, same-day zero eligibility, earlier parent sale, same-session release/order priority, multiple dividends, future-data mutation, separate sale settlement, unsupported operations and unchanged existing execution references. No Reliance history is consumed in these implementation checks.
