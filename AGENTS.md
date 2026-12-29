# Backtests project instructions

Historical collection priority (15 December 2026, superseded for exploratory research): the user approved a scoped collection freeze with every unresolved issue retained, followed by one shared universe-wide readiness audit in parallel. Stop launching small archival batches as the critical path. Audit the 500 populated ordinary NSE stocks from 1 January 2000 onward or later observed start; preserve the raw archives and all alternate/legacy/macro series. Freeze sources, metadata, calendars, identity/action evidence and policies once; audit shared inputs once, then all stocks with bounded parallel workers. Report structurally valid observed ranges separately from certified usable windows. Unknown identity, calendar, action coverage or source conflicts remain REVIEW/BLOCKED; no silent passes or repairs. Prioritize only exceptions that block meaningful study windows. No strategy testing, optimisation or execution admission is authorized by this phase.

Current priority (22 December 2026, explicit user authorization): implement a lean, available-data exploratory backtest workflow and run the unchanged baseline universe-wide in parallel. Exhaustive annual-report/claim clearance is NOT a prerequisite for exploratory simulations. Preserve all strict admission records; do not relabel uncertain evidence PASS. Quarantine structurally invalid bars, segment unsupported known economic events into independent reset accounts, retain uncertain identity/calendar/action coverage as visible research flags, and freeze all data/code/assumptions before outcomes. Report actual results and limitations; no parameter tuning to improve scores. Reuse the shared runner and prioritize only material source/execution defects. Final first-universe release: outputs/exploratory-universe-20261222-v3/REPORT.md.

Read README.md, MILESTONES.md, MEMORY.md and docs/DECISIONS.md before development.

This is an independent research project. On 25 November 2026 the user requested a separate local Backtests site using Workspace 2.0's UI. Keep its server and assets inside this project, separate from the existing website. Do not edit Workspace 2.0 or Trading Mentorship as a side effect. Do not copy private broker records, holdings or credentials.

Prioritise transparent calculations, known-answer fixtures, independent accounting checks and causal use of information over adding strategies. Record assumptions before implementation. No silent favourable resolution of ambiguous candles, missing data or unrealistic fills.

Preserve raw sources and record provenance. Keep all attempted strategy variants in a trial register once research begins. Never tune synthetic or actual data to manufacture favourable results. Clearly label implementation tests versus statistical evidence of an edge.

Report completed work, validation, limitations, next step and remaining milestone count after each run. Also report the remaining collection-milestone percentage by count, as requested on 30 November 2026. Label its denominator explicitly; do not present it as a percentage of missing historical data or remaining effort. Keep those unquantified until there is a defensible denominator. Do not report an unimplemented engine or unrun audit as verified. No live trading actions are authorised by this project.

User preference (3 December 2026): continue collection using bounded parallel independent evidence queues. Keep shared warehouse integration serial and locked; preserve gated ordering for readiness and backtesting.


22 December 2026 reporting update: the user prioritizes INDIVIDUAL STOCK profit factor and sample counts for identifying research candidates. Do not headline pooled universe PF as the stock-selection metric. Preserve full-history descriptive screens separately from earlier-period-only selection and later-period follow-through. Fixed regime comparison is complete; outputs/regime-comparison-20261222/REPORT.md. Two research milestones remain.


22 December 2026 milestone update: robustness/stock-selection stability/shared-capital evaluation completed as an exploratory study in outputs/robustness-shared-20261222/REPORT.md. One research milestone remains: prospective observation (inactive reservation). Preserve negative/unstable results; no parameter search, retrospective winner deployment or fresh-OOS claim.


Product roadmap update: unified backend milestone1 is complete (docs/UNIFIED_BACKTEST_BACKEND.md). Four PRODUCT milestones remain; next is data-refresh integration, then durable jobs, results website and release verification. Do not confuse these with the separate one remaining prospective RESEARCH milestone. Preserve frozen research cores/results; extend product modules without mutable global strategy settings.


Product update26December2026: data-refresh milestone2complete;3productmilestonesremain (durablejobs next,resultswebsite,releaseverification). Useactiveversionor explicit--dataset-profile, preserveoldsnapshots/researchcores. Freshness must distinguish latest observed from latest usable; failedrequestsneveradvance coverage. Prospective research remainsseparate/inactive.


27 December product extension: five-minute intraday backend implemented (`--engine intraday`); delivery remains default. Policy and limitations in docs/INTRADAY_BACKEND.md. Real-data outputs are conditional on retrospective full-session OHL/source-completeness gates, not ex-ante execution certification. STRICT_RECORDED blocks absent dated permissions. Keep unresolved exit claims, short proceeds collateral and stock-wise flags; do not present closed PF from locked paths as a complete account result. Next product milestone is reliable jobs; three product milestones remain.


28 December product milestone3 complete: durable jobs (`scripts/backtest_jobs.py`, docs/BACKGROUND_JOBS.md), progress, cancel/restart/resume and guarded localhostAPI. Two product milestones remain: results website next, release verification. Preserve queue checkpoints/attempts, frozen manifests and original backend IDs/flags. Shared cash remains one atomic task. Treat COMPLETE_WITH_FLAGS as processing completion, never data qualification. Source/code changes must block same-job resume rather than silently changing history. Production worker may be running independently of tool command sessions; check host namespace before starting/stopping it.


## Product update — results website complete

The results website is complete at http://127.0.0.1:8521/?view=results. It displays saved individual-stock PF, closed-trade counts, net P&L, source coverage, exclusions and unresolved claims; includes search, PF/sample filters, sorting, trade ledgers, cumulative closed-trade P&L, descriptive run comparisons and filtered CSV exports. Launch, progress, cancel and resume use the durable queue. Economic calculations and frozen source selectors are unchanged.

All 1,011 tests pass. Independent live HTTP verification covers four published jobs, 15 paths and 22 stock detail views: original source fields match exactly, CSV filters/order match the table, ledger totals reconcile and unresolved accounts cannot pass PF screens. Forty-one original source/code/policy pins remain unchanged. Desktop and 390px mobile checks passed; actual browser cancellation/resumption completed a RELIANCE operational run, and identical form submission reused it.

The main combined stop-first intraday view retains 500 stocks: 453 complete conditional accounts, 41 unresolved accounts and six exclusions. All intraday directions/branches retain 188 unresolved paths across 42 stocks. Delivery retains three trust exclusions. Retrospective session/OHL selection, uncertain price adjustment basis and historical shortability remain visible limitations. No new strategy selection, optimization, OOS certification or edge claim.

One product milestone remains: release verification (startup/recovery, reproducibility and backups). One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by milestone count), not a percentage of clean history.

Guide: docs/RESULTS_WEBSITE.md; evidence: outputs/results-website-20261228/REPORT.md. New read-only results_reader.py and results UI must not mutate economic source metrics. Backend/API/UI tests run independently; release milestone remains open.


## Product update — release verified

Release verification passed for the local research product: cold startup/recovery, source/result reconciliation, fresh and restored-input calculations, request boundaries and backup/restore. All 1,018 tests pass. Four production experiments and every original source/calculation pin remain unchanged. The site is running at http://127.0.0.1:8521/?view=results.

**Zero product milestones remain.** One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by count), not historical-data cleanliness. Intraday still has 188 unresolved paths across 42 stocks; its main path retains 41 unresolved accounts and six exclusions. Delivery retains three trust exclusions. This is conditional research, with no new edge or certified historical-execution claim.

Use docs/RELEASE_RUNBOOK.md for startup, backups and restoration. Evidence is outputs/release-verification-20261228/REPORT.md. Do not reopen already completed release gates as a new prerequisite to research. Preserve original economic code, data versions, old job IDs and visible unresolved flags. Backup is a local same-disk snapshot; unchanged frozen job identities require the original absolute project path. Product release does not authorize live trades or activate prospective observation.


## Research campaign update — four-arm study complete

The user-authorized four-arm trend experiment and earlier-only selection are complete; outputs/four-arm-trend-20261228/REPORT.md. No validated edge was found; policy samples are sparse and852primaryboundaryclaimrows/139stocksremainexplicit. Preserve the frozen strategy,4matched-coveragearms,current-industryproxyflags,actualannualselectionbookandallfailedattempts. Oldeconomiccores/sourcepinsunchanged. All1030testsandindependentallstockchecksPASS. Three phases remain in the expanded research campaign: simple mean reversion next; chance/multiple-testing/robustness/shared-capital confirmation; prospective observation inactive. Do not count the old prospective milestone twice. Product0remaining;collection0/4remaining(0%bycount). Do not label Jan2026 selections current trade recommendations or freshOOS. No live orders/prospectiveactivationauthorized.


## Research campaign update — simple mean reversion complete

The user-authorized single frozen RSI2 daily pullback experiment is complete; outputs/mean-reversion-20261228/REPORT.md. Three descriptive selected-policy PF>1/min20 candidates exist (AEGISLOG,MUTHOOTFIN,NEULANDLAB), but no validated edge or freshOOS claim. Earlier-only annual selection was actually simulated;113shadowboundaryclaimrows/101stocks and3trustexclusionsremain. All1042tests and independent all-stock indicator/clock/selection/ledger checksPASS. All41oldsource/economic/queuepins and four-armoutputs preserved. Two campaign phases remain: chance/multiple-testing/robustness/shared-capitalconfirmation next; prospectiveobservationinactive. Include the full recorded trial family, not only winners, and do not retune the frozen RSI rule to improve outcomes. Product0remaining;collection0/4remaining(0%bycount). No orders or prospectiveactivation authorized.


## Research confirmation complete — 28 December 2026

User authorized parallel chance/multiple-testing/cost/shared-capital confirmation and a one-page project report. outputs/research-confirmation-20261228/REPORT.md,one-page-report.pdf,receipt.json;live/research/confirmation. Fivefrozenarms×500×2books=5000conditional annual net-R bootstrapcomparisons(199999seededresamples);37rawp<=.05,zeroHolm/BHpasses. No calibratedpostselection/projectwide/freshOOS/edgeclaim. Null doesnotrefitselection or resimulatepricepaths;30rowsincludeunsupportedcalendaryears;partialyearsremainuncertified. Numericaloptionalruntimepinned,productstdlibcoreunchanged.

ActualCENTRAL/HEAVYcostresimulation10000primary/10020allLOWrows;allCENTRALstocks/books/pathsreproduceoldPF/trades/PnL/claims. LockedCENTRALannualadmissionsnotreselectedunderHEAVY. ThreeMRcandidatesfailHEAVY(AEGISLOG.5265/24/-6911.08,MUTHOOTFIN.4600/44/-10933.18,NEULANDLAB.5740/32/-5859.68). No selectedarmcompleteHEAVYPF>1/min20. HEAVYjointstressnotfeesalone. Retain1948costclaimrows.

20genuinesharedcases(5arms×2costs×ASC/DESC)10000stockrows,100ksharedcash/25kentry/4slots/no borrowing/5%stop10%target. AnnualadmissionfromearlierCENTRALshadow,actualcashcompetition,noepisodecashresets. Existingcoreonlysymbolpriority;nodynamictrainingPFrank,NATIVEsharedLOWonly. CENTRALASCendingreferencestockaccounts:BASELINE87088.06with47437.80locked/MARKET89460.21with25929.60locked/SECTOR77726.66/BOTH99775.76/RSI38239.37. HEAVYRSI27570.57. SharedMRcandidatePF/tradesAEGISLOG1.0095/11,MUTHOOTFIN.7541/20,NEULANDLAB1.8821/14;STLTECH1.00176/21onlysharedCENTRALmin20pass,butnotrobustedge.12sharedlockedclaimrowsacrosscases,notresolvedvaluation.

Independentrootaudit10020costpaths/95174closedtrades,20sharedcases/1359trades/54420marks,all5000multiplicityvaluesandallsharedentrypermissionsPASS;55oldsource/economic/researchreportpinsunchanged. Chanceaudit1000sourcefiles/47423RrecordsPASS;sharedaudit2738fillsPASS. Defaultsuite1055tests:1051pass4optionalnumericsskipped;separatenumerical6PASS. Firststartupforkserverandnumpydependencyfailurespreserved;notnumericaltuning. No parametersearch,winnerdeployment,prospectiveactivationororders.

One research milestone remains: prospective shadow observation INACTIVE. Need freeze untouched future paper protocol/successandfailurecriteria before observation;no automatic promotionoflosingrules. Product0remaining,collection0/4remaining(0%bycount),notcleanliness. Do not reopen exhaustive data gates as prerequisites. Historical flagsandpriorresultspreserved.
