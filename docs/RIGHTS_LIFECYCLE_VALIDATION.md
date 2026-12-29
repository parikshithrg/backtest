# Synthetic rights lifecycle validation

Completed 25 November 2026. The immutable component in `src/backtests/rights.py` handles one synthetic rights issue. It is **not yet connected to execution.run**, which continues to reject rights events. Historical Reliance admission remains NOT_ADMITTED.

Subsequent update: RIGHTS_EXECUTION_VALIDATION.md documents the tested single-issue bridge. The current suite has121 passing methods. The statements below preserve the original standalone verification snapshot; its output artifact's execution_engine_integrated=false is historical, not the latest project status.

## Results

The contract and fixed references were established before implementation in RIGHTS_LIFECYCLE_CONTRACT.md and `data/fixtures/rights_lifecycle_known_answers.json`. The invented example uses ten parent shares originally bought at120, rights1:5, and a60 subscription price paid in three20 instalments. It is not Reliance's actual issue configuration.

| Reference path | Reconciled result |
|---|---|
| Exercise and staged calls | Cash799→759→719→679; future-call reserve0→80→40→0; equity stays1999 at every specified mark |
| Explicit fully paid conversion | Parent quantity10→12, parent basis1201→1321, no new cash or realised profit |
| Unexercised expiry | Rights2→0; cash799 and parent10 unchanged; equity falls from1999 to1899 |
| Unknown partly paid delivery | Two units remain pending, cash759, reserve80, marked equity1999; conversion blocked |
| Initial payment affordable but full commitment unaffordable | Cash50 covers initial40 but not full120; exercise rejected without mutating the starting state |

The first two rows belong to one staged path: four reference paths in total, including five staged snapshots. The checker saves states, valuations, dated cash/reserve movements, notice sources and source fingerprints in `outputs/rights-lifecycle-v1/reference_reconciliation.json`.

Cash reserves affect spending capacity, not economic equity twice. Calls debit cash and release the corresponding reserve. Rights and partly paid assets need their own marks; a fully paid parent quote cannot be silently used for the partly paid security. Pending allocations remain separate from delivered inventory. Conversion requires all capital paid, delivered allocation and an explicit prior conversion notice.

## Tests and scope

Nineteen new test methods bring the project suite to **105 passing methods**. They cover the manual arithmetic, every cash/reserve movement, expiry, no/fractional eligibility, credit versus entitlement, pending delivery, missing/duplicate/excess/missed calls, conversion conditions, unavailable/future/stale/wrong-symbol marks, knowledge dates, immutable inputs and future call variants. Full upfront payment still needs delivery/conversion evidence. Carried marks retain their actual observation dates.

Call notices are added to state only at or after their declared knowledge dates, and before their payment dates. Payment occurs exactly on the supplied due date. A missed call blocks later accounting rather than silently assuming forfeiture or refund. The future-call reserve is based on the full issue price already declared in the initial synthetic terms, not future call timing or profits.

All previous execution/event tests pass. Original Reliance price SHA256 remains `91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98`. No raw sources, website files or mentorship records were modified. There were zero historical strategy or walk-forward runs.

## Reproduce

From the Backtests root:

```bash
python3 -m unittest discover -s tests -q
python3 scripts/check_rights_lifecycle.py
```

## Remaining work

This is an isolated single-issue accounting state, seeded with a supplied cash/parent snapshot. It must not be added to the execution account as a second cash book. The next step is an atomic bridge for cash reservation/debits, securities delivery and subscription-cost attribution, with combined trade/event tests.

The initial model assumes guaranteed synthetic full allotment and full funding. Purchased rights, rights/partly-paid trading, partial exercise, rejected/refunded applications, penalties/forfeiture, custody/tax charges and actual historical timelines remain unsupported. Deferred call/default policy must not be inferred from these examples.

After connecting the rights component, complete retained-child disposal/cost attribution and historical fees, settlement and eligibility policies alongside the remaining source gaps. **Milestone3 remains in progress; four milestones remain.**
