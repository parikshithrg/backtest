# Annual stock/strategy results

## Top market-cap annual stock/strategy results — complete

User requested annual PF, closed-trade counts and net profit under both cost cases, unchanged rules, with small samples/open/unresolved positions visible. Read-only release: outputs/top10-yearly-results-v1/REPORT.md. No economic simulation, signal change, cost change, annual cash reset or new trade. Seven daily books and two five-minute methods × three directional books are included. Nine available primary NSE top-ten names, missing Jio Platforms and separate rank-eleven Kotak supplement remain explicit.

Primary view is calendar EXIT year, assigning a completed trade's full round-trip net P&L/costs to closure year; not MTM annual return, tax statement or fee-payment-year accounting. Companion ENTRY-year cohorts preserve the previous convention and include later observed exits; they remain right-censored. Daily2000–2026, intraday2015–2026, actual observed support only. 2026partialthrough24December. Source gaps/excluded sector/no admitted intraday/no qualified signal evidence give blank performance where no outcome/held-position evidence exists. Source-supported no-trade books have zero closed count/net and undefinedPF. No-loss PF is INF, not certain profit.

Both views contain5742long rows or2871side-by-side rows, across11ranked/supplemental/missing symbols. Each stock has separate readable Markdown tables and both-cost CSV. All28125closed-trade records are exact source copies across alternative strategy/cost/direction books, not28125independent market opportunities. Pending280source position records remain unvalued (not zero) across those separate books. Period-end open positions include trades closing in later years; boundary-unresolved counts follow existing modeled known_on clocks, not certified historical publication. Full-snapshot unresolved-account context also appears on every old-year row and is explicitly retrospective; never use it as historical admission knowledge. Small sample label1–19closed;0trades distinguished;20not validation.

Eleven known-answer accounting/clock fixtures PASS. Independent original-shard audit checks10440actual annual rows acrossbothviews,5742paired rows,520whole-history reconciliations,all28125trade attributions,280pendingrecords and1044missing-year slots. Oldrelease83artifact pins plus9062source/core/prior-result pins preserved. Main CSV:yearly_exit_both_costs.csv;companion:yearly_entry_both_costs.csv;pending_positions.csv has individual accounts. All original source flags and failures retained. Read-only reporting, not a second execution engine or newedge/OOS claim.

Annual split complete. Earlier edge-research sequence still7stepsremaining;Step2not advanced. Product0;collection0/4remaining(0%by milestonecount,not historical cleanliness). Prospective reservationINACTIVE. No site change,Gitcommit/push,live/paperactivation.

Reproduce from the project root:

```bash
PYTHONPATH=src python3 scripts/split_top10_yearly.py
PYTHONPATH=src python3 scripts/verify_top10_yearly.py
PYTHONPATH=src python3 -m unittest discover -s tests -p test_top10_yearly.py
```

Original backtest source release is immutable. Generated annual artifacts belong to a separate output folder. Raw closed trade legs, full-history PF, net profit and counts must remain unchanged.
