# Daily research → delivery backend integration

Completed 27 December 2026. All 500 stocks joined in four offline workers. Separate, explicitly selected dataset; the existing active raw-NSE dataset is unchanged. No price repairs, fitted adjustment factors or strategy tuning.

## Published coverage

| Measure | Count |
|---|---:|
| NSE prepared execution rows examined | 2,000,219 |
| Published Kite daily research rows examined | 1,899,275 |
| Exact-date usable intersections | 1,873,261 |
| Raw execution rows without a published research match | 126,958 |
| Research rows without a prepared execution match | 26,014 |
| Independent joined windows | 7,397 |
| Windows shorter than 52 observations, retained transparently | 2,145 |
| Ordinary stocks / excluded RR instruments | 497 / 3 |

[All-stock coverage](../../data/daily_delivery/versions/6b550b9d563e683e4e3d94f75cf9b6c1b22a664a646675e1a7a9d2e72e0f3b40/stock_coverage.csv); [primary stock results](primary_stock_results.csv); [independent verification](independent_verification.json).

## Price and window contract

Kite provider-adjusted **daily close** drives SMA features only. Existing raw NSE OHLCV drives order quantities, executed quotes, brackets, charges and marks. Recorded integer unit events still apply to held shares, with no second application to the adjusted research close. Source hashes, source task/row references and session are attached to every feature observation. No five-minute field enters this delivery study.

Exact-date intersection only. Indicators reset at either source episode/window boundary, an excluded/missing research session, or a research observation skipped by the raw series. Unsupported raw events and all prior flags remain. Short windows are published rather than selected for favorable returns; many produce no trade after warm-up. Independent runs use separate flat accounts per episode, not one continuous portfolio. Shared mode retains its conservative boundary capital/slot locks and observed settlement clock.

## Actual integration diagnostic

Unchanged 20/50 SMA crossover; ₹1,00,000 per independent episode; ₹25,000 entry budget; 5% stop; 10% target; no regime filter; CENTRAL charges/slippage and STOP_FIRST daily ambiguity. Four independent workers. This is a backend integration diagnostic, not a new optimized strategy or fresh out-of-sample trial. Alternate-low sensitivity outputs are preserved separately in the complete run and can cover fewer episodes; they are not a like-for-like full-history comparison. The following table uses only NATIVE.

**497 processed, 3 unsupported assets, zero worker errors.** Of the 497, 491 have at least one closed trade; 285 have fewer than 20. PF states: 488 finite, 6 no trades, 3 no losses (no finite PF inferred). No pooled PF headline or retrospective winning-stock selection.

Representative stocks, chosen to show source limitations as well as outcomes:

| Stock | Closed trades | Individual net PF | Closed net P&L ₹ | Episodes | Observed joined range |
|---|---:|---:|---:|---:|---|
| RELIANCE | 71 | 0.944 | -3,276.06 | 4 | 2000-01-03–2026-12-24 |
| HDFCBANK | 45 | 1.257 | 8,092.96 | 26 | 2003-01-01–2026-12-24 |
| INFY | 43 | 1.017 | 598.15 | 26 | 2003-01-01–2026-12-24 |
| BOSCHLTD | 25 | 1.742 | 8,527.25 | 27 | 2003-01-01–2026-12-22 |
| OLAELEC | 2 | 0.000 | -3,102.30 | 1 | 2024-08-09–2026-10-12 |

Closed P&L excludes unrealised holdings. Different episode counts and observed ranges matter; this table is not a comparable-duration ranking or return forecast. The BOSCHLTD compound event and OLAELEC rights boundary remain excluded under the existing raw execution policy. Current BE eligibility remains REVIEW, and BAGMANE, BIRET and EMBASSY stay outside the ordinary-equity strategy.

Universe run ID: `5310acedb9efc57d668df57748009b1a62ca343eeae0f94a1b775b221ce41e85`. [Full stock ledger and metrics](runs/5310acedb9efc57d668df57748009b1a62ca343eeae0f94a1b775b221ce41e85/stock_results.csv). All model fills, trades, marks and source flags are saved in its compressed per-stock details. A repeated request with two workers reused the identical cached run ID; worker count does not change economic configuration.

Shared smoke ID: `74c258e0106710bdb2e88171e8025f226bd60557908eb8e76c2bcd4731c73ba5`. HDFCBANK, INFY and RELIANCE, 2025–24 December 2026; same strategy/economic parameters, one CENTRAL/STOP_FIRST path. Completed three symbols; 15 closed trades; independent cash/trade replay PASS, zero boundary locks in this particular smoke path. This is an implementation check, not a shared-capital universe study.

## Verification and unresolved limitations

- Independent four-worker checker replayed **all 1,873,261 joined rows and 7,397 windows**, comparing each raw row, attached research close/task/hash/row reference, unit event and sensitivity overlay. Publication dependency hashes and preserved source/old research manifest checks PASS.
- **963 tests PASS**, including eight adapter fixtures: no double unit adjustment, unchanged raw fills/sizing/fees under constant research-price scaling, gap resets in both source directions, unchanged future-independent signal prefixes, invalid/missing feature rejection, shared feature use and trust exclusions. Existing baseline numerical parity tests still pass.
- Kite retrospective adjustment methodology, point-in-time publication/identity, historical action completeness and cross-provider mapping remain REVIEW. Joining does not certify that historical adjusted features were then available. Provider prices are never interpreted as raw historical rupees.
- Existing daily/intraday range discrepancies, missing five-minute bars, historical calendars, zero-volume/liquidity uncertainty and source exclusions remain in pinned analytical assessments and stock flags. Daily connection does not resolve or certify the five-minute execution dataset.
- Cash distributions remain excluded, costs/capacity/sellability/settlement remain model assumptions, and current-universe membership is retrospective. Unresolved boundaries are not repaired by joining.

## Next work and remaining milestones

The daily connection is complete. Next engine extension is native five-minute cash intraday long/short execution with explicit session and short-eligibility rules. **Three existing product milestones remain:** reliable background jobs (progress/cancel/resume), results website, and release verification. One prospective research milestone stays separate/inactive. Scoped collection milestone count **0/4 remaining (0%)**; retrieval queue **0/24,500 remaining**. Neither percentage measures historical cleanliness or future development effort.
