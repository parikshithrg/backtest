# Synthetic demerger replay contract

Declared before implementation, 23 November 2026. This extends synthetic dividend/bonus execution with demerger entitlements and passive child holdings. It does not admit Reliance historical studies.

## Entitlement and valuation

Use the same explicitly selected synthetic previous-close/T+0 eligibility policy. One pre-event parent snapshot determines each entitlement; ex-day purchases receive none. A child must be a different instrument. Whole entitlements only. Each child lot records the original parent entry order, event and source; delivery cannot turn a reference valuation into a fill.

Caller-supplied child marks require symbol, price, observation date, source and basis. For each close choose the latest observation on or before that session, never a future mark. The default stale allowance is zero calendar days; carrying an earlier observation requires an explicit nonnegative allowance and retains its true date/age. Missing or over-stale required marks fail. No zero-value fallback, parent-price residual or tax cost-allocation ratio is used as a child market price.

Pending and delivered child units are valued separately. A child can have a price reference while still undelivered. `official_reference` and `scenario_only` child marks remain flagged as non-executable. Even an `exchange_close` mark is a valuation observation, not an instruction or permission to sell. Child order execution is outside this extension.

## Parent exits and retained exposure

Selling the parent does not cancel the child entitlement or remove delivered child holdings. Later parent purchases must preserve earlier child assets and their original ownership attribution. Parent inventory updates affect only the parent symbol.

If the exiting position has child exposure, its disposal is recorded separately from fully closed strategy trades. It contains original purchase notional, parent proceeds, fees, dividend income and retained child lots. It has no completed strategy `net` or profit factor. Do not charge all original cost to the parent and call the child a free profit, or treat the parent-price drop as the whole economic loss. Allocated child cost basis, child disposal and final bundle P&L are not implemented here.

Account equity remains fully measurable when all required marks exist:

`economic cash + parent value + pending/delivered child values + dividend receivables`.

For an open parent position, marked-share P&L includes only children attributed to that position. Child exposure from an older disposed parent is reported separately; it must not inflate the new position's return. Retained child assets remain visible at the dataset boundary and are not forcibly liquidated.

Existing bracket handling across an entitled demerger is unsupported and fails explicitly, just as bonus bracket adjustment does. Rights, fractional entitlements, child corporate actions, child trading and historical cost/settlement rules remain unsupported. Date-only action terms and child release dates are explicitly synthetic, not inferred from the incomplete event registry.

## Predeclared manual paths

The fixture file `data/fixtures/demerger_execution_known_answers.json` is established before this implementation. Artificial capital2000, buy10parent at100, fee1/fill, no slippage; demerger1:1. The dates represent only the supplied synthetic calendar.

| Path | Manual outcome |
|---|---|
| Hold parent, child reference10 then observed11/12 | Ex-date equity1999; final parent900 + child120 + cash999 =2019 |
| Sell parent while child pending | Ex-date cash1898 + pending child100 =1998; final child120 gives equity2018; completed strategy trades0 |
| Sell parent after child delivery, then buy2parent | Final cash1717 + parent180 + old child100 =1997; child retains its old owner |
| Child delivery unknown, reference explicitly carried2days | Cash999 + parent900 + pending child100 =1999; child remains unsellable and stale age2 visible |
| Buy parent on ex-date | Cash1099 + parent900 =1999; no child entitlement or required child mark |

Tests must additionally cover multiple children, absent/future/stale marks, duplicate marks/events, parent exits preserving assets, no falsely completed trades, unsupported brackets/rights, unchanged previous fixtures and future-data mutation. These are implementation checks, not strategy evidence.
