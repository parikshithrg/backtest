# Backtests

GitHub: [parikshithrg/backtest](https://github.com/parikshithrg/backtest). See [repository setup and data scope](docs/REPOSITORY_GUIDE.md) for a fresh clone; raw warehouses and runtime databases stay local.

Working stock history begins **1 January 2000**, or later first available observation. Pre-2000 raw archives are preserved; commodity, FX and index ranges are unchanged. Policy: `data/public_collection/stock_history_scope.json`.

Independent backtesting research project. Created 23 November 2026.

## Objective

Build a transparent, independently checked engine for evaluating trading strategies. Establish data integrity and correct calculations before interpreting profitability or introducing walk-forward optimisation.

This project is separate from the Workspace 2.0 website and Trading Mentorship. Existing website results remain provisional; this folder does not imply that they have been audited or found incorrect.

## Latest research — chance, cost and shared-capital confirmation complete

[Stock-wise robustness report](http://127.0.0.1:8521/research/confirmation) · [One-page project brief](outputs/research-confirmation-20261228/one-page-report.pdf) · [500-stock scorecard](outputs/research-confirmation-20261228/stock_scorecard.csv).

All five frozen strategies/all500labels retained. Current-campaign5,000conditional year-block tests with199,999resamples yield37raw p<=.05 andzeroHolm/BHpasses. The correction is campaign-only, not calibrated post-selection proof or freshOOS. Actualcostresimulation10,000primaryrows reproducesCENTRALexactly beforeHEAVYstress. All3MRcandidates failHEAVY:AEGISLOGPF.53/24,MUTHOOTFIN.46/44,NEULANDLAB.57/32. No selected-policy stock has completeHEAVYPF>1/min20.

Twentyactualshared-capitalcases use100ktotalcash/25kentry/fourslots,lockedCENTRALearlier-onlyannualadmissions,andalphabetical/reversepriority. CENTRAL/alphabeticalRSI ends₹38,239.37;HEAVY₹27,570.57. Unresolvedcarriedmarksremainreferences,notrealizablevaluebounds. All1,055testscomplete(1,051pass,4optionalnumericsskipped);all6numericaltestsseparatelyPASS. Independentall-outputauditPASSand55oldsource/code/reportpinsunchanged.1,948costboundaryclaimrows/12sharedlockedclaimrowsretained,notcleared.

**One research milestone remains: prospective shadow observation (inactive).** Freeze a future paper protocol before activation; no historical candidate is promoted. Product0remaining;collection0/4remaining(0%bycount),notcleanliness. [Methods and commands](docs/RESEARCH_CONFIRMATION.md). Dated counts below are historical.

## Previous research — simple mean reversion

[Open the RSI(2) study](http://127.0.0.1:8521/research/mean-reversion), also linked from **Backtest results → Mean-reversion study**. All500stocks were tested with one frozen daily long-only pullback rule, unchanged charges/risk/fills and actual earlier-only annual stock selection. AEGISLOG, MUTHOOTFIN and NEULANDLAB pass the descriptive policy PF>1 /20+trade screen; none is a validated edge. Their later results and source/account flags remain visible. Of21stocks selected before2026,only3of20with2026closed trades had PF>1 that year.

[Report](outputs/mean-reversion-20261228/REPORT.md) · [500-stock CSV](outputs/mean-reversion-20261228/stock_scorecard.csv) · [Experiment manual](docs/MEAN_REVERSION_EXPERIMENT.md). All1,042tests and independent all-stock checks passed; all41originaleconomic/source/queuepins and priorfour-arm outputs remain unchanged. Two research milestones remain: chance/multiple-testing/robustness/shared-capital confirmation next, then prospective shadow observation(inactive). Product0remaining;collection0/4remaining(0%bycount), separate from historical quality. Dated milestone counts below are historical and superseded by this current roadmap.

## Previous research — four-arm trend comparison

[Stock-wise results](http://127.0.0.1:8521/research/four-arm-trend) are available through **Backtest results → Four-arm study**. All500stocks were tested with baseline, market, sector-proxy and combined entry gates, plus actual earlier-only annual-selection books. The unchanged model produced4,000primary results and22,000selection rows. No validated edge: every selected-policy arm has zero stocks satisfying PF>1 plus20closed policy trades. Sparse/no-loss samples and unresolved economic boundaries remain explicit. Current industry labels are retrospective; this is not fresh OOS evidence.

[Report](outputs/four-arm-trend-20261228/REPORT.md) · [500-stock CSV](outputs/four-arm-trend-20261228/stock_scorecard.csv). All1,030tests and independent all-stock checks pass. Three research campaign milestones remain: simple mean reversion; chance/robustness/shared-capital confirmation; prospective shadow observation (inactive). Product milestones0; collection0/4remaining(0%bycount), separate from historical quality.

## Local research release verified

Release verification passed for the local research product: cold startup/recovery, source/result reconciliation, fresh and restored-input calculations, request boundaries and backup/restore. All 1,018 tests pass. Four production experiments and every original source/calculation pin remain unchanged. The site is running at http://127.0.0.1:8521/?view=results.

**Zero product milestones remain.** One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by count), not historical-data cleanliness. Intraday still has 188 unresolved paths across 42 stocks; its main path retains 41 unresolved accounts and six exclusions. Delivery retains three trust exclusions. This is conditional research, with no new edge or certified historical-execution claim.

[Open results](http://127.0.0.1:8521/?view=results) · [Release report](outputs/release-verification-20261228/REPORT.md) · [Startup and recovery](docs/RELEASE_RUNBOOK.md) · [Results guide](docs/RESULTS_WEBSITE.md).

Delivery and five-minute long/short results include individual-stock PF/sample filters, trade ledgers, closed-trade P&L, comparisons, exports and durable background controls. All exclusions and unresolved claims remain visible. The release snapshot has 133,686 verified files (19.2 GB), three live SQLite snapshots and a successful isolated restore/recalculation drill. It is a local same-disk copy, with no OS boot service or off-device disaster-recovery certification.

The dated implementation records below retain their original milestone counts; the current roadmap above and MILESTONES.md supersede those historical counts.

## Reliable background execution complete

Delivery and intraday backtests now run through a durable local queue with up to four stock workers, progress, cancellation and checkpoint recovery. Shared cash remains one atomic portfolio task. The coordinator is detached from the site; completed stock calculations survive interruption without duplicate ledger entries. Frozen data/code pins and existing unresolved flags remain intact.

Real-data tests killed/restarted the coordinator, cancelled and resumed a 500-stock intraday run, then verified every stock's output against the synchronous baseline. Delivery and shared-capital ledgers also match. 999 tests passed; independent storage checks verified 1,001 task commits. The coordinator has been left running and idle; no OS boot service was installed.

[Verification report](outputs/background-jobs-20261227/REPORT.md) · [Commands and API](docs/BACKGROUND_JOBS.md). **Background execution is complete; the subsequent results website is now also complete. Release verification remains.** Collection milestones 0/4 remaining (0% by count), separate from historical cleanliness.

## Five-minute intraday long/short backend implemented

The CLI now supports `--engine intraday`, with next-bar execution, independent long-only/short-only/combined accounts, stops, targets, costs and scheduled flatten. Four workers processed all 500 stocks and saved 3,000 stock/path results. Independent verification checked 82,705,800 bars/session gates and replayed 172,180 closed trades plus 188 unresolved claims; 980 tests passed.

Results are **conditional research**, not certified historical execution: 525,470 of 1,102,744 complete sessions pass the conservative raw-NSE OHL consistency gate, which is retrospective selection. Historical shortability remains unverified; strict permission mode produces no trades without evidence. Unresolved paths remain flagged and cannot pass PF filters. No source prices were repaired or rescaled.

[Results and exclusions](outputs/intraday-engine-20261227/REPORT.md) · [CLI and execution contract](docs/INTRADAY_BACKEND.md). The subsequent background-job milestone is now complete; see the current roadmap above. Collection milestones 0/4 remaining (0% by count), not data cleanliness.

## Daily research → delivery backend connected

Published Kite daily closes now feed the existing SMA signal calculation through an explicit, versioned adapter; NSE raw OHLCV still determines sizing, fills, charges and marks. All 500 stocks assessed in parallel: 1,873,261 matched daily observations across 7,397 reset windows. The unchanged baseline integration run processed 497 stocks, excluded three RR instruments and preserved all flags. 963 tests and the independent all-row replay passed. Original active raw dataset remains selected; the hybrid profile is an explicit opt-in.

[Results and limitations](outputs/daily-delivery-20261227/REPORT.md) · [Adapter and commands](docs/DAILY_DELIVERY_ADAPTER.md). The subsequent five-minute engine extension is documented above. Three existing product milestones remain: reliable jobs, results website and release verification. Collection 0/4 milestones remaining (0% by count), not a cleanliness estimate.

## Native Kite data — quality assessment and publication complete

[Full report](outputs/kite-quality-20261227/REPORT.md) · [Stock-wise quality](outputs/kite-quality-20261227/stock_quality.csv) · [Independent checks](outputs/kite-quality-20261227/independent_verification.json).

All 500 stocks were assessed with six offline workers, including full verification and re-parsing of 24,500 source responses. Separate versioned analytical profiles now contain **1,899,275 usable daily observations** and **82,705,800 usable five-minute observations**. Invalid/conflicting data, incomplete/nonstandard sessions and known limitations remain traceable. Three REITs are reference-only; historical intraday eligibility is not certified. Provider-adjusted prices have not been rescaled or automatically activated in the execution engine.

These are conditional single-timeframe research datasets, not certified historical execution inputs. The original raw-NSE backtest dataset remains active and unchanged. See [publication contract](docs/KITE_QUALITY_PUBLICATION.md). Priorities 1–2 are complete; the next recommended task is the daily analytical-to-execution adapter. Three product milestones still remain.

## Current product milestone — data-refresh integration complete

[Refresh manual](docs/DATA_REFRESH_INTEGRATION.md) and [actual verification](outputs/refresh-integration/REPORT.md). Incremental public NSE collection now publishes immutable dataset versions, records source failures, exposes latest observed versus prepared-usable dates, and activates changed content atomically. Backend runs select the active profile and its own updated benchmark; older profiles/results remain available.

Actual refresh:9,000new stock rows,65corporate-action source records,23Nifty50closes; latest observed stocks/index24December2026. Requested25Decemberarchive returned404and remains unavailable.495stocks have prepared windows through24December; BOSCHLTD ends22December andOLAELEC12October because of current action/segment policies;3trusts remain unsupported.944testsPASS; repeated publication is duplicate-free and a fresh universe run completed497stocks/3exclusions.

**Three product milestones remain:** durable background execution(next), results website and release verification. Refresh is currently a synchronous service/CLI action, not a scheduled job or website control. One prospective research milestone remains separately and inactive. Scoped collection0/4remaining(0%by milestone count), with historical uncertainties retained.

## Research track — robustness and shared-capital evaluation completed, 22 December 2026

[Actual stock-wise and portfolio report](outputs/robustness-shared-20261222/REPORT.md). The fixed strategy, allocation, stops, targets and regime rule were unchanged. Four-worker stock analysis produced **1,000 stock/arm rows and 11,000 annual selection rows**; a separate four-worker run executed **36 true shared-capital cases**. No parameter search or favorable outcome filtering.

Of the 49 filtered research candidates, **15 retain individual PF >1 across all six native cost/intrabar paths**; nine have PF >1 in both later periods, but **none has PF >1 plus at least20closed trades in each later period**. Pointwise calendar-year cluster intervals remain descriptive, not adjusted for500-stock selection or proof of future edge. Annual earlier-only selection grows from seven stocks in2016to52in2026; only7of30selected stocks with2026closed trades have PF>1.

The shared-capital evaluation uses ₹1lakhTOTAL, ₹25,000 entry budgets, four economic positions, fees from shared cash, no leverage and no episode cash resets. Earlier-selected control20/regime7cohorts are frozen using2000–2015only, then tested2016–2026. CENTRAL/STOP_FIRST/prior-PFpriority final values: **₹67,747.83control; ₹73,138.75regime**. Every cost/branch/priority case loses capital under the model. No frozen claims occurred in these36paths; open positions remain marked. Different cohorts mean this is an end-to-end policy comparison, not isolated causal proof of regime benefit.

[All-stock results](outputs/robustness-shared-20261222/stock_wise_results.csv); [actual shared stock results](outputs/robustness-shared-20261222/shared_primary_stock_results.csv); [15-name cost-robust research list](outputs/robustness-shared-20261222/cost_robust_research_candidates.csv). Data identity/action/timing/survivorship/cost assumptions remain, index ends20Nov2026and stocks30Nov2026.899testsPASS; independent reviews reconcile stock/period selection and every shared account path, native marks, fees, capacity and causal sizing.

**One research milestone remains: preregistered prospective observation.** The2027–2028reservation remains inactive; completing this historical study is not deployment or live-order approval. Scoped collection0/4remaining(0%by milestone count), not completeness of historical data. No stable forward-positive edge established.

## Earlier collection reviews — 3 December 2026

[Parallel collection batch2](docs/PARALLEL_COLLECTION_B2_20261203.md):4,792labelled BSEquote variants stored;919HindustanZinc cases explained by documented withdrawal/admission evidence (no price fill). Active availability queue18,026cases/112stocks; all18,945originalworkingcases retained.383tests and preservation/export/replay checks pass. Use outputs/parallel-collection-b2-20261203/active_gap_worklist.json.

[Four parallel collection queues](docs/PARALLEL_COLLECTION_20261203.md):4standalone raw-marker BSEquote variants collected,12native evidence payloads added, dated identity findings preserved.378tests and preservation/replay checks pass. Ordinary gap count18,945across113stocks unchanged; calendar question remains open.

[Himadri identity and split evidence](docs/HIMADRI_IDENTITY_SPLIT_20261203.md):3issuer reports+2NSE replies collected; verified2010split ex/record dates and old/new ISIN evidence.372tests and full price-preservation checks pass; no price gaps inferred or closed.

[Issuer capital and identity follow-up](docs/IDENTITY_CAPITAL_FOLLOWUP_20261203.md):12Neuland capital-change records and10annual dividend rows collected;2native sources added.369tests pass. All18,945active stock/date questions remain open; no prices inferred.

[Collection evidence ledger](docs/COLLECTION_DISPOSITIONS_20261203.md): consolidated **321stock-history tickets/34,746reference absences** with source-specific next actions; no inferred missing prices or admission. One failed1995archive retry again returned empty bytes. **365tests** and read-only fingerprint/replay checks pass; **4,725,835observations unchanged**. Collection signoff remains open.

[Historical calendar follow-up](docs/CALENDAR_FOLLOWUP_20261203.md): resolved **4calendar questions (11→7)** using explicit1997holiday and2005closure notices; retained30October1997Muhurat as open. **360tests** and full storage/preservation checks pass; **4,725,835observations unchanged**. Remaining uncertainty is documented, not guessed. One collection milestone remains (**25%bycount**); four research milestones deferred.

[Three label cases and 1999 calendar](docs/FINAL_AE_LABELS_CALENDAR_20261203.md): added **22quotes**, bringing the warehouse to **4,725,835observations**. **357tests**, full storage/preservation and zero-insert replay pass. Exact-label queue: **UTIUS64-CI only (one quote)**; calendar questions reduced **13→11**. Current-security links remain unestablished for the broader53-symbol cohort. One collection milestone remains (**25%bycount**); four research milestones deferred.

### Earlier collection reviews

[AE labels and settlement correction](docs/AE_LABEL_FOLLOWUP_AND_SETTLEMENT_20261202.md): added **144 quotes/31literal-label series**. Warehouse **4,725,813observations**; **352tests**, full storage/preservation and duplicate-free replay pass. Corrected blanket1998AE T+5 metadata with datedWednesdayT+3 and explicit planned-date/unknown-special-session annotations; raw payloads preserved. **4 source labels/23quotes remain unclassified;53current-security links remain unestablished**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Literal historical AE collection](docs/LITERAL_HISTORICAL_AE_20261202.md): added **94 quotes across18 separate dated-label security series**. No current/security-type mapping invented. Warehouse **4,725,669 observations**; **341 tests**, full storage/preservation and duplicate-free replay pass. **35 symbols lack dated source labels;53 current-security links remain unestablished** (different views of the queue). One collection milestone remains (**25% by count**); four research milestones deferred.

[Parallel collection batch 2](docs/PARALLEL_HISTORICAL_COLLECTION_B2_20261202.md): added **15,819 separate BSES/HDFC/ORIENTBANK observations**. Warehouse **4,725,575 observations**; **337 tests**, full storage/preservation and zero-insert replay pass. **117 source OHLC anomalies flagged**. Latest unresolved AE queue **53 symbols /261 rows**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Parallel historical collection](docs/PARALLEL_HISTORICAL_COLLECTION_20261202.md): added **14,145 ARVINDMILL/RANBAXY/CORPBANK quotes** from parallel evidence queues, with rename and merger relationships kept distinct. **107 OHLC anomalies flagged**. Warehouse **4,709,756 observations**; **323 tests**, full source/storage checks and zero-insert replay passed. Latest AE queue **56 symbols / 371 rows**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Merger predecessor collection](docs/MERGER_PREDECESSORS_20261202.md): added **7,531 separate ICICI/IPCL/RELPETRO quotes** reaching 1994, with dated merger cutoffs and **118 raw OHLC anomalies flagged**. No successor price splice. Warehouse **4,695,611 distinct observations**; all **315 tests** and full-batch/storage/preservation checks pass. Latest unresolved AE queue **59 symbols / 642 rows**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Unmapped AE inventory](docs/UNMAPPED_AE_INVENTORY_20261202.md): preserved all **1,150 unresolved quotes / 62 symbols** as source-linked quarantined evidence. Found registered ticker chains for **13 symbols / 196 quotes**, all outside the current constituent snapshot. No price imports or identity-case closures; immutable replay and **309 tests passed**.

[Legacy L&T/Great Eastern Shipping collection](docs/LEGACY_SECURITY_COLLECTION_20261202.md) added **5,596 pre-restructuring quotes in four separate security series**, reaching 1994. Dated exchange notices verify the security breaks; no price splice was applied. **94 raw OHLC anomalies remain flagged**. Warehouse **4,688,080 distinct observations**; **309 tests** and source/storage/preservation/export/replay checks pass. Held-out symbols: **62 remain**. One collection milestone remains (**25% by count**); four research milestones deferred.

[Historical NSE AE segment collection](docs/HISTORICAL_AE_COLLECTION_20261202.md) added **2,162 quotes across 56 separate historical segment series** from reviewed 1998 sources. The seven VSNL AE cases now have a dated series definition; ordinary-stock gaps remain unchanged. Warehouse **4,682,484 distinct observations**; **302 tests** and raw/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

### Earlier collection reviews

[Saved copper tables completed](docs/COPPER_TABLES_COMPLETED_20261201.md): reviewed all remaining 1964–1968 tables and added **1,761 observations** (point quotes and published range endpoints). All seven 1962–1968 copper tables in this report are now processed. Warehouse **4,680,322 distinct observations**; **295 tests** and source/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

[Earlier copper quotation batch](docs/HISTORICAL_COPPER_COLLECTION_20261201.md) added **500 reviewed daily producer quotations from 1962–1963**, kept separate from futures. The 1964–1968 tables are saved for transcription review. Warehouse **4,678,561 distinct observations**; 283 tests and source/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

[Accelerated historical FX batch](docs/ACCELERATED_FX_COLLECTION_20261201.md) added **4,586 observations**: 2,293 earlier ECB indicative EUR/INR quotes (2000–2008) plus 2,293 same-date USD/INR crosses, kept separate from formal reference rates. Warehouse **4,678,061 distinct observations**; 277 tests and source/storage/preservation/export/replay checks pass. One collection milestone remains (**25% by count**); four research milestones deferred.

[Historical calendar amendment batch](docs/CALENDAR_AMENDMENTS_20261201.md) resolved **20 of 33 date questions**; **13 remain**. Reviewed notices now reconcile observed market-date sets in 25 years. Collected 22 primary notices; preserved all price records and 269 tests passed. Warehouse remains 4,673,475 distinct observations. **One collection milestone remains (25% by count); four research milestones deferred.**

[Macro refresh and historical calendar expansion](docs/MACRO_CALENDAR_20261201.md) added eleven older notice years and resolved five prior date questions. Evidence now covers 30/33 years, with 1997 partial; 33 date questions remain across the expanded scope. Four forex observations added; futures volume revisions preserved. Warehouse: 4,673,475 distinct observations. All 269 tests and source/storage/preservation/replay checks pass. **One collection milestone remains (25% by count)**.

[Latest collection batch](docs/COLLECTION_BATCH_20261201.md) added 501 observations: all 500 tracked NSE stocks and the official NIFTY 500 index now reach 30 November. Two 2006 calendar questions resolved; six date questions remain. Warehouse: 4,673,471 distinct observations. Raw-source/storage/preservation/replay checks and 267 tests pass. **One collection milestone remains (25% by count)**.

### Earlier reviews

[Older-calendar and identity batch 2](docs/CALENDAR_IDENTITY_BATCH2.md) added 2006–2009 official calendars and resolved four 2012 session questions. Coverage is now 19/33 years; eight date questions remain across reviewed years. Two issuer identity reviews preserve a Neuland identifier conflict and a later Balkrishna anchor. All 267 tests pass; prices unchanged. **One collection milestone remains (25% by count)**.

[Accelerated calendar and historical-gap batch](docs/PRE2024_CALENDAR_GAP_BATCH.md) added annual notices for 2012–2023. Notice coverage is now 15/33 years; twelve years reconcile exactly and seven date questions remain. A reusable planner groups all 34,746 open stock/date absences into 321 evidence batches. No prices changed; 265 tests pass. **One collection milestone remains (25% by count)**; data/effort percentages are unknown.

[Earlier calendars and progress](docs/NSE_CALENDAR_2024_2025_COLLECTION.md) added 2024–2025 notice registries. All 722 collected NSE market dates across the three reviewed years match, with 265 tests passing. Price history is unchanged. Collection milestones: **25% remain by count (1 of 4)**; actual missing-data and effort percentages remain unquantified.

[NSE calendar evidence](docs/NSE_CALENDAR_COLLECTION.md) collected four official 2026 notices and added source-backed holiday/special-session handling to archive requests. The 224 observed NSE dates through 27 November match the reviewed request calendar. All 265 tests pass; original 404 evidence and all price observations are preserved. Older calendars remain unverified.

[VSNL / Tata Communications review](docs/VSNL_HISTORY_REVIEW.md) checked 1,804 archives and reproduced 1,199 quotes. The issuer offer document corroborates 78 weekly fields and the six-month volume total. Of 605 equity gap dates, 598 lack a reviewed identifier row and seven contain excluded AE-series rows. No prices were added or changed.

[Minda historical-source review](docs/MINDACORP_HISTORY_REVIEW.md) checked 808 raw archives, reproduced 341 quotes and reconciled 60 issuer monthly-table fields. Earlier NSE dealings permission and later formal listing are recorded separately. No new daily price was recovered; 412 unexplained dates remain open. Existing observations are unchanged.

[NSE stock/index tail](docs/NSE_TAIL_REFRESH_20261130.md) added 1,503 observations: all 500 priced constituents and the NIFTY 500 index now reach 27 November. Fixed omitted REIT rows when a recorded membership snapshot lacks its series field, requiring exact ISIN matches for RR. All 259 tests, raw-field/storage/preservation/export and cached-replay checks passed. A 24 November archive 404 remains recorded without inventing a session.

[Bounded forex/commodity refresh](docs/MARKET_REFRESH_20261130.md) added 16 dated observations through 27 November across seven series. Five historical futures-volume revisions are retained alongside earlier values; price fields are unchanged. All prior versions, full storage, raw-source reproduction, exports and cached replay passed. A 1,040-series coverage inventory records each actual cutoff. Stock/history definition gaps remain open.


[Annual USGS copper history](docs/USGS_COPPER_ANNUAL_COLLECTION.md) added 242 nominal/constant-dollar values covering 1900–2020, with year-only periods and source-cell provenance. Daily copper coverage remains unchanged. All 257 tests and source/storage/preservation/replay/API/export checks passed.

[Current gold/silver chart history](docs/PERTH_CHART_HISTORY_COLLECTION.md) added 21,912 Bid/Mid/Offer observations through 26 November 2026. Chart and older daily-average prices remain separate because their overlap differs. All 254 tests and source/storage/preservation/replay/live export checks passed; mass-unit/time definitions remain under review.

[Gold/silver quote expansion](docs/PRECIOUS_METALS_HISTORY_COLLECTION.md) added 87,906 daily-average bid/ask observations: AUD from 1975 and USD from 1991, through 2021. Mass-unit/time definitions and two anomalous quote cells remain explicit review limits. All 249 tests and source/storage/preservation/replay/export checks passed.

[Daily oil spot expansion](docs/OIL_SPOT_HISTORY_COLLECTION.md) added 18,689 verified EIA/FRED observations: WTI from 1986 and Brent from 1987, through 24 November 2026. They remain separate from futures and monthly benchmarks. All 242 tests, source/storage/preservation/replay and API/export checks passed.

[Separate-exchange coverage review](docs/CROSS_EXCHANGE_COVERAGE.md): all 498 mapped BSE histories have processed requests. Of 34,746 NSE internal observation absences, 22,868 have separate BSE quotes, six have BSE quarantines and 11,872 have no collected BSE row. Earlier BSE quotes exist for 178 instruments. These are availability findings, not certified continuous histories. Independent checks and 236 tests pass; no prices were added or spliced. One collection milestone remains open; four research milestones are deferred.

## Working order

1. Define the simulation contract and hand-calculated examples.
2. Implement a small deterministic engine and independent reference checks.
3. Validate real-data provenance, price adjustments and historical universe limitations.
4. Implement a fixed baseline strategy and reproduce its trades independently.
5. Add leakage-resistant walk-forward evaluation and a trial register.
6. Produce reproducible research reports, uncertainty estimates and robustness checks.

See [MILESTONES.md](MILESTONES.md) for acceptance criteria and [docs/DECISIONS.md](docs/DECISIONS.md) for unresolved design choices.

## Structure

| Folder | Purpose |
|---|---|
| `src/backtests/` | Synthetic execution engine and separate entitlement-accounting prototype |
| `tests/` | Calculation, accounting and leakage checks |
| `data/fixtures/` | Small synthetic datasets with known expected outcomes |
| `data/raw/` | Immutable source data and accompanying provenance |
| `outputs/` | Generated run artifacts and trade ledgers |
| `docs/` | Assumptions, design decisions and audit evidence |

## Status

**Current priority: public-data collection only.** [Dated unit mapping follow-up](docs/BSE_UNMATCHED_REVIEW.md) added3,459 observations for BAGMANE,BIRET,EMBASSY using exact dated BSE archive ISINs. Separate BSE coverage now498instruments/2,320,507 observations; warehouse 4,542,702 distinct observations. All498mapped histories request-processed,0pending windows. Raw/source/storage/preservation audits and229tests passed. BSE/CDSL retain verified NSE histories without unsupported BSE mappings; DUMMYHEG is an evidenced index placeholder. Full historical coverage remains uncertified.

Earlier collection passes:  The [collection warehouse](docs/PUBLIC_DATA_COLLECTION.md) now stores current NIFTY 500 histories, gold/silver/oil/copper series and USD/INR/EUR/INR references, with per-source earliest dates and explicit gaps. Open [Data collection](http://127.0.0.1:8521/?view=collection). Collect/update with `scripts/collect_public_data.py`; inspect/export with `scripts/collection_report.py`. Engine/strategy development is deferred. [Dated symbol-history recovery](docs/SYMBOL_HISTORY_COLLECTION.md) added 248,133 raw observations across 95 instruments; a subsequent [archive-gap audit](docs/GAP_EVIDENCE_COLLECTION.md) retained 2,830 previously quarantined raw observations with explicit OHLC anomaly flags. The warehouse now contains 2,222,195 distinct series/date observations. Independent raw and storage verification passed. All 195 tests pass.

A dedicated [Backtests site](site/README.md) now runs at **http://127.0.0.1:8521/** with Workspace 2.0's visual style and its own local backend. Start it with `python3 /home/parikshith/Documents/Backtests/site/server.py`. Dashboard, data loading, validation, Study lab and saved run history use the real pipeline. All 148 tests pass; historical execution admission is unchanged.

The reusable [daily-stock data foundation](docs/DATA_PIPELINE.md) supports symbol resolution, public NSE pulls, offline imports, immutable sources, validation/quarantine and requirement-checked study handoffs. Start with `scripts/market_data.py`. Live ITC and stored Reliance inputs were verified; all 136 project tests pass. This component does not remove the historical execution admission gates below.

At the user's request, the first stock is NSE: RELIANCE. A separate data-only collection obtained 7,706 daily observations from 29 November 1995 to 20 November 2026 and official corporate-action records. The earlier BSE lifetime history is incomplete. See [Reliance data collection report](docs/reliance/DATA_COLLECTION_REPORT.md).

The [initial post-2000 verification](outputs/reliance-verification-2026-11-23/VERIFICATION_REPORT.md) was followed by [additional source reconciliation and entitlement accounting](outputs/reliance-followup-2026-11-23/FOLLOWUP_REPORT.md). All 6,686 records now have archival comparisons; open/high/close/previous-close/volume match on every date. A low-price conflict on 10 July 2017 and one turnover-rounding observation remain documented. The six earlier Yahoo disagreements are corroborated in favour of NSE on their disputed fields. Session dates reconcile against official index history plus a confirmed special session.

A strict entitlement-accounting prototype and policy are implemented. The [daily simulation contract](docs/SIMULATION_CONTRACT.md), 14 hand-calculated execution scenarios and minimal synthetic execution engine are complete. [Dividend/bonus replay](docs/EVENT_REPLAY_VALIDATION.md) adds six fixed paths; [demerger replay](docs/DEMERGER_REPLAY_VALIDATION.md) adds five. The [rights lifecycle](docs/RIGHTS_LIFECYCLE_VALIDATION.md) is now [connected to execution](docs/RIGHTS_EXECUTION_VALIDATION.md), verifying shared cash/reserves, converted inventory and paid subscription costs. All 121 project tests pass. Child trading/final bundle cost attribution and mixed corporate-event replay remain open. The [33-event registry](docs/reliance/EVENT_ADMISSION_REPORT.md) and [older dividend reconciliation](docs/reliance/OLDER_DIVIDEND_RECONCILIATION.md) preserve source and date gaps. The dataset is **not yet admitted for strategy backtesting** pending historical policies, dated costs/settlement and source resolution. No historical strategies or walk-forward studies have been run. Four implementation milestones remain.

## Boundaries

- No live orders or broker-account actions.
- Do not change the existing website or mentorship files.
- Do not copy personal broker records, portfolio holdings, credentials or tokens here.
- Existing engine code may be inspected later, but is not an independently verified reference.
- No strategy parameter is selected merely because it improves the historical result.
- Clearly distinguish hand-calculated fixtures, synthetic proxy studies, historical tests and live observations.
