# Results website — 28 December 2026

The results website is complete at http://127.0.0.1:8521/?view=results. It displays saved individual-stock PF, closed-trade counts, net P&L, source coverage, exclusions and unresolved claims; includes search, PF/sample filters, sorting, trade ledgers, cumulative closed-trade P&L, descriptive run comparisons and filtered CSV exports. Launch, progress, cancel and resume use the durable queue. Economic calculations and frozen source selectors are unchanged.

All 1,011 tests pass. Independent live HTTP verification covers four published jobs, 15 paths and 22 stock detail views: original source fields match exactly, CSV filters/order match the table, ledger totals reconcile and unresolved accounts cannot pass PF screens. Forty-one original source/code/policy pins remain unchanged. Desktop and 390px mobile checks passed; actual browser cancellation/resumption completed a RELIANCE operational run, and identical form submission reused it.

The main combined stop-first intraday view retains 500 stocks: 453 complete conditional accounts, 41 unresolved accounts and six exclusions. All intraday directions/branches retain 188 unresolved paths across 42 stocks. Delivery retains three trust exclusions. Retrospective session/OHL selection, uncertain price adjustment basis and historical shortability remain visible limitations. No new strategy selection, optimization, OOS certification or edge claim.

One product milestone remains: release verification (startup/recovery, reproducibility and backups). One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by milestone count), not a percentage of clean history.

## Verification evidence

- [Live API/source parity](api_verification.json): four jobs, 15 paths, 22 stock details; no source/strategy changes.
- [Full suite](test-suite-final.log): 1,011 tests, PASS. Initial invocation without PYTHONPATH failed imports; corrected command above is the final result. Python emits non-fatal unclosed test SQLite ResourceWarnings.
- [Original pins](preservation_check.json): all 41 match.
- [Browser verification](browser_verification.json): table/filter/detail/pagination/comparison/mobile and actual queue controls.
- [Operational job submission](ui_job.json): RELIANCE only, original frozen parameters; backend prefix eac7783c6bbb. Queued cancellation, resume, publication and identical launch reuse verified. This is an implementation trial, not an additional strategy discovery experiment.

Browser download-event automation stalled and was abandoned; no completed browser download is claimed. CSV response content type, attachment route, contents and filter parity were verified directly over HTTP. Original full-universe job and result IDs remain unchanged. All four jobs are published; the worker remains running locally.

## Next release milestone

Test documented cold startup and graceful shutdown, source refresh/failure recovery with preserved snapshots, reproducible result replay from frozen inputs, consistent queue/data backup and restore, and final navigation/error-state usability. Keep unresolved source/economic exceptions visible; no historical repair or research admission waiver is needed to finish operational release checks.
