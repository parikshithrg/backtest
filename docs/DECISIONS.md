# Design decisions

## Dated historical symbols, 25 November 2026

Continue collection using NSE's official symbol-change register. Preserve the register and dated links as separate evidence. Recover archive observations under former symbols only inside the dated alias interval, only for gaps in the target's pre-existing non-alias coverage, and never by fuzzy company-name similarity. Ambiguous/reused symbols or contradictory current ISIN evidence require review rather than automatic linkage. Retain raw symbols/ISINs/series, immutable prices and an explicit unverified-economic-continuity status. Symbol-change evidence is not a split/merger adjustment or proof of complete IPO history. Original prices and existing observations are not rewritten. No engine/strategy work.

## Collection-only priority, 25 November 2026

User explicitly deferred all backtest-engine design. Build a resumable public-data warehouse: official current NIFTY 500 snapshot plus market-wide NSE archive extraction, daily public commodity futures, separately labelled long World Bank monthly benchmarks, direct FRED USD/INR and ECB EUR/INR (plus separately identified same-date USD/INR cross). Preserve source bytes/checksums and revisions, retain missing observations and identity warnings, never resample monthly data into invented daily prices or splice spot/futures/reference sources. Since inception is a coverage objective, not a claim: report actual first observations and uncollected older sessions. Keep current membership separate from historical index membership. Collection permits finite negative futures prices (notably WTI) and never fabricates OHLC for reference rates.

## Dedicated local site, 25 November 2026

User explicitly requested a Backtests site with Workspace 2.0's UI. Implement separate local server/assets on port 8521, retaining Workspace's visual language without copying its data, broker credentials or provisional backtest results. Use the existing Backtests DatasetStore/DataPipeline and StudyRegistry. Show real datasets, validation, source provenance, background pull progress and persisted diagnostic runs. Treat interrupted process jobs visibly. Initial Study lab prepares/checks data; historical strategy execution remains blocked by existing admission policy. No performance figures may be invented to populate the interface. Bound server to loopback, restrict static/download paths, require same-origin mutations and retain source integrity checks.

## Reusable data foundation, 25 November 2026

User redirected development toward a reusable stock-input pipeline. Keep provider adapters, immutable captures, structural validation and study admission separate. Initial adapter is public NSE daily EQ; exact identity only, bounded cached windows, no silent source switching or adjusted-as-raw imports. Offline imports are explicitly declared snapshots. Source/calendar/action observations do not imply full-history or corporate-action replay certification. Each study declares fields, minimum bars and refused warnings/capabilities; current known conflicts remain binding on old versions. Historical execution stays blocked. No strategy or parameter search was added. See DATA_PIPELINE.md.

## Established

- Independent local project; no changes to the existing site.
- Verify calculation correctness before strategy selection and walk-forward optimisation.
- Use known-answer synthetic fixtures first; randomised proxies are a separate statistical experiment.
- No live order execution.
- Corporate-action contract v1 is documented in CORPORATE_ACTION_ACCOUNTING.md. Raw execution prices, analytical prices and entitlement accounting are separate. The prototype handles claims rather than treating a bonus/demerger as an automatic liquid trade.
- Source conflicts remain explicit: 10 July 2017's low differs between NSE publications; no performance-dependent correction or deletion is allowed. Later studies sensitive to that field require authoritative resolution or declared scenario bounds.

## Specified in milestone 1

The items below are now governed by SIMULATION_CONTRACT.md v1 and 14 static manual-reference scenarios in data/fixtures/execution_known_answers.json. Initial scope is one daily long-only cash-equity instrument, next-open execution, fixed whole-share requested quantities, no leverage or pyramiding, explicit cash releases, adverse market slippage, conservative limit fills and paired ambiguity scenarios. Synthetic flat fees are arithmetic fixtures only. Historical effective-dated fees, settlement and corporate events remain required before actual-data admission.

- Initial instrument class, bar frequency and exchange-session conventions.
- Signal calculation time, entry availability and first executable price.
- Stop/target order semantics, gap handling and partial/non-fills.
- Same-bar stop/target ambiguity: explicitly conservative assumptions or separate bounds, never silently assume the favourable order.
- Costs, slippage, taxes/fees and effective-date conventions. Consult authoritative sources when implementing current or historical charge schedules.
- Quantity rounding, deployment constraints, available cash and risk allowances.
- Priority and handling of simultaneous signals and overlapping positions.
- Warm-up, end-of-data exposure and mark-to-market reporting.
- Source versioning and the precise manual-reference calculations used for acceptance.

No values have been silently inherited from earlier website studies or mentorship proposals. Those use different budgets and purposes.

## Minimal engine implementation

Milestone 2 is complete within the synthetic scope documented in EXECUTION_ENGINE_VALIDATION.md. Actual corporate events are not wired into execution; historical mode is rejected. The manual reference file remains separate from engine code. Current fees are explicit synthetic flat per-fill charges, and release delays count explicit synthetic sessions. Simultaneous-order ties use lexical IDs after exit priority. Initial brackets must supply both stop and target, or neither. Two global ambiguity conventions are scenario comparisons, not universal portfolio P&L bounds. Next complete milestone 3 admission work before any historical strategy study. Four milestones remain.

## Event evidence inventory

The reproducible 33-record registry separates issuer financial-year cash amounts from secondary candidate ex-dates. Credited, frozen, exchange-listed and individually sellable shares are distinct states. JIOFIN initially traded in BE, so an EQ-only child-price filter is invalid. Reliance's 20 July 2023 session used a special 09:00–10:00 auction; an ordinary opening-time assumption requires explicit revision for that date. Minimum field validation never grants strategy admission. Document dates may support the declared date-only knowledge convention when before the ex-session, but later notices and retrieval timestamps cannot be backdated. See docs/reliance/EVENT_ADMISSION_REPORT.md.

Older issuer payment schedules retain their qualifiers: from/onwards/on-or-after. They do not populate spendable-cash release dates. The2000 and2001 retrieved notices are later than candidate ex-dates and cannot supply pre-candidate knowledge. The2002–2004 notices support date-only observations, with primary ex-date verification still missing. An exchange-hosted research observation is not automatically an official exchange corporate-action record. See docs/reliance/OLDER_DIVIDEND_RECONCILIATION.md.

## Synthetic event replay integration

Dividends and same-instrument bonuses connect the entitlement ledger to execution under the explicitly selected synthetic_previous_close_t0 model. Execution remains the only cash book; released claim cash is swept once and referenced by ID. Gross dividend entitlement is attributed to the earning position, even after sale. Pending bonus shares contribute to marked equity but cannot be sold. Full delivered-bonus exits preserve original purchase notional. There is no inferred historical receipt or eligibility convention. This initial extension rejected rights/demergers, fractional bonuses, pending-bonus partial sales and bonus adjustment of active brackets; the subsequent extension below supersedes only the demerger restriction. See EVENT_REPLAY_CONTRACT.md and EVENT_REPLAY_VALIDATION.md. This does not admit the incomplete historical event registry or complete milestone3.

## Synthetic demerger valuation and retained exposure

The engine now accrues and values synthetic demerger children, retaining pending/delivered assets after parent sales. Child lots keep their original parent-entry ownership. Price marks have explicit symbol/date/source/basis and select only observations at or before the valuation date; default staleness is zero days, with explicit carry allowance and visible age when requested. Reference marks never authorise fills. Parent disposals with child exposure are separate from complete strategy trades, with no invented net/PF. No tax acquisition-cost ratio is used as a market-price factor. Child execution, final bundle cost attribution, rights and historical admission remain unimplemented. See DEMERGER_REPLAY_CONTRACT.md and DEMERGER_REPLAY_VALIDATION.md.

## Isolated synthetic rights lifecycle

On25 November2026 a separate immutable component was implemented in rights.py; execution.run still rejects rights. Full exercise requires cash for the whole disclosed issue commitment, reserving future calls without deducting reserves twice from equity. Calls require dated notices and exact due-date payments; a missed call fails rather than silently assuming default terms. Pending allocation/delivery is distinct from fully paid conversion, which requires a separate prior notice and all capital paid. Marks for partly paid securities represent net-of-remaining-call value, not the fully paid parent price. The component is not an additional execution cash book. Its next integration needs atomic cash/reserve, inventory and cost attribution tests. See RIGHTS_LIFECYCLE_CONTRACT.md and RIGHTS_LIFECYCLE_VALIDATION.md. No historical admission or milestone completion is claimed.

## Integrated synthetic rights bridge

The subsequent bridge in rights_execution.py supersedes the isolated-component execution status above. One explicit RightsReplay can now be passed to execution.run. Execution owns cash; the lifecycle component receives only available funding plus its reserved cash. Rights-step cash is a scoped funding view, never another portfolio cash balance. Applications/calls export cash and reserve deltas; paid subscription capital follows the owning parent entry into marked/completed P&L. Conversion changes only that entry's quantity, and an old resolved issue cannot affect later trades. Notice causality, cash-date/calendar checks and no use of unsettled proceeds are tested. Parent exits/brackets during unresolved rights and mixing with other corporate actions remain unsupported. See RIGHTS_EXECUTION_CONTRACT.md and RIGHTS_EXECUTION_VALIDATION.md. Historical admission remains rejected.


## Archive evidence for internal gaps — 25 November 2026

Investigate the existing gap audit read-only. A reference-date absence is not automatically a missing archive or a suspension. Compare exact current names, dated former names and current ISIN candidates with checksum-verified raw archives, checking actual CSV row dates. Excluded trading series and out-of-interval/contradictory identities remain review evidence, never automatic price imports. Missing raw rows, unverified archives and source failures must be distinguished. Current master listing dates are context only: earlier permitted trading, relistings and economic identity require separate dated evidence. No observations are deleted, filled, adjusted or reclassified as executable histories in this pass.


## Separate BSE collection — 25 November 2026

Use the official public BSE security master and price CSV service, as discovered in BSE's own site scripts/configuration. Map current NIFTY members to BSE codes only by an exact unique current ISIN. Keep BSE quote series distinct from NSE; current code/ISIN identity does not certify historical security continuity. Preserve raw bytes and annual request windows, reject wrong schemas/out-of-window dates/conflicting duplicates, retain quality flags without adjusting prices. Start with the largest NSE observation-gap instruments plus Reliance, from the earliest year published by BSE's year selector. Header-only windows are recorded as returned-empty, not proof of nontrading. Refusals/rate limits stop requests; no access-control bypass. This is public collection, not strategy work or a claim to complete IPO coverage.


## Resumable BSE expansion order — 25 November 2026

Expand exact-current-ISIN mappings in bounded batches. Resume partially attempted annual windows before untouched instruments; rank untouched instruments by existing unexplained NSE reference-date absences, then symbol for deterministic ties. This prioritises source coverage only, never price returns, strategy performance or apparent historical success. A receipt means an attempted source window was processed; it does not establish nontrading, IPO completeness, clean prices or economic identity. Retain per-run batch plans, raw responses, all conflicts and source failures. Keep the primary NSE population and existing non-BSE observations unchanged.


## Ordinary BSE moved-page cache recovery — 25 November 2026

An Aegis Logistics 1994 annual request redirected to the official `api.bseindia.com/error_Bse.html` moved-page response, which was rejected as non-CSV. One later ordinary request to the same URL returned zero bytes, retained as source review with no invented quote. The client now treats only that exact known error-page destination as a non-reusable cached response and makes one ordinary request on a later attempt, preserving the old capture. It does not solve challenges, route around controls, retry HTTP 403/429 responses or interpret zero bytes as nontrading. Tests cover old-capture preservation, valid-cache reuse and no refusal retry.


## Stable historical backfill horizon — 26 November 2026

Keep the ongoing queued BSE backfill through 24 November 2026 while expanding the dated membership snapshot. Changing the calendar day must not silently replace the historical queue with current-year refresh work. `bse_backfill_plan.json` preserves that horizon for `--next-uncollected` runs; explicit `--end` overrides it. New unsaved queues and ad hoc symbol collections default to the preceding Indian calendar day. Per-run plans retain their actual requested dates; this is a collection cutoff, not a claim that every source has published prices through it. Existing quotes and source gaps stay unchanged.


## Stable historical backfill horizon — 26 November 2026

Queued BSE collection now reuses the saved `bse_backfill_plan.json` through date across calendar-day changes. The ongoing historical backfill stays at 24 November 2026 unless `--end` explicitly changes it. This keeps the incomplete older-stock queue comparable without reopening every previously processed current-year window at each day change. New/ad-hoc symbol collection still defaults to yesterday in India when no date is supplied. The saved horizon is a request cutoff, not a claim that every source has quotes through that date. Tests cover cross-day stability, explicit overrides, invalid saved dates and year-boundary defaults.


## Source-review recovery manifests — 26 November 2026

Recurring official moved-page responses are handled by recover_bse_batch.py after collection. A known ordinary BSE error-page cache permits one same-URL later attempt; an already valid cached replacement can be processed without downloading again. HTTP refusal errors and unrelated hosts are excluded. Successful original windows and quarantine details cannot be replaced; mismatched code, unrequested symbol or changed prior source is rejected. Original exceptions and source bytes survive, and the resolved manifest fingerprints both parents. A zero-byte result is source review, not an inferred quote or nontrading assertion. Repeating from a valid cache must not insert observations or create new captures.


## Dated BSE listed-unit identity supplement —27November2026

The Equity-only BSE master does not include three current constituent REIT units. Supplement only explicitly selected records using unique exact current membership ISINs in checksum-verified, dated official BSE cash-market bhavcopy rows in unit series IF. Verify original capture metadata/body hashes and reject contradictory existing codes, wrong dates/series/exchanges or ambiguous rows. Keep the quote series separate from NSE, label prices per listed unit and tickers by their dated source, and retain historical code/economic continuity as unverified. No fabricated BSE code for BSE/CDSL and no price bar for the DUMMYHEG index placeholder. See BSE_UNMATCHED_REVIEW.md and bse_supplemental_mapping.json.


## Separate-exchange coverage evidence — 27 November 2026

Use collected BSE quotes to identify alternate price availability and prioritise unresolved periods, while retaining separate NSE and BSE series. A matching current ISIN does not certify old security continuity. Compare absent NSE dates only within each observed NSE span against the union of collected NSE dates; this is a reference diagnostic, not an exchange calendar. BSE conflicts/flags remain review cases. Do not insert BSE rows as NSE quotes or infer nontrading from absent data. Read-only snapshots and independent per-date verification preserve the existing warehouse.


## Trading context versus missing-price cause — 27 November 2026

A formal listing date, permitted-to-trade status, depository admission or later annual-report liquidity statement is contextual evidence only. It must not retroactively turn absent earlier source rows into confirmed nontrading or suspension. Keep exact dated claims, PDF pages, capture hashes and unresolved intervals in gap_investigations.json. Empty public API responses and local request validation errors remain distinct. Import no substitute quote without both source values and a supported dated identity.


## Declared event date versus observed identifier boundary — 27 November 2026

Keep the event notice effective date and raw archive ISIN publication dates as separate evidence. BEL's declared 16 March2017 face-value split and old-ISIN row that day/current-ISIN row17March do not justify rewriting either source. Store dated samples as evidence-only checkpoints; no importer alias override, adjusted prices or historical-admission claim follows automatically. HTTP200 HTML is not a bhavcopy, a catalogue listing is not an acquired issuer PDF, and an inaccessible document is not proof of its nonexistence.


## Separate EIA oil spot assessments — 27 November 2026

Collect WTI/Brent daily EIA spot assessments into distinct SPOT series; never splice them into rolling futures or label them executable OHLCV. Require complete available-date/value agreement between FRED CSV and EIA HTML before import, retaining both publications. Preserve missing cells and signed/nonpositive source values with flags. Exact published dates, native USD/barrel units and unspecified observation time remain explicit. Publication consistency from the same EIA origin does not certify independent price accuracy.


## Preserve precious-metal quote definitions — 27 November 2026

Normalise only explicitly identified Perth Mint daily-average bid and ask columns, keeping USD/AUD separate and retaining source high/low separately from OHLC. CSV mass unit/timezone not stated => explicit definition-review metadata, no invented troy-ounce close or execution input. Strict exact documented Silv abbreviation allowed; unknown labels fail. Preserve crossed bid/ask source values with flags. Monthly1968 file stays monthly/discovery-only; blank and weekend publication dates do not create an exchange calendar. No portal/licence bypass for LME/LBMA history.


## Chart quotes remain separate from archived daily averages — 27 November 2026

Use the exact public chart download parameters and retain the publisher timestamp and Offer/Mid/Bid values. Do not reinterpret Mid as a computed midpoint or Bid/Offer as older daily-average sides. Observed overlaps differ; keep new PERTH_CHART series separate from PERTH daily averages pending definition/time reconciliation. Unstated timezone/massunit remain explicit. Native calendar dates, including repeatedweekendvalues, are sourceobservationsnotcertifiedexchangesessions.


## Annual source periods remain years — 27 November 2026

Retain annual producer unit values as four-digit years in explicitly annual series. Never manufacture a market-session date or daily price path. Nominal and source-inflation-adjusted USGS unit values have distinct IDs/units and provenance. A historical annual context source does not resolve an unavailable daily market history. Preserve workbook bytes and embedded definitions, and expose original cells/period/inflation basis in exports.


## Refreshed source versions and publication cutoffs — 30 November 2026

A later download is a new source snapshot, not permission to overwrite earlier fields. Compare both prices and volume on overlapping periods, keep revisions and raw bytes, and distinguish new source versions from new series/period observations. Record requested cutoff and returned cutoff separately; publication lag or an absent date must not cause forward filling or inferred missing-session claims. All-series inventories must retain frequency and definition differences.


## Snapshot series omissions must not drop exact-ISIN REIT quotes — 30 November 2026

Recorded membership may omit the optional trading-series field. Accept a source RR row only with an exact nonempty constituent ISIN match, retaining its actual source series; symbol-only matching is insufficient for RR. Version the archive parse receipt when eligibility changes so prior successful receipts do not block recovery. Preserve initial import checks and raw files when a follow-up importer repair recovers rows. Archive404/indexabsence does not independently establish a nontrading day.


## Dealings permission, formal listing and observed quotes — 30 November 2026

Keep these dates as distinct evidence types. A later formal listing notice must not erase earlier valid quotes where an issuer documents an earlier exchange-dealings arrangement. Neither permission nor listing certifies a trade on each date. Monthly volume/price reconciliation supports source consistency but does not prove daily completeness. Shareholding movement dates and raw ISIN boundaries remain separate from unverified exchange ex-dates. Historical evidence sidecars must not silently change stored identity qualifications or adjusted prices.


## Publisher-defined reference comparisons and excluded series — 30 November 2026

For source corroboration, predeclare the publisher's exact measure and explicit date-level adjustments before comparison. Maxima of daily closes are different from intraday highs. Keep diagnostic arithmetic separate from stored executable/adjusted prices. A same-symbol row in another historical series stays excluded until its instrument/market meaning is verified; contemporary or unrelated series-code examples do not prove a historical classification.


## Calendar notices guide collection requests — 30 November 2026

Use dated exchange/segment-specific notices to suppress confirmed closures and include documented weekend sessions. Do not treat ordinary weekdays as certified market sessions or apply NSE CM notices to other segments. Preserve original archive errors after a holiday is established. Stop for source review on conflicting observed archives, invalid hashes or duplicate calendar records; do not erase quotes. A matched market-date set does not establish complete per-stock coverage or an exhaustive amendment history.


## Report progress with an explicit denominator — 30 November 2026

The user requested a remaining-work percentage. Use the four declared collection milestones: completed/remaining counts and an equal-count percentage. Never describe that figure as missing-price, time or effort completion. Store unknown data/effort percentages as null until original historical identity/inception and expected observations are established. Keep calendar-year review coverage separate from overall milestone progress. A mirrored exchange-authored source must retain its host qualification and any original-host failure.


## Batch historical evidence without implying recovery — 30 November 2026

Reuse verified archive evidence and join open gaps into symbol/evidence tasks before issuing more HTTP requests. A queue ticket is not a resolved gap. Separate alternate-exchange availability, dated identity continuity, historical series eligibility and raw-source contradictions. Preserve earlier targeted investigations and raw hashes. Acquire annual calendars in bounded cached batches; retain original annual lists when amendments supersede dates. Calendar notice coverage is distinct from exact market-date reconciliation, exhaustive amendments and per-stock price completeness. ZIP-hosted circulars retain container/member hashes and the original failed PDF URL.


## Preserve native old calendar formats and conflicting issuer identifiers — 30 November 2026

Older exchange HTML notices may guide collection after explicit format declaration, raw hash/signature, segment, year, date and provenance checks. Do not require or fabricate a PDF conversion. Default unspecified source format remains PDF; reject unknown formats and tampered bytes. Preserve superseded registry bytes and a SHA256 link when adding amendments. Issuer-hosted filings can conflict with verified exchange-master identifiers: retain both claims with dates and qualifications, and require corroboration before changing a mapping. A later exact-ISIN anchor must not be projected backward over an unverified transition.


## Dated circular discovery and native legacy calendars — 1 December 2026

Prefer official dated circular API metadata over repeated general searches. Validate returned range labels and individual publication dates before following exact links; preserve lowercase filename and original reference differences. Empty metadata responses are not exhaustive evidence of absence. Hash-verify declared native Microsoft Write/Word originals and reject incompatible file signatures; render only separate inspection derivatives. Do not parse clearing-house annexures as trading holidays. Partial annual lists remain explicitly partial. A date conflict must stop source promotion until a dated amendment, not quote deletion or tuning, resolves it.


## Preserve indicative FX definitions during historical expansion — 1 December 2026

Official publisher API history may include earlier observations absent from a formal-reference CSV. Verify full CSV/XML values and source attributes before importing; preserve Indicative rate comments even when observation status is A. Keep those observations in separate named series, with an explicit quality flag, rather than extending formal-reference rates silently. Same-date crosses that mix indicative and reference inputs must retain that qualification, exact inputs and both source hashes. XML NaN becomes a missing holiday only when its explicit H status and CSV blank agree; reject unrelated nonfinite values.


## Scanned historical quotations require reviewed cells — 1 December2026

Embedded PDF OCR can place prices in adjacent dates or expose only one bound of a printed range. Do not promote exact-looking OCR numbers alone. Preserve the native PDF, rendered context, per-cell coordinates/raw text and explicit transcription decisions. Keep unapproved tables out of normalized prices; retain earlier review versions and amendments when a second visual reading finds a missed quotation. Non-price markers are neither zero quotes nor certified exchange closures. Producer quotations in cents per avoirdupois pound must stay separate from futures/LME assessments and must not acquire invented OHLC or troy-ounce units.


## Preserve published intervals and historical quotation definitions — 1 December 2026

A printed producer quotation interval is not an OHLC range or a bid/ask spread. Store its two endpoints in explicitly named bound series and leave the point series absent on interval-only dates; never invent a midpoint or close. Retain printed single-day values and point-versus-interval transitions rather than smoothing them. Keep dated caption changes in product/delivery wording separate, including literal full-plate/full-plated variants, without asserting an economic change from wording alone. A completed set of tables is a source-specific task completion, not certified continuous or since-inception market history.


## Historical series codes need dated definitions and separate storage — 2 December 2026

Do not project a current series-code meaning backward. Review final dated exchange rules, earlier proposals, cancellations and effective-date wording before collecting a bounded historical segment. Keep AE depository market-lot/T+5 observations separately identified; do not widen ordinary-equity eligibility or splice them into EQ history. Exact current-symbol and previously reviewed dated-alias links remain qualified by unverified economic/security continuity; never fill absent historical ISINs from current masters. Retain unmatched symbols as an evidence queue rather than guessing merger/successor links. A clarified segment definition is not a closed ordinary-stock price gap.


## Restructured securities are not plain ticker aliases — 2 December 2026

Read suspension revisions and new-share listing annexures before joining historical symbols. A scheme can change the admitted security and ISIN while the issuer name survives. Store old quoted securities and market segments separately, retain literal archive symbols and source punctuation differences, and label the corporate relationship without synthetic price continuity. Never fill old ISINs from new-share notices or infer share conversion ratios. Collection may retain earlier literal-symbol quotes with unverified pre-anchor identity; that is not original-listing or backtest certification. Verify per-source receipt accounting against stored rows and retain superseded metadata when correcting an accounting error.


## One post-collection universe audit contract — 2 December 2026

The user requested a lean universe-wide audit after collection. Prepare the workflow and gated work inventory now, retain collection-first ordering, and implement/run the actual checks after scope signoff and immutable snapshot freezing. Verify common native sources once; distribute stock checks across bounded workers; retain exceptions, evidence dependencies and usable windows. Unknowns never pass, a plan never implies a completed audit, and a data audit never substitutes for execution/accounting validation. Current-constituent audits must retain survivorship boundaries. No automatic price repairs, predecessor/exchange splices, or profitability-based data selection.


## Settlement metadata needs dated rules and publication status — 2 December 2026

Do not extend January1998AE T+5 assumptions through the full year. CMPT634/embeddedCMTR634 introducesWednesdayT+3 from7October; otherregularweekdaysremainT+5. Preserve frozen quote payloads and supersede derived metadata through versioned readers/exports, retaining stored assumptions and review hashes. PrintedAnnexureA settlement dates are prospective, not proof of actual clearing, and may be overtaken by holiday/special-session notices. Do not compute missing actual dates or assume Saturday lags. Pin annotation hashes in future audit cache dependencies; later literalEQ/demat label tables do not certify earlierAE security continuity or common-equity status.


## Stock working history starts 1 January 2000 — 3 December 2026

User instruction: keep all available stock histories from 1 January 2000. Apply this lower boundary to working stock collection views, CSV exports, fresh NSE/BSE collection requests, single-stock pulls and future readiness plans. Later listings/observations start later; do not fabricate a 1 January candle or prelisting history. The cutoff is a scope decision, not evidence of data completeness or a verified listing date. Commodity, FX and index collection ranges remain unchanged. Preserve all immutable captures, source versions, sealed snapshots and prior investigation outputs. Explicit archive access remains available through collection readers (`include_archived=True`) and collection APIs (`archive=1`).

Working scope: 4,333,761 observations across all asset classes, versus 4,725,835 archived observations. All 500 populated ordinary NSE stock histories start on/after the cutoff; the 501st official record remains an unpriced placeholder. The warehouse retains 4,829,468 price/source versions and 18,262 sources unchanged. Quote fingerprint remains d8dfafd4b16b49d921cf6638b82d597174d4c063c6daf110478c05e2833a4d25.

Active observed-reference absences: 18,945 across 113 stocks (16,086 dated identity, 2,857 older archive/listing evidence, 2 quarantined BSE comparisons). These are unresolved reference absences, not proven missing tradable prices. The 15,801 pre-2000 cases and six pre-2000 calendar questions are retained outside working scope, not resolved. The 27 November 2008 calendar question and two 2001 BSE conflicts remain active. The AE1998 settlement/identity investigations and 1995 empty-archive retry are archival work, no longer current working-stock blockers. Macro definition limitations remain unchanged.

Evidence: outputs/stock-history-scope-20261203/{scope_summary.json,working_coverage.json,validation.json,active_gap_worklist.json,archived_pre2000_gap_worklist.json,prior_collection_progress.json,tests.log}. Policy: data/public_collection/stock_history_scope.json. Readiness policy 1.2 includes the cutoff and still plans only; no audit or strategy run. Validation: 366 tests pass, boundary/archive/macro checks pass, full quote fingerprint unchanged. Next: address active 2000+ stock gaps/identities and remaining macro evidence; collection milestone 4 remains in progress (1 of 4 milestones remaining =25% by milestone count; missing-data/effort percentage unquantified). Four research milestones remain deferred.


## Parallel collection and marker-labelled source rows — 3 December 2026

User requested parallel milestone work. Run independent public collection/evidence queues concurrently, with one locked central warehouse integration; do not bypass dependent collection→snapshot→readiness→engine gates. Native @/unmarked BSErows may be collected in separate literal-marker series while ordinary-price quarantine remains intact. A current publisher legend does not establish historical publication semantics; blank does not mean demat by inference. Preserve raw cells, source lines, historical identity limits, failed probes and source classification. Legal rename, exchange ticker change, formal admission and older dealings are separate dates; one does not erase earlier observed quotes or certify missing trades.


## Explained exchange availability is not recovered price history — 3 December 2026

A named issuer’s primary permitted-dealings withdrawal and later formal admission, corroborated by issuer listing context, exact absent interval/adjacent observed boundaries and independent review, can support a qualified explained-availability disposition. Preserve every case, announcement/supersession/all-segment and historical-identity limits; report active availability requests separately from total retained cases and prices recovered. Do not erase observations or generalise across issuers. Source-request BSEcodes and currentAPIfaceVal are not native historical identifiers/face values by inference.


4 December 2026 — Batch4 retains source-only BSE JSON display evidence separately from historical CSV. Numeric correspondence, rounded WAP and current display marker legends do not authorize retroactive labels or infer zero trading from absent display rows. Force/NCC availability exceptions use primary withdrawal and admission boundaries with case-level official ticker bridge hashes; earlier ledger explanations and all original cases survive. No quote fill, continuity certification or readiness admission. See PARALLEL_COLLECTION_B4_20261204.md.


15 December2026 — HSCL withdrawal/admission disposition follows existing qualified policy, with native issuer-named notice and official ticker bridges at caselevel. Generic SEBI demat timetables do not establish NSE readmission. Native marker-bearing republications are collected as separate literal variants after exact13-cell correspondence; old publications retain unknown form. Preserve punctuating observations and refuse contiguous-withdrawal inference for TRIDENT. Current remaining-publication queue explicitly differs from ordinary missing-price requests.


## 15 December 2026 — Scoped signoff and parallel universe audit

User approved freezing available collection with explicit unresolved issues, followed by one parallel universe audit. Collection scope completion is not inception completeness. Stop making small archival batches the critical path; repair shared blockers and rerun only affected dependencies. Actual 500-stock audit and cache now run offline against frozen bytes. Numerical structural candidates are distinct from certified calendar/identity/action windows; no unknown evidence becomes PASS. Linux fork workers avoid the sandbox-blocked Python3.14forkserver socket. The initial inventory builder ID is an origin identifier; the frozen manifest hash binds coordinator-augmented bytes. All historical raw data and exception ledgers remain unchanged.


## 15 December 2026 — Bulk evidence overlay and capability granularity

Run actions, dated native labels and shared calendars across all500stocks, preserving a separate immutable evidence overlay over the original price snapshot. Native ISIN checksum/currentmembermatches are field-level capabilities, not historical economic continuity. Source-observed session coverage is a narrow reference capability, not exhaustive calendar proof. Corporate-action API rows/currentfacevalues do not certify historical unit terms or publication timing. Unit-event boundaries split labelled raw-price segments without inventing factors. Retain old ticker/unassigned records for exact dated bulk linkage. Final actionv3/overlayv2 supersede preliminary tags; native bytes are unchanged. Nextcriticalpath is99unit/ISINboundaries across90stocks, followed by window-specific capability release—notsmallarchivalbatches.


## 16 December 2026 — Source event dates and native label dates

Corporate-action ex-date and first-observed native ISIN date are independent facts. Preserve both. Exact-left-event candidates explain an open-left matching exclusion without moving published dates; nearby events stay timing review. Explicit Fv Splt wording may support a declared split ratio, while Spl Dividend alone may not. Per-kind conflicting terms differ from orthogonal compound events; compound sequence/accounting remains gated. A reconstruction identifier notice must not become an ordinary split factor. Source-event explanations do not certify full economic continuity. All99original cases remain retained; next priority4timingcases/compoundterms/holdingconstraints then windowcapabilities.


## 16 December 2026 — Compound denominations and independent timelines

Verify published event dates and observed native identifiers separately; a delayed native label does not move an ex-date. Compound arithmetic must preserve the denomination of bonus shares and the documented order. Exact eligible whole-unit entitlements are distinct from adjusted price factors and execution accounting. Keep intermediate fractional stages, settlement/credit/listing roles and historical knowledge-time gates. Conflicting primary ratios remain REVIEW even when several sources or aggregate counts favour one reading. GPIL canonical multiplier remains unset. Retain original queues; current follow-up queue supersedes pending timing/compound counts only. No strategy admission.


## 16 December 2026 — Window-scoped event gates and raw capability release

Partition all actual structural rows, retaining blank native labels as REVIEW rather than deleting them. Known ex-dates and dated label/calendar/source barriers delimit observed windows; no cross-barrier prior return is admitted. Raw-description PASS is separate from economic-return and execution capabilities. Connect all136original boundary cases to dates/holder restriction spans; an unrelated event does not become a defect on every date. Absence of reviewed-boundary intersections does not prove complete action coverage. Literal37split terms do not imply primary implementation, bonus basis or sellable inventory. Actual issuer-confirmed YESBANKdepository release is a timeline fact, not a generic split, holder classification or retrospective knowledge certificate. Use explicit verified covered cohort for exact inventory constraints; retain fractions and exactly100threshold ambiguity. No price or source repair, strategy or execution admission.


## 16 December 2026 — Operative transaction evidence and scope-qualified accounting

An explicit contemporaneous actual allotment can establish implemented entitlement denomination/order while a later inconsistent annual footnote remains a documented source defect. This is a scope/source-role decision, not majority voting, price-jump fitting or assumed formal correction. GPIL implemented4unitbasis now established; annual defect retained. Final Gazette/issuer threshold governs the conditional YESBANK >=100 rule rather than narrower exchange summary wording; actual shareholder aggregation/custody and fractions remain gates. Preserve reported depository/listing dates as typed source facts, not generic holder credit/tradability PASS. Non-split reconstruction has NOT_APPLICABLE ratio capability. Propagate source qualifications to affected window hits and CSV; update only six dependent stocks, retain494results and raw136case catalog. v2 records the complete source metadata and attribution checks. No prices or economic/execution admission.


## 16 December 2026 — Purpose-specific readiness, hypothetical accounting and causal scope

Remove category errors in gate applicability: actual private account records are required for actual account reconciliation, not all generic retrospective/simulated studies. Pre-event knowledge is required where a fact affects causal decisions/transforms/sample selection, not automatically mechanical retrospective arithmetic. A declared hypothetical eligible-whole-unit scope supports exact conditional entitlement calculations while preserving fractions and no assumed receipt/settlement. Raw recorded-pair input PASS does not certify economic continuity. Retrospective barrier selection is not causal sample availability. Named complete-session economic profiles retain exhaustivecalendar; endpoint-only contracts must be separately declared and prepared. Whole frozen windows may be selected; partial ranges require recount. New VBL trust inventory is institutional evidence, not proof of cashdistribution. Publish the registry only with final exact-receipt/provenance seal. Preserve prices, archives and prior evidence; no strategy/economic/execution admission.


## 16 December 2026 — Strict endpoint pilot and preservation of unresolved claim coverage

Predeclare RELIANCE 2007–2019 as retrospective accounting-complexity isolation, not performance-selected or causal strategy scope; preservefullstoredhistory. Endpoint-only preparation needs sourceverified closes and bounded economicunit/claimcontinuity, not automatically fullsessioncalendar/privateholderhistories. Period endpointclassbridge ispartial and cannot independently certify interveningidentity. Capitalallotmentledger doesnotprove absence of noncashclaims; absence ofAPIrow isnotcompleteness. KeepstrictcandidateREVIEW and originalcash-onlyexclusion ratherthanweakenmetrictoforcePASS. PreserveblanknativeISINand2017LOWconflict; field-specificCLOSEscope isnotglobalOHLCapproval. Verify legacyoriginal_capture_metadata in finalprovenanceseal. No price repairs, returncalculations or strategy/execution admission.


## 17 December 2026 — Source-bounded annual continuity and claim closure

Reconcile all14financialyear primarysections for the unchanged endpointscope, with manual source/locator-bound eight-category assertions and positiveeventroles. Distinguish existingordinarypublicunits from incoming/treasury/subsidiary corporateevents and elective offers. Prior-scheme corporateclaim settlement alone doesnot assert a newrecord-date/per-shareclaim in the candidateinterval; retain counterparty/form limits without inventing a benefit. Do not exclude mandatoryrights or noncashclaims merelybecauseexercisevoluntary. Preserve cash-onlymetric, originalquotes andscope. Sourceboundedreconciliation isnotabsoluteabsenceofundisclosedactivity. Versionmetadatafixes and bindsource/coderesults; register endpointINPUTS_READY only aftergapfreecoverage/provenance checks. This doesnotadmitdaily/totalreturn/causal/execution orcompletewholeuniverse milestone. Reuseannualdependencyfor nextdailycloseprofile.

## Daily observed CLOSE clock contract — 19 December 2026

For the fixed RELIANCE 2007–2019 source-bounded retrospective input profile, use every actual frozen CLOSE observation with an exact ordered date/source inventory. Keep observed ordinal and elapsed-calendar clocks separate from exhaustive exchange-session certification; no weekday deletion or implicit252annualization. Bind all interior clock rows, raw native quotes and documented ex-date eligible-unit multipliers. Cash-distribution exclusion does not waive noncash claims. The 2008-11-27 calendar question and 2017 LOW conflict remain explicit. This input release permits no strategy/backtest, causal selection or execution; see DAILY_CLOSE_RETURN_CLOCK_20261219.md.

## Return accounting and annualization — 19 December 2026

User authorized the next accounting/convention step and parallel checks. Evaluate exact unit-aware gross share-value pair factors and compound them; verify endpoint equality. Exclude cash distributions explicitly without waiving noncash claims. ACT/365 Fixed uses actual elapsed calendar days andfixed365denominator, not exchange sessions; no252scaling. Fix full Decimal context and retain exact fractions. Authenticate prior sealed source bytes at integration: internal arithmetic consistency is not source verification. Diagnostic accounting of the existing bounded window is allowed; no strategy/fills/total-return or causal admission. Next causal analytical-price/information availability.

## Causal input and historical information contract — 19 December 2026

Use prior-session CLOSE only before the next source-observed open;50observedbar warmup is declared input mechanics, not an optimized indicator. Forward eligible-unit index cannot rewrite past rows with future actions. Separate strict historically authenticated availability from conditional model assumptions. Current capture dates/exdates are not historical publication proof; preserve strictREVIEW and price-revision limits. Known-on date mustprecede preopen decisiondate; same-day/late facts cannot be overridden by conditional assumptions. Authenticate evidence outside arithmetic API, and preserve current fixedretrospective selection limitations. No signals/fills or historicaluniverse certification. Next execution-input handoff, keeping calendar/OHLC/cost/credit gates applicable.

## Execution adapters and source handoff — 19 December 2026

Reuse synthetic engine and originalmanualfixtures; keep historicaladmissionguard. Optionaldatedsyntheticfeecomponents replaceflatfixturefee explicitly; unknownperiods neverzero. Explicitcashreleasedates replaceordinaldelaywhenprovided; retainbeyond-endpendingdate, no modernsettlementbackprojection. Preservefeecomponents, fixedDecimalcontextandcanonicalcurrencyquantum. AuditnativeOHLC/quantitywithoutclearingknownLOWconflict orcertifyingunits/capacity. Actualstockdata inventoryonly,noorders/fills. Genericresearchrequirespublic/modelcreditpolicies,notautomaticprivateaccountproof. Next collectsource-backedhistoricalexecutionterms beforeadmission.

## Historical execution reference pack and fixed prerequisite count — 20 December 2026

User requested continuation and a count before research. Clarify milestone1alreadyactive; organize the path to bounded baseline into3fixedworkpackages:referenceevidence/inventory,executionintegration/scenarios,finalindependentadmission. Firstpackcompleteasreferenceinventoryonly;2remain,not2turnsoraguaranteedPASS. ScopeSTTbycompanyactualdelivery,brokerwaiverbyaccount/date,settlementbynominalworkingdayregime. Neverdefaultmissingcoststozero, projectbrokerintopreexistence, inferpreopenT+2release orpromote2026capturetohistoricalavailability. Newevidenceartifactsnotstockpriceimports. Keepremaininggapworkwithinpackage2andactualadmissionconditionalonpackage3results.

## Conditional execution integration and fixed uncertainty scenarios — 20 December 2026

Package2prepares3frozenjointstressmodels,nextopenonlydeliveryprofile,explicitunknownreservesandlagsnotfact/bounds. KnownSTT/scopedbrokerageseparate;nosilentzeroforunknown. Priorvolumeonlycapacityproxy, nohistoricalcapacityclaim. Purchasestock/bonusunits/cashcreditsseparate;economictrade-datebonuseligibilityhypothesisexplicit,pendingunitssellblocked. Allscenariosreported,noselectingbyprofit. Stagebonusbatchatomicallybeforecash/indexupdates. Keepactualoriginledgerguard and finaladmissionhandoffpending. Prepared9648recordsinclude150warmup;9498conditionallydecisionready. No actualstockorders/fills. Exactly1package remains: independentadmissionaudit/frozenbaselinecontract;fourresearchmilestonesinclactivereadinessunchanged.

## Independent conditional admission and user-confirmed first baseline — 20 December 2026

Latestuserrequestexplicitlyauthorizes finaladmissionaudit/frozencontract;userconfirmed20/50,q1,cash100000. Issueonlyfixedconditionalresearchreadinessafter source29/guard166/test790/postreceipt42PASS,notactualstrategy/live/globalhistoricalcert. Truecross51barwarmup,day-onlyentries/stickyexits,all3scenarios,boundedRELIANCE2007–2019,preregisterbeforeactualsignals. Receiptbindsactivecode/data/contract/distinctPASSauditroles;privateidentitycapabilitiesandprefixonlybuiltincodepreventaccidentalbypass. Conditionaloriginexplicit,neverrelabelactualdatasynthetic. Allactualstrategy/SMA/ledgercallsforbiddeninaudit.0pilotprerequisitesremain;nextexplicituserrequestmayrunthefixedbaseline.3pilotmilestonesremaining,broaderdatareadinessstillopen.


## 21 December 2026 — Authorized v2 baseline and immutable outcome

Latest user instruction authorizes actual fixed trial, superseding earlier collection-only phase for this bounded scope. Interpret INR25,000 as entry-notional budget; retain INR1 lakh cash. User confirmed immediate exits from entry time. Freeze brackets, prior-close sizing, gap rejection, all12 uncertainty paths and primary central path before actual signals. Cost reserve explicitly does not claim certified intraday/delivery fees. Preserve v1 admission unrun, sources and original unresolved LOW; do not adapt after outcomes. Trial completed and independently reconciled: central PF1.09, heavyPF0.80; no robust edge claimed. Full report BASELINE_BRACKETS_V2_RESULTS_20261221.md. Two pilot research milestones remain; broader historical readiness not waived.


## 21 December 2026 — Fixed-parameter chronological and leakage validation

User authorized parallel walk-forward/leakage checks. Use annual2009–2019 expanding-prefix replay with continuous2007 account, preserving carriedpositions and cash; no fitting/reset/forcedexit. Fullsamplealreadyseen, so distinguish diagnostic replay from pristineOOS. Bound future-probe checks; preserve sources/results and qualify publication/execution assumptions. AllchecksPASS; economicperformanceweak/costsensitive, noedgeclaim. Scopedpilotimplementation-validation milestone complete; onerobustness/reporting milestone remains, broadreadinessstillopen. Report WALKFORWARD_LEAKAGE_20261221.md.


## 21 December 2026 — Final robustness diagnostics and pilot closure

User authorized boundedparallelrobustness/finalreporting. Freeze all12originalpaths,10000replicatesperblockset,tradeblocks1/3/5annualblocks1/2,seed20261221,calendarpartitions2007–10/2011–14/2015–19,concentrationbest1/3/5andextra5/10/25bpsbeforestats. No strategycalls/parametersearch/pricechanges. Independent arithmetic andresamplingreviewpass; conclusionrobustedgenotestablished. Descriptivequantilesnotcalibratedconfidenceorprofitprobability; counterpartaccountpathsnotrerun. Close0remainingscopedpilotmilestoneswithoutwaivingbroadreadiness/pristineOOS/historicalassumptions. Finalreport RELIANCE_BASELINE_FINAL_RESEARCH_20261221.md.


## 21 December 2026 — Reusable universe research phase

User explicitly authorizes reusableuniversebacktestinfrastructure andnext-edgeplan. Preserveoldpilotandconclusions. Reusefrozenhelpersemantics; normalizepackets/derivecrossingsonce; per-stockisolatedaccounts, strictscope-boundadmissions, all500manifestslotsvisible, boundedworkers/cachedimmutabletasks/trialrecords. ExactactualReliance12pathparity and822tests pass; synthetic500jobfixturecheck isengineeringevidenceonly. Do notweakenfulluniversegates;499remainREVIEW. Currentconstituentmembershipbias retained. Newresearchphase1of5complete4remaining, oldpilot0remaining. Proposednextmarketfiltercomparisonisnotexecuted; requirequalifiedinputs andprotectedevaluationscopefirst. Roadmap EDGE_RESEARCH_ROADMAP_20261221.md.


## 21 December 2026 — All-stock qualification, benchmark recovery and split lock

User authorized parallel499qualificationandsplitlockafterflowchartimage. SavePNGfirst, preserveallnativeprices. Assessall500once, correctmetadataadapterwithindependentrawchecks and retainpriorreports. No economiccompletenessfromabsenceofevents; issue0newadmissions. 3RRtrustunitsrequiresupportedalternatecontract. ReuseexistingNifty50publiccapturesoutsideSQL, noNifty500substitution. Lockcalendarhistorical2000–15/2016–19/2020–26allnonpristine and2027–28reservedinactive; separateactivationdeadline/artifacts andnoautomaticlegacyrunnerbinding. Actualqualificationgatesremainopen, so4newphasemilestonesremain.


##21December2026—Priority193 component qualification

Userauthorizedparallelqualification. Bindexact193windows,126stocks,120710rows; preservehistory/currentsnapshotISINdistinction. Resolveabbreviations/nonEQapplicability/issuerbackedcompoundtermsusingretainedprimarysources,neverprice-fitfactors orblanketdebtclassification. RecordedtermsPASSisnotfullclaims/admission. Syntheticunitfixturesverifymechanicswithoutrealstockruns. Persistreusablepinnedcomponentmasksanddeduplicatedprimarycoverageworklist. All193fullclaimgatesREVIEW;0newadmissions;4milestonesremain. Report PRIORITY_WINDOW_QUALIFICATION_20261221.md.


##22December2026—Source-bound first additional window

Usercontinues193windowqualification inparallel. Movefromrepeatedcomponentaudits toactualprimaryholder/claimdocuments. Acceptonlysource-bound scopedreconciliation:NeulandFY2011–12supportsfirst71barwindow, rightspositiveeventliesafterend. Independentlyrepeatjoin anddenyrights-inscope/provenancechanges/missingFYextension. Issueexactconditionalresearchpacketand4rolebindings, withstrictpublication/executionREVIEW andno actualstrategycalls. No claimingentirestockhistoryorOOSready. Preservepriorcatalog/seals;publishnewv2catalog/windowedreadiness andall193overlay. Remaining192windows/fourmilestones, prospectiveinactive.


## 22 December 2026 — user-directed exploratory workflow implemented

User explicitly rejected exhaustive qualification as the prerequisite for research and authorized unchanged-baseline available-data universe simulations in parallel. This supersedes the old collection/admission restriction ONLY for clearly labeled exploratory studies. Strict certifications/receipts remain unchanged. Finalrelease: outputs/exploratory-universe-20261222-v3/REPORT.md and manifest.json. All500processed,497simulated,3RRtrustsexcluded,0errors,755independentepisodes,1,991,253retainedobservations. Central10868trades/PF.7920482199992748/142positive stockclosedPnLs; lightPF.940371,heavyPF.566711. No positive net edge demonstrated. IndependentaccountclosedPnL−2104454.45 is NOT oneportfolio.865testsPASS; legacy12pathparity; independentledger/aggregateaudit; sixactualepisodesfullpathsequentialreplayPASS.

Knownintegerunits modeled using sourceexdate assumption; invalidbars and unsupportedcompound/fractional/rights/scheme/noncashclaims create episodeboundaries. Cash/dividendclaims excluded unchanged. BlankISINretainedflag. Initialv1 andintermediatev2 preserved; v3source-onlycorrectsBon/Splabbreviations and preventsbonusdebentures/NCRPSfrombeingtreatedasordinaryequitybonus. No strategyparametertuning orposthocoutcomedeletion.14extremeprimarytrades and196unitadjustedclose-shockflags remainunresolved. Cost-referenceextensionoutside2007–2019explicitmodelassumption. Datacodepinsverifiedbeforeandafterfinalrun.

Nextwork: preregisterONEfixedcausalregimecomparison vsunchangedbaseline; resolveonlymaterialsource/executiondefects andreport sensitivity. Thenrobustness/sharedcapitaltest; thenprospectiveobservation. THREEresearchmilestonesremain; collection0/4remaining(0%bycount). Do NOT resumeannualreportwindowqualification as the critical path, optimizePF by parametersearch, stitch independentepisodeequity, orcallhistoricalretrospectivevalidationfreshOOS.


## 22 December 2026 — fixed regime comparison and individual-stock PF

User authorized parallel same-baseline regime comparison and requested stock-specific PF selection, not pooled universe PF. Implemented config/research/regime_comparison_v1.json frozen before new outcomes; new regime_filter/regime_runner/individual_pf modules plus CLI scripts/run_regime_comparison.py. Output outputs/regime-comparison-20261222/REPORT.md. Original v3packets/results unchanged. Niftypreviousobservedstocksession CLOSE>SMA200 entry-only; equalityfalse; UNKNOWN blocksnewBUY in both matchedcontrol andfiltered arms; exitsunaffected; nonewBUYretry. Benchmark6685rows to2026-11-20; stocks2026-11-30. Missing+warmup285BUYcrossopportunities blockedboth;6158nonbullishcrossopportunities filtered. Fixedparameters unchanged, no optimization. All500labels,497stocks/755episodes×2arms,3trustexcluded,0errors,59.9secondworkerbatch.

HeadlineindividualPF: matched140vsfiltered152above1; >=20closedtrades screen64vs49; finitepair465=>238improved205worsened22same. CandidateJSON/CSVstock_pf_watchlist includes49retrospectivecandidates plusoriginalPF,tradecounts,sourceflags. Do NOT interpret highfullhistoryPFasvalidatedstockselection. Development2000–2015onlyscreenPF>1/min20: matched20selected,filtered7(BPCL,HINDUNILVR,INFY,M&M,SBIN,SUNPHARMA,TCS). Filteredlater2016–19PF>1=3/7,2020–26=1/7; allfilteredlaterstockbuckets<20trades. No selectionpersistenceedge established; dataalreadyviewed so notfreshOOS. IndividualPF includesmodeledcosts and joins closedtradeswithin eachstock acrossindependentepisodes without stitchingcash.11extremefilteredtrades retained. Samecorporateaction/identity/survivorship/cost/episode limitations remain. Historicalindexpublicationnotcertified; exactpreviousstockdate gatecanbeoldthroughsourcegaps.884testsPASS; all1000primaryPFsindependentlyreconciled;8stock3710buys/95592markschecked.

Two researchmilestones remain: robustness/selectionstability/sharedcapital; prospectiveobservation. Collection0/4remaining(0%bycount). NextdoNOTaddparametersearchorpermanentwinnerlistfromfullhistory. Preserveoldstrictauditsandallbaselines.


## 22 December 2026 — robustness, selection stability and shared capital

User authorized parallel robustness/stock-selection stability/shared-capital evaluation, with individual-stock results and limitations. Frozen config config/research/robustness_shared_capital_v1.json BEFOREnewoutcomes, including exactSHA256seedlabel FIXED_STOCK_YEAR_CLUSTER_V1|symbol|arm. Newstock_robustness.py (7tests) andshared_capital.py(8tests); originalstrategy/cost/sourcekernel unchanged. Outputs/robustness-shared-20261222/REPORT.md. Stockanalysis1000stock-arm/11000annualrows in4workers;36shared cases in4workers,2arms×3costs×2branches×3priorities.899projecttestsPASS. Bothmanifestschecksource/codepinsbefore/after.

49filteredfullhistorycandidates→15PF>1inall6costbranchpaths,9PF>1bothlaterperiods,0PF>1+>=20tradesEACHlaterperiod. PointwiseyearclusterlowerPF>1forASIANPAINT,JINDALSTEL,PNB NOTmultiplicity/postselectioncorrected; notedgeproof. Full15researchlist retainedJSON/CSV, notusedforhistoricalportfoliopicking. Expandingannualselection2016–2026earlierclosedtradesonly:7→52regimestocks;2026PF>1only7of30withtrades,22selectednolateclosedtrades. Stock_wise_results.csv includesall500labels×2arms, allcosts/periods/bootstrapflags/sharedadmissionstatus/sourceflags.

True sharedcash,notstandalonetradesum: initial100000from2016-01-01,allocation25000,4positionsincludingpotentialfrozenclaims,feesfromsharedcash,wholeprior-closequantity,gapreject,capacity,globalopeningexit→entry→intradayphases,delayedstockclockcredits,noBUYretry,noSMA/regimeexitchanges. TrainingPFpriorityuses2000–2015only;alpha/reversealphasensitivities. Control20vsregime7differenttrainingcohorts=>end-to-endpolicies, notisolatedregimeeffect. Sourceboundaryheldclaimwouldlocklastmark+slotwithoutcashreset/fictionalsale;NOlocksactuallyoccurredin36cases. Creditsuseconcatenatedretainedstockdateclockacrossepisodes,explicitmodelsettlementassumption.

CENTRAL_STOP_FIRST_DEVELOPMENT_PF_DESC: controlending67747.83/251closedtrades/DD40.6494%/243capitalrejects; regimeending73138.75/120closedtrades/DD34.3343%/21capitalrejects. RegimeindividualacceptedstockPF: SUNPHARMA1.4244(18trades,+5796.43),INFY1.3068(18,+4009.88),HINDUNILVR.7308(16,-3371.46),SBIN.7262(13,-3422.42),M&M.5181(17,-8008.97),BPCL.3907(14,-10142.05),TCS.3912(24,-13867.54). EndopenM&M/SBIN markunrealized, noforcedsale; closedstockPnLnotendingportfolioPnL. All36endbelowinitial100k. Independentall36audit97308dailycash/unit/equitymarks,12338fees/capacityfills,6198causalsizings,6140tradePnLs/creditdates,486stockPFs,103682nativepositionmarksPASS. Stockaudit31976path/periodstats,11000annualrowsand8000clusterdrawsPASS.

One researchmilestone remains: preregisteredprospectiveobservation.2027–2028reservationinactive—needexplicitactivation/preregistrationbeforestart; nostablepositiveedgeorlivetradingapprovalfromthisstudy. Collection0/4remaining(0%bycount); sourceactions/identitycalendarpublication/survivorship/cost uncertainty retained. DoNOToptimizepastPF, usefullhistory15asifchosen2016, mislabelpointwiseCIas500stockproof, orsumisolatedstockaccountsasportfolio.


## Product milestone1 — unified backend complete

User requested independent implementationworkinparallel. Newmodules backtest_contract/backtest_runtime/product_independent/product_shared/backtest_service andCLI scripts/backtest.py. No globals/SPECmonkeypatch and no edits to sealedresearchcores. Canonicalsingle-experimentSMAconfiguration,INDEPENDENT/SHARED,symbolsORuniverse,dates,fast/slow,cash,budget,brackets,regime,costs,branches,sharedslots/order. Unknown/invalidsettings rejected. Frozenconfig/backtests/datasets/frozen_available_v3.json binds500packetversions. Productbackendstillfrozendata2000..2026-11-30,indexends11-20. Futuredatarefresh=productmilestone2.

Commonversionedrunmanifest/code/inputhashes+contentaddressedID;records,exports,detailledgers,artifactverifiedcompletecache,oldresultsreadablewithrecordedprovenanceafterupdates. IndividualPFfilterswithtradecounts; no universePFselection. Independentstocks1–4workers; sharedscenarioscurrentlyserial/execution_workers1documented. No actualwebsitewireup or durablequeueyet. ExplicitNO_DATA_IN_WINDOW/assetexclusions/errors withUNAVAILABLEPF; tick-incompatibleconfigPARTIALindependentorFAILEDshared notinventedzero. API BacktestService.validate/execute/catalog/get_run/list_runs/stock_rows. CLI catalog/validate/run/list/show/results. Completeoutputs outputs/product-backtests/<run_id>/.

926testsPASS (contract8/runtime5/shared5/service9). Actual500labels:497complete3trustexclusions2991rows;independentreviewall2988comparablestock/path14940arithmeticchecksPASS. Sameuniverseconfigworkers1after4cachehitandidenticalrunID. CustomTCS200k/10k,SMA5/15,SL3%TP7%,HEAVYTARGETFIRST=>62trades/end187987.90. Sharedhistorical7regimestocksCENTRALSTOPFIRSTSYMBOL_ASC=>120trades/end73138.75,all7stockPF/PnLmatchprior. Theseareimplementationchecks,nofittednewedge. Evidence outputs/backend-milestone-1/verification.json+independent_parity_review.json;manualdocs/UNIFIED_BACKTEST_BACKEND.md.

PRODUCTmilestones4remaining:2data-refreshintegration(next),3durablebackgroundjobs,4resultswebsite,5releaseverification. RESEARCHmilestone1remainingprospectiveobservationseparateandinactive; doesnotblockhistoricalproduct. Collection0/4remaining(0%bycount), uncertaintiesretained.


## Product milestone2 — data-refresh integration complete (26December2026)

Userauthorizedparallelindependentwork. Newrefresh_sources.py(4tests),refresh_publish.py(7tests),data_refresh_service.py+versioned_benchmark.py/root7integrationtests. ActualpublicNSEfetch through2026-12-25 approvednetworkafterinitialsandboxDNSfailure:9000stockrows(18dates×500),65actionrecords(30dayoverlap),23Nifty50closes,20SUCCESSreceipts/1Dec25archive404. Rawcapturespreserved,all45000OHLCVfieldsnativeverified. Sourcecalendar404NOTholidaycertification. ImmutablepublisherpreservesoldSQL/raw/events/versions,quarantinesconflicts,keepsUNKNOWNactionboundaries,benchconflictsblockaffected200closewindows. Rawbundle ishashcheckedANDreparsedbeforerootservicepublishes. NoPG/Kiteprivatecredentials.

Activeprofile data/backtest_refresh/datasets/50f9e98526cf8bbbcd9749550ed2a653f0eabed1ba12ce9ca9247dd5d920a003/profile.json,IDNSE_REFRESH_50f9e98526cf8bbbcd9749550ed2a653f0eabed1ba12ce9ca9247dd5d920a003,sha f027ad57747150449964d36df5ae527962422d36e669bb88a8a50721de64c50c. Latestobservedstock/indexDec24;retainedpreparedobservations2000219. LatestUSABLE495Dec24,BOSCHLTDDec22(compoundsplitbonusDec23tworows),OLAELECOct12(rightsOct13postsegment51<52),3RRtrustsnone. Sourcequoteslatest24arekeptandfreshnessLATEST_AVAILABLE_BEFORE_REQUEST truthfulthrough25. Publication507dependencyhashes/500packetchecks/0duplicatedatesPASS. ReplayidenticalbundlecachedsameID,new_source_versions_published_this_attempt0; parent-delta-summary9000notrepeatedinsertion. Old8profile/runartifactsunchanged/readable.

BacktestService defaultsactivepointer withSHAguard; --dataset-profile selectsoldversion. normalize_spec/spec_hash/registryselectedavailable_enddynamicwitholddefaultboundpreserved. NEWversioned_benchmark loaderbindsselectedprofile; ORIGINALregime_filter.py restoredexactoldSHA (do notchangesealedresearchloader). Publicationpinsboundinnewruns. Activepointeratomic+parentCAS,allfail/nochangecannotadvance. CLIbacktest.py refresh/datasets/refresh-status plus--through/--bundle/--no-activate/--dataset-profile. Synchronousone-shotonly; durablejobsnotyetbuilt. Sourceprofilemembershipfrozenparent500, notautomaticcurrentconstituentreconstitution; incrementaltailnotfullpricecorrectionsweep; actions30dayoverlapnotcompletenessproof.

944testsPASS; freshNIFTY50SMA200CENTRALSTOPuniversebacktest497COMPLETE3trustexcluded/501stockpathrows/endDec24. Independent500detailledgers92newperiodbuys/nativeopens+priorbullishgatesPASS. OldversionbackendsstillboundNov30; freshboundDec24. Sourcepublication/historyeconomiccontinuity/costassumptionsremainreview. Evidence outputs/refresh-integration/verification.json,freshness.csv,independent_audit.json and docs/DATA_REFRESH_INTEGRATION.md.

ThreePRODUCTmilestonesremain:3durablebackgroundexecutionNEXT,4resultswebsite,5releaseverification. OneRESEARCHprospectivemilestoneseparate/inactive. Collection0/4remaining(0%bycount), notcompletehistory. No automaticprospectiveactivation or liveorders.


## 27 December 2026 — user-authorised native Kite collection

The user authorises collection for all 500 current frozen constituents using native five-minute candles for intraday and daily candles for delivery. The earlier pause is superseded. Routine one-minute collection is excluded; pilot flags remain. Use one shared rate limiter across parallel workers and preserve provider prices and per-request provenance. Collecting data does not activate a backtest dataset, authorise strategy runs, or establish historical intraday eligibility. See KITE_NATIVE_COLLECTION.md. At setup completion the collector awaits fresh local Kite login; do not report an active pull before authenticated requests are observed.


## 27 December 2026 — conditional analytical publication, no execution activation

Completed user-authorised priorities1–2 using the pre-assessment frozen Kite quality policy. Publish two immutable analytical profiles after full native-source checks and independent output reconciliation. Usability is single-timeframe and conditional: exclude invalid/conflicting data and strict incomplete/nonstandard intraday sessions; retain all raw sources and unresolved basis/identity/action/calendar flags. Known rights/merger/demerger and missing/excluded sessions reset windows. Identical daily copies may be deduplicated only with an audit. Do not fit price corrections, rerun strategies or change the existing raw-NSE execution dataset. Next work is an explicit adjusted-analysis/raw-execution adapter, not automatic execution admission. Evidence outputs/kite-quality-20261227/REPORT.md.


## 27 December 2026 — daily research delivery adapter, frozen before runs
Use only exact session intersections of published Kite daily usable windows and existing raw NSE execution episodes. Kite adjusted closes supply SMA features only; raw NSE OHLCV, unit events, sizing, fees and fills remain unchanged. Reset at either source window boundary or missing row; never forward fill. Retain all uncertainty, retrospective adjustment and membership flags; no strict causal certification or edge claim. Existing active raw dataset stays selected. Publish a separately selectable content-addressed profile and run unchanged baseline integration diagnostics without parameter search.

Daily delivery adapter outcome: explicit selectable profile published; full independent join replay and unchanged baseline integration succeeded without changing the raw default. Keep retrospective adjustment/cross-provider and execution certification flags. Next engine extension is native five-minute cash intraday execution; three existing product milestones remain. See outputs/daily-delivery-20261227/REPORT.md.

## 27 December 2026 — intraday engine contract frozen before outcome runs

Implement a separate five-minute cash intraday long/short engine and explicit CLI route. Keep existing delivery runtime and raw active dataset unchanged. Frozen policy `config/intraday_policy_v1.json` and cost anchor `config/intraday_cost_anchor_v1.json`: fixed20/50 SMA,100k independent stock/path equity,25k entry ceiling,5%stop/10%target, daily reset/next-bar orders, last entry14:55, scheduled manual flatten15:10, adverse10bp/tick hypothesis, STOP_FIRST/TARGET_FIRST paths, long-only/short-only/combined books. No parameter search.

Data are not certified raw historical execution prices. Conditional EQ research hypothesis may simulate only complete published sessions whose five-minute OHL independently match raw NSE daily OHL within0.05; known daily/intraday discrepancy dates blocked, no fitted factors. Same-day full-session gating is retrospective selection and MUST remain flagged; no ex-ante eligibility or clean OOS claim. Strict mode requires dated permission evidence and otherwise blocks. CurrentBE/RR excluded. Previous-bar volume caps entries; exits remain explicit liquidity hypotheses. Zero-volume/single-price mandatory exit cannot be fabricated: unresolved claim locks subsequent account simulation. Current Zerodha tariff rates frozen as a constant historical modeling scenario, not false historical fee reconstruction. No live orders, options or provider-price rescaling.

Intraday extension outcome: implemented and executed the frozen conditional hypothesis with no outcome-driven tuning. All 500 processed in four workers; source gate rejections and 188 unresolved paths retained. Independent full-session gate/recorded trade replay and 980 tests passed; strict permission mode refuses missing evidence. Remains retrospective conditional research, never clean historical execution admission. Three product milestones remain, reliable jobs next. Results: outputs/intraday-engine-20261227/REPORT.md.

## 28 December 2026 — reliable background job contract, frozen before diagnostics

Implement a separate durable SQLite-WAL queue and isolated runner around existing delivery/intraday calculation functions, without editing sealed research or changing economic strategy parameters. Pin backend manifests and explicit data profiles at submission; worker count is operational, not economic. One local coordinator owns the queue (OS lock), running at most one job with four independent stock workers; shared cash is one atomic portfolio task, restarted as a whole if interrupted. Independent task receipts are committed only after durable checksummed files; restart/resume reuses verified completed stocks and never replays their ledger twice. Cancellation kills only the isolated job process group and preserves committed checkpoints. Worker death recovers unfinished tasks, with attempt history and owner fencing. Changed pins or corrupted checkpoints block instead of silently changing inputs. Processing errors remain failures, distinct from conditional data exclusions or unresolved economic claims. Publish final backend-compatible results atomically only after all tasks and final pin checks. Preserve existing flags, old outputs, active source selections and economic run IDs. Add CLI, Python service and bounded localhost API using the site's existing token/origin protections; no new results UI in this milestone. Verify checkpoint/resume, cancellation, process death, deduplication, input/artifact tamper and synchronous numeric parity, plus real-data parallel diagnostics. Next milestones after successful completion: results website and release verification (two remain). No live orders or source repairs.

Background execution outcome: all three engine/mode cases published through the queue with original backend IDs and exact ledger/metric parity. Real process-death/cancellation tests reused only committed stocks, with 500 unique intraday commits and no duplicated accounts. Independent storage/API checks and 999 tests passed. Existing unresolved flags remain; no research inputs or strategy changed. Worker is left running locally; restart recovery requires starting the coordinator again after machine/process shutdown, not an installed OS auto-start service. Product milestone3 complete; two remain, results website next. Evidence: outputs/background-jobs-20261227/REPORT.md.

## 28 December 2026 — results website contract before implementation

Build a table-led results UI and read-only inspection adapter over durable jobs. Reuse published stock/path metrics; do not recompute, tune or relabel historical qualification. Preserve all exclusions and unresolved accounts, and exclude unresolved claims from numeric PF screens. Use exact run/path identities, explicit sample counts, source dates and account scopes. Delivery independent episodes must not be presented as one equity portfolio; plot labeled cumulative closed-trade P&L with open claims excluded. Comparisons are descriptive and flag configuration/timeframe/capital differences, never fresh out-of-sample evidence. Provide bounded trade/flag inspection, filtered CSV exports, authenticated job launch/control and non-overlapping progress polling. Keep existing research/data pages, economic code, source selectors and queued job manifests unchanged. Verify backend metrics/filters/ledger normalization and browser desktop/mobile behavior independently. After this milestone, release verification remains (one product milestone); unknown data quality remains a separate visible exception queue.


## 28 December 2026 — results website verification outcome

The results website is complete at http://127.0.0.1:8521/?view=results. It displays saved individual-stock PF, closed-trade counts, net P&L, source coverage, exclusions and unresolved claims; includes search, PF/sample filters, sorting, trade ledgers, cumulative closed-trade P&L, descriptive run comparisons and filtered CSV exports. Launch, progress, cancel and resume use the durable queue. Economic calculations and frozen source selectors are unchanged.

All 1,011 tests pass. Independent live HTTP verification covers four published jobs, 15 paths and 22 stock detail views: original source fields match exactly, CSV filters/order match the table, ledger totals reconcile and unresolved accounts cannot pass PF screens. Forty-one original source/code/policy pins remain unchanged. Desktop and 390px mobile checks passed; actual browser cancellation/resumption completed a RELIANCE operational run, and identical form submission reused it.

The main combined stop-first intraday view retains 500 stocks: 453 complete conditional accounts, 41 unresolved accounts and six exclusions. All intraday directions/branches retain 188 unresolved paths across 42 stocks. Delivery retains three trust exclusions. Retrospective session/OHL selection, uncertain price adjustment basis and historical shortability remain visible limitations. No new strategy selection, optimization, OOS certification or edge claim.

One product milestone remains: release verification (startup/recovery, reproducibility and backups). One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by milestone count), not a percentage of clean history.

Guide: docs/RESULTS_WEBSITE.md; evidence: outputs/results-website-20261228/REPORT.md. New read-only results_reader.py and results UI must not mutate economic source metrics. Backend/API/UI tests run independently; release milestone remains open.


## 28 December 2026 — release verification contract before checks

Verify the existing local research product, without changing strategies, source qualification or original economic/job pins. Independent work lanes: HTTP cold-start/shutdown/security/error states and component restart; fresh computation in a separate queue against frozen stored inputs with exact stock/path/ledger parity; verified local backup and isolated restore of code, data and historical outputs. Use an explicit backup exclusion list for runtime locks/logs/bytecode and this release's changing working directory; SQLite files must use online backup, not raw WAL copies. Preserve the production queue and published experiment IDs; keep original source selectors unchanged. Exercise refresh failure/replay in synthetic isolated fixtures rather than fetching or advancing real sources. Cold-start checks may briefly restart the authorized local site and idle coordinator, restoring both before completion. No broker API requests, orders, parameter search or data repairs. A local same-disk restore drill does not establish off-device disaster recovery or physical power-loss safety. All results remain conditional research with unresolved claims and data flags. Complete the final product milestone only after the actual checks pass; otherwise record concrete remaining blockers.


## 28 December 2026 — release verification outcome

Release verification passed for the local research product: cold startup/recovery, source/result reconciliation, fresh and restored-input calculations, request boundaries and backup/restore. All 1,018 tests pass. Four production experiments and every original source/calculation pin remain unchanged. The site is running at http://127.0.0.1:8521/?view=results.

**Zero product milestones remain.** One prospective research milestone remains separate and inactive. Collection milestones: 0/4 remaining (0% by count), not historical-data cleanliness. Intraday still has 188 unresolved paths across 42 stocks; its main path retains 41 unresolved accounts and six exclusions. Delivery retains three trust exclusions. This is conditional research, with no new edge or certified historical-execution claim.

Evidence: outputs/release-verification-20261228/REPORT.md. Accepted scopes: local Linux/Python3.14 operation, four unchanged published jobs, 1,018 tests, exact source/API checks, 17-task fresh and restored-input parity and 133,686-file backup/restore. Original-project file access was denied during restored computation. This is same-disk logical recovery, without physical-power-loss/off-device/original-directory-swap certification. Added backup utilities and corrected stale Dashboard labels only; all 41 original economic/source pins match. Two harness setup attempts are retained separately and do not represent new strategy variants. Zero product milestones remain; one prospective research milestone remains inactive.


## 28 December 2026 — four-arm trend experiment frozen before new outcomes

User authorized the four-arm daily-delivery trend comparison and earlier-only stock selection, independent parallel work, stock-wise results and retained flags. Frozen contract: config/research/four_arm_trend_v1.json. Keep existing daily research signals/raw-NSE execution,20/50SMA,25k entry,100k independent episode cash,5%stop/10%target,CENTRAL/STOP_FIRST costs/fills. No economic core edits, grid search, fresh OOS claim or live orders. Four arms share known market/sector coverage: baseline,market only,sector only,both. Market is previous completed Nifty close>SMA200. No verified historical sector index/membership data is stored; sector is explicitly a current-industry leave-one-out equal-weight peer proxy,20benchmark-observation return,positive and>Nifty return,min3peers and25%ofcurrentmappedpeers,exact endpoints in one episode,no filling. Current labels/provider adjustment history remain retrospective flags. Keep original unfiltered saved daily result as coverage diagnostic,not a fifth arm. Annual Jan1selection2016..2026 uses only earlier completed same-arm trades,PF>1/min20,excludes already-known unresolved episode positions; then actually resimulate an annually selected entry book with exits unchanged and no pre2016positions. Existing independent episode resets remain conditional, not shared cash or economic continuity certification. Retain absent/no-trade/small-sample/all flags and full attempt register. Five-phase research campaign follows the prior recommendation: four-arm comparison; earlier-only selection; simple mean reversion; chance/robustness/shared-capital confirmation; prospective observation. Only the first two are authorized in this run. After both complete, three research campaign milestones remain; product milestones stay0, collection0/4remaining(0%bycount).


## 28 December 2026 — four-arm experiment outcome

Completed500stocks/fourarms and actualearlier-onlyselectionbooks:4000primaryrows,4008allpaths,22000annualselectionrows. All1030tests and independent all-stock source/gate/selection/accounting checksPASS; original41source/economic/jobpinsunchanged. No selected-policy stock has completePF>1and20closedtrades; combinedfilterselected3before2026andonly2had2026closedpolicytrades. Do not infer edge or filter superiority from candidate counts. Retained852primaryboundaryclaimrows/139stocks plus3trustexclusions. Currentsectorproxyandotherdataflagsremainreview. Failedserializationattemptretained; onlyoutputconversionchanged,noeconomictuning. Publishedread-onlyreport/exports at /research/four-arm-trend; originaldurablejobsuntouched. Reportoutputs/four-arm-trend-20261228/REPORT.md. Three research campaign phases remain(simpleMR,chance/robustness/sharedcapital,prospectiveinactive),product0,collection0/4remaining(0%bycount).


## 28 December 2026 — simple mean-reversion experiment frozen before outcomes

User authorized one simple mean-reversion experiment, parallel independent work, retained unresolved flags and stock-wise results. Frozen policy config/research/mean_reversion_rsi2_v1.json: daily long-only RSI(2) pullback, Wilder smoothing seeded from the first two price changes; zero gain/loss gives50, no loss with positive gain gives100. After201completed closes, RSI crosses from>=10to<10and stock close>SMA200; buy next observed open. Close>SMA5 creates next-open mean-reversion exit, with exit priority if both conditions coincide. Existing stops5%/target10%,25kentry,100k independent episode cash,CENTRAL/STOP_FIRST charges/slippage/capacity/settlement model unchanged. Retain alternativeLOW separately, no forced final liquidation, no holding-time optimization, no market/sector filters or parameter search. Use frozen hybrid Kite daily signal/NSE raw execution packets, so retrospective provider adjustments/current universe and historical source/action clocks remain flagged. Original SMA economic cores and four-arm results must remain untouched. Reuse the annual earlier-only PF>1/min20closed/no-prior-known-boundary rule and actually resimulate selected entry books from2016; existing positions retain normal exits through deselection. One hypothesis across500stocks; full experiment register, no freshOOS/adjusted significance/edge claim. Work lanes: parallel stock computation, independent source/signal/selection/accounting verification and tests. After this third phase completes, two research campaign milestones remain: chance/multiple-testing/robustness/shared-capital confirmation; prospective shadow observation(inactive). Product0remaining;collection0/4remaining(0%bycount).


## 28 December 2026 — mean-reversion outcome

Single fixed RSI2 rule completed500stocks in24.8seconds with4workers;1000primary/1002allpaths and5500annualselections. All1042tests and independent all-stock source/RSI/clock/earlier-selection/ledger auditsPASS. DescriptivepolicyPF>1/min20 candidatesAEGISLOG1.05/24,MUTHOOTFIN1.26/44,NEULANDLAB1.15/32; their2026PF/counts.87/7,3.92/6,.38/8 showlimited/unstablelater evidence. Of21selectedbefore2026,20tradedand3PF>1in2026. Keep all500stock outcomes and113shadowboundaryclaimrows/101stocks; selectedbook0realizedclaims doesnotresolvehistoricaldata. No strategy tuning, economiccore/source changes, pooledPF, freshOOS/adjustedsignificance/sharedcapital/edge claim. Old41pins/four-armoutputs preserved. Read-onlyresults at /research/mean-reversion. Two research phases remain(chance/robustness/sharedcapital;prospectiveinactive),product0,collection0/4remaining(0%bycount).


## Research confirmation complete — 28 December 2026

User authorized parallel chance/multiple-testing/cost/shared-capital confirmation and a one-page project report. outputs/research-confirmation-20261228/REPORT.md,one-page-report.pdf,receipt.json;live/research/confirmation. Fivefrozenarms×500×2books=5000conditional annual net-R bootstrapcomparisons(199999seededresamples);37rawp<=.05,zeroHolm/BHpasses. No calibratedpostselection/projectwide/freshOOS/edgeclaim. Null doesnotrefitselection or resimulatepricepaths;30rowsincludeunsupportedcalendaryears;partialyearsremainuncertified. Numericaloptionalruntimepinned,productstdlibcoreunchanged.

ActualCENTRAL/HEAVYcostresimulation10000primary/10020allLOWrows;allCENTRALstocks/books/pathsreproduceoldPF/trades/PnL/claims. LockedCENTRALannualadmissionsnotreselectedunderHEAVY. ThreeMRcandidatesfailHEAVY(AEGISLOG.5265/24/-6911.08,MUTHOOTFIN.4600/44/-10933.18,NEULANDLAB.5740/32/-5859.68). No selectedarmcompleteHEAVYPF>1/min20. HEAVYjointstressnotfeesalone. Retain1948costclaimrows.

20genuinesharedcases(5arms×2costs×ASC/DESC)10000stockrows,100ksharedcash/25kentry/4slots/no borrowing/5%stop10%target. AnnualadmissionfromearlierCENTRALshadow,actualcashcompetition,noepisodecashresets. Existingcoreonlysymbolpriority;nodynamictrainingPFrank,NATIVEsharedLOWonly. CENTRALASCendingreferencestockaccounts:BASELINE87088.06with47437.80locked/MARKET89460.21with25929.60locked/SECTOR77726.66/BOTH99775.76/RSI38239.37. HEAVYRSI27570.57. SharedMRcandidatePF/tradesAEGISLOG1.0095/11,MUTHOOTFIN.7541/20,NEULANDLAB1.8821/14;STLTECH1.00176/21onlysharedCENTRALmin20pass,butnotrobustedge.12sharedlockedclaimrowsacrosscases,notresolvedvaluation.

Independentrootaudit10020costpaths/95174closedtrades,20sharedcases/1359trades/54420marks,all5000multiplicityvaluesandallsharedentrypermissionsPASS;55oldsource/economic/researchreportpinsunchanged. Chanceaudit1000sourcefiles/47423RrecordsPASS;sharedaudit2738fillsPASS. Defaultsuite1055tests:1051pass4optionalnumericsskipped;separatenumerical6PASS. Firststartupforkserverandnumpydependencyfailurespreserved;notnumericaltuning. No parametersearch,winnerdeployment,prospectiveactivationororders.

One research milestone remains: prospective shadow observation INACTIVE. Need freeze untouched future paper protocol/successandfailurecriteria before observation;no automatic promotionoflosingrules. Product0remaining,collection0/4remaining(0%bycount),notcleanliness. Do not reopen exhaustive data gates as prerequisites. Historical flagsandpriorresultspreserved.
