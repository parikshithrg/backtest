# Corporate-action execution bridge validation

Completed 23 November 2026. Scope: synthetic dividends and same-instrument bonuses, integrated into the existing execution engine. Historical strategy admission remains NOT_ADMITTED.

Later extension: DEMERGER_REPLAY_VALIDATION.md documents passive child valuation and parent disposals. The current suite has86 passing methods; historical admission is still rejected. The results below retain this initial dividend/bonus verification snapshot.

## What changed

`src/backtests/execution_actions.py` bridges the immutable entitlement ledger and execution. The entitlement ledger holds assets and claims; execution owns cash, including its separate spendable balance. Cash released from a claim is swept once into execution with its claim ID attached. The engine marks tradable shares, pending bonuses and dividend receivables separately.

Eligibility uses an explicitly selected synthetic previous-close/T+0 model. There is no automatic conversion of the incomplete Reliance event registry into an executable schedule. Dividend payments are not inferred from issuer payment-start dates, and bonus delivery is not inferred from listing or allotment dates.

## Manual and independent checks

Six expected paths were documented in `data/fixtures/event_execution_known_answers.json` before integration; their input assumptions and arithmetic are in EVENT_REPLAY_CONTRACT.md. No expected answer is read by engine code.

| Scenario | Verified result |
|---|---|
| Dividend paid before exit | Price-only loss20 + gross dividend20 − fees2 = net−2; final cash1998 |
| Dividend paid after selling | Before payment, cash1978 + receivable20 = equity1998; payment changes liquidity, not equity |
| Old dividend paid during a new trade | First trade earns20; second earns0; combined net−4, final cash1996 |
| Bonus delivered before exit | Original10 shares plus10 delivered shares exit at50; original purchase notional1000 preserved; final cash1998 |
| Bonus delivery unknown | Tradable10 plus pending10, marked at50; cash999, equity1999; no fabricated sellable inventory |
| Buy on ex-date | No entitlement; cash1019 + shares980 = equity1999 |

The independent manual-reference check reconciles every snapshot from expected cash, units, pending units, marks and receivables. Engine-output checks independently sum cash movements and reconstruct equity. Additional tests cover same-session payment/delivery before orders, sale-settlement cash remaining locked, prior parent sale, separate claims, event identity, explicit policy selection, fractional/pending-share exits and unsupported event paths.

Two simultaneous actions use one pre-event snapshot rather than giving a same-day delivered bonus a new dividend entitlement. Sequential delivered bonuses preserve the original total purchase notional across a40-share exit. Changing later prices and later payment timing preserves the earlier checked account path. These are finite implementation checks, not proof that arbitrary future strategy code is leakage-free.

All **71 project test methods pass**, including all14 original execution reference scenarios and the six new event scenarios. Original Reliance price SHA256 remains unchanged. No historical strategy or walk-forward study was run.

## Reproduce

From the Backtests root:

```bash
python3 -m unittest discover -s tests -q
python3 scripts/check_event_replay.py
```

The second command writes `outputs/event-replay-v1/reference_reconciliation.json`, containing all six generated fill, trade, cash, event and equity ledgers, comparison results and source fingerprints.

## Remaining limits and next work

- Historical event eligibility, later notice amendments, actual dated delivery/payment and withholding remain unimplemented.
- Rights and demergers are still rejected by the execution bridge. Their separate entitlement prototype is not a complete execution or cost-basis model.
- Fractional bonus treatment, partial sales while delivery is pending and bonus adjustment of existing brackets remain explicitly unsupported. Orders are not silently resized.
- Gross dividends are recorded as income when earned. Trade `net` includes that gross entitlement and synthetic trading fees; it is not an after-tax historical return. Unpaid claims remain visible and unspendable.
- Historical charges, effective-dated settlement/cash-release rules, special auctions and liquidity evidence still require implementation and verification.
- The five older primary ex-dates, other event metadata gaps, the2017 low conflict and incomplete pre-NSE lifetime history remain unresolved.

Next extend event handling to demergers/rights and establish historical execution/cost policies alongside the remaining source work. Milestone3 remains in progress; **four milestones remain**.
