# Parallel collection batch2 — 3 December 2026

Completed four bounded collection queues: GVT&D identifiers/actions, Elecon/Timken identifiers/actions, cached BSE marker-row inventory and Hindustan Zinc exchange availability. Only public collection, evidence parsing and storage changed. No readiness audit, strategy or backtest ran.

## Collection results

| Measure | Result |
|---|---:|
|New standalone literal-marker quote variants|4,792|
|Verified source/code/date groups collected|2,396|
|BSE request codes / cached CSVfiles|147 /237|
|Marker-labelled series touched|294|
|New native evidence captures|14|
|New registered source payloads, including derived policy|15|
|Unlabelled schema exceptions retained|187date groups /374rows /4files|
|Hindustan Zinc availability exceptions explained|919|
|Unresolved availability cases after classification|18,026 across112stocks|
|All original working reference cases retained|18,945|
|Ordinary stock prices filled/recovered|0|

The4,792quote variants come from already preserved native BSEfiles and are now normalised into separate literal @/UNMARKED series. These are not ordinary NSE/BSEgap repairs. Current publisher legend explains @ as physical form, but does not certify its2001publication semantics; blank form remains unknown. All14native CSVcells, headers, source line/hash and unknown historical identifiers survive. Request codes are explicitly labelled as request parameters rather than native historical security identifiers. Four13-column files contain no marker field: no blank column, preferred quote or physical/demat classification was invented for their374rows.

## New dated evidence

**GVT&D.** Original26June2008NSEpress release admits AREVA/INE200A01018 effective30June. Issuer2009report later distinguishes BSEphysical22275/demat522275 and ISININE200A01026. NSEactionAPI confirms5-for-1split ex22October2008, revised record31October2008. SEBI16February2000AnnexureB GEC ALSTHOM entry schedules institutional dematerialisation26June2000; it does not independently establish the issuer's retrospective all-investor claim. Earlier675working NSEdates are preserved; the1,454reference cases stay open.

**Elecon and Timken.** Primary Elecon admission effective29September2006 uses oldISININE205B01015;2006–07issuerreport has intermediateINE205B01023, different from currentmaster..031. Reports distinguish physicalBSE5700/demat505700. NSEAPI split ex17October2006 is separate from record26October; issuer's effected26October wording is not used as trading ex-date. Its returned faceVal1 is preserved as API metadata, not a2006face-value fact; the split declaration says₹10→₹2. Timken's original admission effective6February2007 and a2009issuer code anchor were captured. Existing ordinary price/identity questions remain qualified.

**Hindustan Zinc.** [NSE10February2003notice](https://nsearchives.nseindia.com/content/press/10022003.pdf) announces withdrawal from Permitted to Trade effective1April2003 and names Hindustan Zinc. [NSE20November2006notice](https://nsearchives.nseindia.com/content/press/20112006.pdf) announces HINDZINC/INE267A01017admission effective21November2006. BSE-hosted2005issuerreport corroborates BSE-only listing. All919reference cases lie in2003-04-01..2006-11-20; stored NSEquotes inside that interval are0, with adjacent observations31March2003/21November2006. A separate agent independently checked notices, exact case counts, boundaries and issuer context; critique is persisted.

These919cases now have disposition DOCUMENTED_NSE_PERMITTED_DEALINGS_WITHDRAWAL_INTERVAL. They remain in the full ledger as explained availability exceptions. No quote was recovered, deleted or imputed. The withdrawal is an announced effective boundary and the later admission is the next documented boundary; exhaustive supersession/allpossible-segment review and old/currentISINcontinuity remain unverified. This is not backtest admission or universal historical completeness. Active availability requests decrease18,945→18,026;919explained+18,026active=18,945retained. Earlier/pre-2000archive cases remain preserved separately.

## Verification and storage

**383tests passed.** New tests cover withdrawal interval endpoints, issuer isolation, duplicate-case rejection, evidence requirements and split-subject variants without treating current APIfaceVal as historical face value. Prior parser output for existing supported subjects remains unchanged.

Independent checks verified237native CSVhashes, all67,088raw cells and38,336numeric cells,14new evidence captures and4,792exported rows across294series. Full prior4,829,472quote-version fingerprint remains `33f87970ddf5ab78e036973bda92af75c84436fc6aba64ed7a09011750012230`; no prior quote changed. New full4,834,264version fingerprint: `a1a00ccbf0831fd7d69d2e6a2c55ec253aae0413704eeed696bfd85da6c168ed`. Offline replay inserted0versions.

Warehouse now has **4,730,631archived distinct observations**, **4,338,557working observations**, **18,297sources**. Ordinary populated NSEstocks remain500; current official universe records remain501including the unpriced placeholder. Macro/index ranges and raw corporate-action price bases remain unchanged.

## Current artifacts and next work

outputs/parallel-collection-b2-20261203 contains isolated gvt/, elecon_timken/, markers/, hindzinc/ evidence and failures; collection/{baseline.json,native_source_manifest.json,prior_series_metadata.json,result.json}; validation.json; tests.log; offline-replay/result.json; and normalized_split_evidence.json. Active availability requests: **active_gap_worklist.json**. Full919explained/18,026active ledger: **working_availability_ledger.json**. Independent critique: markers/hindzinc_review.json. Older18,945case scope inventory remains a frozen historical input.

Next: use the updated18,026case queue; retain the187marker-schema exceptions for further definition evidence; prioritise other dated permitted-dealings withdrawals/admissions and earlier security identifiers. Do not automatically generalise Hindustan Zinc's interval to other issuers. Readiness remains gated until collection scope is dispositioned and immutable audit inputs are frozen.

**Remaining collection milestones:1of4=25%by milestone count.** Remaining missing-history/effort percentage is unquantified. Four research milestones remain deferred.
