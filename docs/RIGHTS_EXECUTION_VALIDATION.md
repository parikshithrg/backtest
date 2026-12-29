# Integrated synthetic rights execution validation

Completed 25 November 2026. The rights lifecycle component now connects to execution through `rights_execution.py`. One synthetic issue per run is supported, with explicit eligibility, application, call, delivery, conversion and valuation inputs. Historical mode remains rejected.

## Fixed integrated paths

The contract and per-session manual references in RIGHTS_EXECUTION_CONTRACT.md and `data/fixtures/rights_execution_known_answers.json` were established before implementation. Invented terms: capital2000, buy10parent at120 with fee1, rights1:5, full issue price60 paid20+20+20, no slippage. They are not actual Reliance issue terms.

| Path | Verified outcome |
|---|---|
| Subscribe, pay both calls, convert, sell12 | Subscription capital120; final cash1998; price gross0, net−2 |
| Predeclared lapse, then sell10 | Rights value100 expires; final cash1898; gross−100, net−102 |
| No conversion notice | Parent stays10; cash679 + parent1100 + partly-paid220 =1999; no completed trade |
| Parent purchase on ex-date | No entitlement, reserve, payment or extra converted shares; final cash1998, net−2 |
| Capital1250 | Buy leaves49; initial application40 is affordable but full commitment120 is not; run fails without a result or input mutation |

All four positive reference paths and the expected failure reconcile. Generated fills, complete trades, cash movements, rights steps, reserves, marks and equity snapshots are saved with source fingerprints in `outputs/rights-execution-v1/reference_reconciliation.json`.

## Accounting changes

Execution remains the single portfolio cash book. Rights state receives only a funding view of spendable cash plus its own reserve. Its seeded cash and parent value are never added to equity. Monetary effects are checked as a batch, then exported as cash and available-cash deltas with issue/call references. Rights-step cash balances describe that funding view; the execution cash ledger is the authoritative whole-account balance.

At application, cash falls40 and available cash falls120, reserving80 for future calls. Each call reduces cash40 and releases40 of reserve, leaving available cash unchanged. Unsettled sale proceeds are excluded from application funding. Explicit conversion changes parent units only after all payments and delivery evidence. Paid subscription capital is separately recorded and deducted from open-position and completed-trade P&L; converted shares are not treated as free profit.

The bridge processes known notices, credit/delivery, applications, calls and conversion before normal orders. Deadline expiry is processed after orders at that close, or before the first later open if no supplied session falls on the deadline. Date-only notices known on a session can be registered at its close. A known weekend notice may be registered before a later payment, but application/call dates inside the study are never silently moved to another session.

## Validation

Sixteen additional test methods bring the suite to **121 passing methods**. Tests cover all manual arrays, independent reference arithmetic, every cash/reserve/equity component, actual paid capital, pending conversion, failure immutability, unresolved parent exits, bracket rejection, missing/future/stale/duplicate marks, knowledge dates, future call/mark variants and reusable scenario plans. All earlier execution, dividend, bonus, demerger, data and standalone rights checks still pass.

An additional prior-sale example has economic cash647 but only48 available. Subscription requiring60 fails despite apparently sufficient total cash. A later two-share trade after a resolved issue uses only its own quantity and costs: first trade subscription cost120, later trade0; both net−2. This checks that an old rights issue does not resize or charge a later position.

Original Reliance price SHA256 remains `91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98`. No historical strategy or walk-forward study ran. Raw sources, the website and mentorship files were untouched.

## Reproduce

From the Backtests root:

```bash
python3 -m unittest discover -s tests -q
python3 scripts/check_rights_execution.py
```

## Remaining limitations

The parent must stay continuously held during an unresolved entitlement/application/conversion. Active brackets and parent exits across that interval fail explicitly. The first bridge cannot mix rights with dividend/bonus/demerger replay. Purchased or sold rights, partly-paid trading, partial exercise, uncertain/rejected/refunded allotments, defaults/penalties and historical taxes/charges are not implemented. Explicit synthetic guaranteed allocation, whole entitlements and full funding are still assumptions, not facts about broker execution.

Historical source gaps, real eligibility/delivery and cash-release schedules, special auctions and fees remain open. Retained-child trading and final bundle cost attribution also remain unfinished. Next complete that child-disposal work, then mixed corporate-event replay and historical execution policies alongside source recovery. **Milestone3 remains in progress; four milestones remain.**
