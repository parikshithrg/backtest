# Frozen first baseline contract — 20 December 2026

User confirmed SMA20/50, one share per entry and INR100000modeled initial cash. No strategy is run in this admission audit. The latest user request authorizes a narrow conditional research admission decision; it does not request live trading, blanket historical admission or strategy execution in this step.

Use only the frozen RELIANCE2007-01-02..2019-12-31 source window. Initial state flat. At each source-observed open, signals receive only immutable completed forward-unit-CLOSE observations through the previous source session. Use fixed built-in code, no arbitrary callbacks. Buy only on previousfast<=previousslow and currentfast>currentslow; exit only on previousfast>=previousslow and currentfast<currentslow. Equality alone does not trade. Need51completed observations to compare two50-bar averages. No initial already-above entry; no parameter search or performance-selected scope.

Entry requests are one whole share, day-only, no resize/retry until another true bullish cross. Ignore entries while owned or exit intent pending. A bearish cross while economically owned creates sticky whole-position exit intent; retry at each later modeled open until fully sold. A later bullish cross does not cancel that exit. Pending purchase/bonus delivery, spendable cash and prior-volume caps remain binding. No same-session re-entry or intraday exit; no brackets, shorts, leverage, partial exits or pyramiding.

Apply both source-bound bonuses using the declared conditional economic-ownership/credit model, before ex-date orders. Preserve raw executable prices and marks. All LIGHT/CENTRAL/HEAVY scenarios run and are reported together; no scenario selector, best-result pick or optimization API. Unknownfee reserves/slippage/tick/credit/source-calendar/availability assumptions remain hypotheses. Cash dividends excluded; report modeled net price/share-value outcomes, not actual investor total returns or fully verified historical net returns.

Mark open economic units at the last raw CLOSE; do not force liquidation. Keep unsettled cash/stock/bonus claims visible beyond horizon with no invented date. A final-close cross has no next observed execution bar and is not executed. Cash earns no interest.

Issue admission only after independent source and guard audits, synthetic known-answer tests, code/input integrity, full scenario binding and receipt validation pass. Strict historical reconstruction stays REVIEW. Narrow runtime must identify origin as conditional actual history, never relabel marketdata synthetic, and reject absent/mismatched receipts, altered data/code/contract or omitted scenarios. Legacy synthetic-only/global StudyRegistry guards remain unchanged.

The next explicit user request may run the fixed admitted baseline. This audit produces no RELIANCE SMA signals, orders, fills or performance.
