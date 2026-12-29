# Bounded execution integration policy v1 — 20 December 2026

Declared before results. Scope: RELIANCE2007–2019 reference inputs; one long-only stock; next-source-observed-open market entries/exits; whole shares; no shorts/leverage/pyramiding/partial exits, intraday exits or brackets. This step prepares conditional model inputs and synthetic tests; it does not admit a historical strategy run.

Freeze three joint stress scenarios, report all without selecting by profitability:

| ID | Residual unknown-charge reserve per fill | Adverse slippage per side | Cash /purchase-stock /bonus-unit credit delay |
|---|---:|---:|---:|
| LIGHT |0.25%of modeled fill notional|0.05%|3source-observed sessions|
| CENTRAL |0.50%|0.10%|5source-observed sessions|
| HEAVY |1.00%|0.25%|10source-observed sessions|

These reserves/delays are explicit hypotheses, not historical rates, confidence intervals, proven worst cases, or T+2 clearing-day mappings. CENTRAL is a named predeclared model, not an optimized or most-likely estimate. Strategy P&L need not be monotone when rejected trades/capital paths differ.

Known actual-delivery STT and applicable scoped zero brokerage are separately linked to reference terms. Missing brokerage or other components remain identified as unknown inside the residual reserve; they never become source-certified zero. The reserve is added even when brokerage is known zero. Model each component with per-fill HALF_UP cent rounding, explicitly not historical contract-note aggregation. No all-in historical cost certification.

Assume tick0.05 for model rounding; buy up/sell down after adverse proportional slippage. It is not a certified historical tick schedule. Do not subtract slippage again as a fee. Pre-open capacity proxy is0.1%of the previous observed session's TOTTRDQTY, assumed shares. Never use execution-day final volume to decide an opening fill. Refuse, rather than resize, an order exceeding this proxy. Prior-volume participation is not proof of opening liquidity/queue capacity.

Purchase stock and sale proceeds receive separate pending-credit records. Credits occur before the source-observed opening whose ordinal equals trade index plus scenario delay; beyond the frozen horizon they remain pending without an invented date. No same-session sale/re-entry, no sale of pending stock and no borrowing against pending sale cash.

For both documented1:1bonuses, model eligible units on trade-date economic ownership just before ex-date orders. This is a hypothetical eligibility convention, not legal/clearing/actual-holder proof. Record added eligible units as separate pending bonus lots credited after the scenario delay. Original and bonus lots retain independent credit ordinals; whole-position exits wait until all economic units are credited. Pending eligible units can be marked economically but cannot be sold or fund entries. Cash dividends remain excluded under the prior price/share-value profile.

Use raw OPEN/CLOSE for executable quotes/marks; forward analytical prices are signal inputs only. The known2017LOW conflict is retained and irrelevant to this declared next-open-only field scope; do not delete that date or claim OHLC resolved. Full exchange/clearing calendars and historical information remain uncertified. Use source-observed sessions only under this explicit conditional clock. Future actions cannot alter prior causal features.

All native inputs and rule evidence must bind to the previous seals. Freeze the complete scenario matrix, quote/credit/capacity mapping and event schedules before signals or profits. Synthetic ledger refuses historical origin; any future actual-data adapter requires the independent admission package and remains unavailable in this step.
