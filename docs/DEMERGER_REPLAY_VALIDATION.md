# Synthetic demerger replay validation

Completed 23 November 2026. This extends the existing engine with demerger entitlements, child valuations and parent disposals that retain child exposure. It does not execute child trades or admit historical Reliance studies.

## Verified paths

Five manual scenarios were recorded in `data/fixtures/demerger_execution_known_answers.json` before implementation. Their terms are fixed in DEMERGER_REPLAY_CONTRACT.md. Engine code never reads the expected outcomes.

| Scenario | Verified result |
|---|---|
| Hold parent and child | Capital2000; buy cost1001; ex-date parent900 + pending child100 + cash999 =1999; final equity2019 |
| Sell parent before child delivery | Cash1898 plus pending child100 =1998; later child mark120 gives equity2018; no falsely completed strategy trade |
| New parent trade after disposal | Earlier child10 is preserved; final cash1717 + new parent180 + old child100 =1997; old child does not inflate new-position P&L |
| Delivery unknown | Pending child10 stays valued and unsellable; explicitly carried reference retains observation date and visible stale age2 |
| Ex-date parent purchase | No child entitlement and no child mark required; final equity1999 |

Every expected snapshot reconciles independently from cash, parent quantity/price and child quantity/price. Engine-output reconciliation additionally checks the cash ledger and all marked equity components. Generated event, fill, disposal, child-lot and snapshot ledgers are retained in `outputs/demerger-replay-v1/reference_reconciliation.json` with source fingerprints.

## What the integration prevents

- Updating parent inventory no longer clears delivered children from the asset ledger. Child lots remain attributed to their original parent entry across later parent trades.
- A parent sale with retained child exposure produces a `ParentDisposal` record, rather than entering the complete-trade profit-factor sample. The record exposes purchase notional, proceeds, fees, dividends and retained lots; it has no completed strategy net-P&L field.
- Child valuations select only observations available on or before each close. Missing/future-only observations fail. Carrying a stale reference requires an explicit calendar-day allowance; the original observation date, age and basis remain visible.
- Reference/scenario child marks remain flagged as non-executable. Delivery and marks do not generate child fills. Parent fills now include the instrument explicitly.
- The account includes pending and delivered child value without inventing prices from the parent's drop or substituting a tax acquisition-cost ratio.

Additional tests cover two resulting securities with separate claims, dividends alongside demergers, missing/duplicate/wrong-symbol marks, fractional entitlements, active bracket rejection, future child-price mutation, scenario-wrapper input reuse and parent/child identity. All prior dividend/bonus and no-event fixtures still pass.

All **86 project test methods pass**, including15 new demerger test methods. There are five new manual demerger paths, six prior event paths and14 original execution paths. These are correctness checks, not25 strategy or profitability studies. Original Reliance price SHA256 remains unchanged; no historical strategy or walk-forward run has occurred.

## Reproduce

From the Backtests root:

```bash
python3 -m unittest discover -s tests -q
python3 scripts/check_demerger_replay.py
```

## Remaining scope

Child trading, allocated cost basis and final parent/child bundle closure remain unimplemented. Retained assets are marked to the end of the study; they are not implicitly sold, reinvested or treated as zero. Corporate actions on child securities also require separate support. The open-parent marked P&L includes only that parent's own child lots; older retained exposure is reported separately.

Rights subscription/calls/conversion, fractional entitlements and bracket adjustments across entitled demergers/bonuses still fail explicitly. Historical event evidence, actual eligibility/delivery, charges/settlement, special auctions and liquidity policies remain open, alongside the2017 price conflict and incomplete lifetime history. The synthetic eligibility policy and artificial release dates cannot be substituted into the Reliance registry.

Next implement rights lifecycle handling and then complete retained-child disposal/cost attribution and historical execution policies. **Milestone3 remains in progress; four milestones remain.**
