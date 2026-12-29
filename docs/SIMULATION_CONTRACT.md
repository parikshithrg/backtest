# Daily execution contract v1

Established 23 November 2026, before implementing the execution engine. Scope: one long-only cash-equity instrument, daily exchange bars, INR, whole shares. This is a research specification, not a claim of executable historical liquidity or an approved strategy. No parameters or budgets are inherited from the website or mentorship.

## Time and information

Use dated exchange sessions in Asia/Kolkata, including verified special sessions. A signal calculated from a completed session's close becomes an order for the next actual session's open. It cannot fill at its signal close. Indicators need their full declared warm-up; unavailable indicators produce no signal. A missing expected session or invalid bar stops the run; it is not a holiday, a forward-filled price or a convenient skipped signal.

Inputs include bars, predeclared orders and availability times, instrument tick size, a dated exchange calendar, cost/slippage configuration and cash-release schedule. A final-session signal remains unfilled. Future price changes must not affect earlier decisions. Date-only corporate information is usable before an open only if known on an earlier date; use the separate corporate-action contract.

## Orders and priority

Only next-open entry and exit market orders, protective stop-market sells and resting take-profit limit sells are supported initially. Entry instructions contain a fixed requested whole quantity and optional stop/target levels known before execution. No shorts, leverage, pyramiding or partial fills. One position at a time. Reject unsupported orders explicitly.

At each session: apply verified corporate events; release due cash/claims; process existing-position opening gaps, then any scheduled exit, then eligible entries, then intraday brackets; finally mark to close. Cancel other sell instructions when a position is closed. No re-entry on a session with an exit. A repeated entry while invested is ignored with a recorded reason. A zero-volume bar cannot fill. A run with missing required execution prices fails rather than deleting the observation.

An entry is cancelled before filling if its opening quote is at or outside its predeclared bracket, or if its adverse execution price would be at or outside that bracket. This uses opening information, never the future high/low. Entries are day orders for that next session only; failed entries do not carry forward silently. Stop/target instructions become active after entry, including on its entry day.

## Fills, gaps and ambiguous bars

Market buy = opening quote plus configured adverse slippage; market sell = opening quote minus slippage. Round buys up and market sells down to the instrument's tick. Stop triggers compare unmodified quotes, then apply sell slippage. A long stop opening gap fills at open minus slippage when open <= stop; otherwise an intraday stop fills at stop minus slippage when low <= stop. No fill at an unavailable stop price through an opening gap.

A resting sell target triggers when open or high >= target. Conservatively fill at the target, with no favourable gap improvement and no negative slippage below its limit; any liquidity uncertainty is separate. Bracket levels must be tick-valid and positive, stop < entry < target. Sell slippage must leave a positive execution price.

If both levels are touched after entry and the opening quote did not resolve the order, OHLC cannot establish the path. Flag the trade as ambiguous. Produce both complete stop-first and target-first account scenarios, including their later cash/position consequences. Stop-first is the primary conservative convention, not a claim about the true path. Never average the two fills. Entry-day extremes are usable only because entry is at the open; intraday entries are unsupported.

Daily bars do not establish bid/ask spreads, queue priority or order capacity. Each historical study needs a declared participation cap and volume-unit verification; missing volume or required liquidity inputs blocks admission. Zero-slippage fixtures test arithmetic only. Limit-touch fills are assumptions requiring separate sensitivity or finer data before execution claims.

## Capital and costs

Use Decimal arithmetic. Requested quantity must be a positive integer. Reject the entire entry if buy notional plus its estimated fees exceeds spendable cash. Never resize it opportunistically. Risk-based sizing, if added, must be separately specified; it is not implemented by these fixtures. Record estimated versus charged fees and fail on an unexpected cash deficit. No borrowing to pay costs.

Maintain economic cash and spendable cash separately. An executed sale increases economic cash immediately, but its proceeds are spendable only under an explicit effective-dated release schedule. Absent that schedule, historical entry admission fails. Fixture T+0 releases are artificial. No assumptions about current settlement rules are projected backwards. Dividend receivables and undelivered securities cannot fund orders. Costs are deducted at fills; taxes/custody fees outside this model must be disclosed or implemented before claiming all-in returns.

Fees are a supplied, versioned function of dated fills with rounding rules; preserve every charge component. Historical brokerage/tax schedules require primary evidence and effective dates before any real-data run. Fixture fees are synthetic flat amounts, not Zerodha rates. Adverse slippage is already embedded in fill prices: do not deduct it twice. Hold identical fixed fills when checking that added fees cannot improve net P&L. No interest on idle cash in v1.

## Accounting and dataset boundary

Every fill records order, signal date, session, side, quote, execution price, quantity, fee, reason and ambiguity branch. Cash ledger records its opening balance and every debit/credit and release date. Complete trade gross P&L = quantity × (sell fill - buy fill); net P&L subtracts both fees. Entry cost basis includes buy fees. Keep open-trade costs visible.

Mark equity at each completed close: economic cash + executable-position market value + separately marked entitlement claims. Mark-to-market equity includes open positions and charges. For plain fixtures, equity = cash + quantity × close. Missing required marks fails; no invented child-security prices. Historical bonus/dividend/demerger/rights replay is subject to CORPORATE_ACTION_ACCOUNTING.md, including pre-ex eligibility and verified delivery/payment dates. Unimplemented rights calls or fractional entitlements block the affected run.

Do not liquidate at the final close by default. Show open quantity, mark, cash and unrealised P&L. Closed-trade profit factor excludes open trades, but equity/drawdown include them. Zero closed losses gives undefined/infinite PF with counts, not evidence of an edge. A forced-liquidation variant must be registered in advance with explicit execution assumptions and reported separately.

The 2017-07-10 Reliance low conflict remains unresolved. A low-dependent historical run needs authoritative resolution or both predeclared source scenarios, including downstream decisions. No deletion or performance-based source choice. The series is not yet admitted for strategy studies.

## Manual acceptance evidence

The subsequent synthetic event extension is specified in EVENT_REPLAY_CONTRACT.md and verified in EVENT_REPLAY_VALIDATION.md. It adds separate dividend income, pending bonus inventory and receipt/delivery events. When entry/exit quantities differ after a bonus, price-only gross uses exit notional minus original entry notional. The original no-event reference cases retain their prior results. Historical mode remains prohibited.

`data/fixtures/execution_known_answers.json` contains artificial bars, externally specified orders and manually calculated expected fills/trades/cash ledgers. All prices are tick-valid at INR0.01. Its two ambiguous cases represent separate paths of the same candle. Each expected fill's cash movement is listed; final equity includes residual shares.

`tests/test_execution_known_answers.py` independently reconciles that reference arithmetic and checks case coverage. It does not execute bars. The subsequently implemented minimal engine is checked separately in `tests/test_execution_engine.py`; see EXECUTION_ENGINE_VALIDATION.md. Its supported subset requires paired brackets or neither, uses lexical order IDs to break simultaneous-order ties after exit priority, and accepts synthetic studies only. Actual corporate events, effective-dated historical charges and release schedules remain admission work. Multi-event integration checks are required before historical research.
