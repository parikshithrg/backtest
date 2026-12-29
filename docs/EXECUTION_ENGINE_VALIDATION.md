# Minimal execution engine verification

Completed 23 November 2026. Implementation: `src/backtests/execution.py`. Scope is deliberately **synthetic daily long-only cash-equity execution**, without corporate events. It does not read Reliance prices or implement a researched strategy.

Subsequent extension: EVENT_REPLAY_CONTRACT.md and EVENT_REPLAY_VALIDATION.md document synthetic dividend/bonus integration. The original results below describe the no-event milestone2 snapshot. The current suite has71 passing methods; historical admission remains rejected.

## Results

| Check | Result |
|---|---|
| All 14 pre-existing manual scenarios | Generated fills, trades, cash balances, end units/equity and required reasons match |
| Cash releases | Economic proceeds separated from spendable cash; late release cannot fund early orders; releases beyond the dataset remain unspendable |
| Independent reconciliation | Each account snapshot reconciles from fills; a separate two-position example reconciles every cash/release movement |
| Causality | Test signal gets only immutable completed-bar prefixes; changing later valid prices leaves earlier signals' fills, decisions and equity unchanged |
| Fixed-fill fee comparison | Increasing fees by INR3 per fill lowers a two-fill trade's net result and account equity by exactly INR6 |
| Ambiguity | Stop-first and target-first paths retain their own later positions and cash; no favourable path silently selected |
| Mechanics | Intraday/gap stop/target, tick rounding, adverse slippage, zero volume, no pyramiding, exit priority and no same-session re-entry checked |
| Arithmetic stress | 50 seeded price/quantity/fee cases match a separate direct net-P&L formula; these are implementation checks, not strategy proxy experiments |
| Invalid inputs | Missing/duplicate sessions, duplicate order IDs, partial exits, invalid numbers/quantities and historical-mode requests fail explicitly |
| Project suite | 40 test methods pass, including the prior action-ledger and source-verification tests |

Generated per-case fill, charge, cash, decision and equity ledgers plus source fingerprints are saved to `outputs/execution-engine-v1/reference_reconciliation.json`. The fixtures were established before engine implementation; the engine never reads expected answers. The separate checker compares its results to those answers.

Run from the Backtests root:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_execution_engine.py
```

## Explicit limits

- Only paired stop/target brackets or no bracket are supported. Fixed requested whole quantities are accepted or rejected; risk-based sizing and partial fills are absent.
- Simultaneous orders have deterministic exit-before-entry priority, then lexical order ID priority. No re-entry after an opening exit. A position still held at the last close is marked, not forcibly sold.
- Fees are synthetic flat per-fill values; tick, adverse slippage and sale-release delay are explicit inputs. These do not establish actual broker costs, historical settlement availability, bid/ask spreads or capacity.
- Both global intrabar conventions are complete scenarios. They are not guaranteed mathematical bounds across all possible multi-trade paths. Stateful signal callbacks are excluded from the two-scenario convenience wrapper.
- A callback receives only the completed-bar prefix. Caller code could still read external/global data; this interface and finite mutation tests do not prove arbitrary strategy code free of leakage. Later strategy implementations need their own audit.
- The separate corporate-action prototype is **not integrated** with execution. Historical mode is rejected. Settlement/cost schedules, liquidity evidence, actual corporate-event replay and remaining Reliance source issues must be addressed before historical strategy admission.
- No strategy profitability, walk-forward result or live execution claim follows from these implementation checks. The original Reliance dataset is unchanged.

Milestone 2's minimal synthetic-engine acceptance is satisfied. Milestone 3 is next and remains in progress; four milestones remain incomplete.
