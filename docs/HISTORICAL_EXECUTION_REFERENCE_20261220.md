# Historical execution references and the path to strategy research

Completed 20 December 2026. This run collected and verified a reference evidence pack: **18 primary source bodies, four scoped reference terms, and 757 passing project tests**. Actual fills and all-in historical execution remain unadmitted.

## How many steps remain?

We are already working on research milestone 1, historical data readiness. The four research milestones are not all waiting to start. There are **two prerequisite work packages remaining before the first real-data baseline strategy backtest** for the bounded RELIANCE scope:

| Package | State | Completion requirement |
|---|---|---|
| 1. Historical rule evidence and unresolved-assumption inventory | Completed this run | Preserve source-qualified rules, their scope and remaining unknowns |
| 2. Bounded execution integration and uncertainty scenarios | Pending | Bind applicable fee/tax classification, rounding/aggregation, tick, clearing/delivery, liquidity and conflict policies; keep unsupported terms explicit |
| 3. Independent admission audit and frozen baseline input contract | Pending | Check accounting, causality and execution together; authorize only the scope the audit actually supports |

This is a fixed count of work packages, not two tool calls, chat turns or a time estimate. Package 1 is complete as a reference inventory; it does not mean all execution terms have been certified. Remaining evidence gaps live explicitly in package 2. The audit must not convert assumptions into strict historical certification or pass merely to advance the count.

The four research milestones remain: (1) historical data readiness/economic-window release, active; (2) fixed baseline strategy; (3) walk-forward/leakage validation; (4) robustness/reporting. Completing the two packages is the route from the active first milestone to bounded baseline research. Wider-universe/full-history claims remain separate.

## Source-supported findings

| Reference | Scope and bounded finding | Important exclusion |
|---|---|---|
| Delivery company-share STT | 0.125% on each side for the reviewed 2007–30 June 2012 interval; 0.1% on each side from 1 July 2012 through the reviewed 2019 horizon | Actual delivery category; not automatically an intraday or same-day bracket-exit tax rate |
| Zerodha delivery brokerage | Zero component from 1 December 2015 for retail individual actual-delivery transactions, bounded here through 2019 | Not non-individual accounts, intraday, pre-December-2015 coverage or all other charges |
| Base NSE normal-EQ settlement regime | T+2 working-day rule supported for the 2007–2019 review scope | Not two price bars or calendar days; not cash usable before the T+2 open |

The STT packet uses two CSE historical notices and seven NSE circulars. The 2013 NSE table separates company shares from equity-oriented fund units; the fund rate changes were not applied to RELIANCE. These are source-bounded reference intervals, not proof that every possible legislative or security-specific exception is absent. [2006 CSE notice](https://www.cse-india.com/upload/CSE%20Notices%20%26%20Circulars/2006/Notice300506_1.htm), [2012 NSE circular](https://nsearchives.nseindia.com/content/circulars/FATAX20990.pdf), [2013 NSE circular](https://nsearchives.nseindia.com/content/circulars/FATAX23500.pdf).

The broker-owned 2015 announcement identifies the waiver date and retail-individual restriction; a later broker statement corroborates continuation. The captured page has later modification metadata, so no original historical webpage version or decision-time publication receipt is certified. The 2022 broker retrospective places its start in 2010; no Zerodha rate was projected into 2007. This brokerage reference is not a silently selected broker model for the whole study. [2015 announcement](https://zerodha.com/z-connect/general/zerodha-going-zero-brokerage), [later corroboration](https://zerodha.com/z-connect/business-updates/big-savings-with-zero-brokerage), [broker retrospective](https://zerodha.com/z-connect/general/12-years-of-zerodha).

Settlement evidence comprises six primary bodies: 2003 and 2005 SEBI circulars, an NSE 2004 report, NSE 2008 procedures and the later SEBI transition boundary. Published working-day and pay-out roles are distinguished from client cash availability. The packet does not freeze the 2003 clock times across the entire later interval or construct any release-date calendar. [SEBI introduction](https://www.sebi.gov.in/legal/circulars/mar-2003/circular-no-19-calendar-for-the-implementation-of-t-2-rolling-settlement-w-e-f-april-1-2003-_15830.html), [2005 amendment](https://www.sebi.gov.in/legal/circulars/sep-2005/revised-activity-schedule-for-t-2-rolling-settlement_8381.html), [NSE 2008 procedures](https://nsearchives.nseindia.com/content/circulars/cmpt11274.htm).

## What was implemented

A reusable source-qualified reference lookup validates bounded intervals, exact category/account scope, source hashes and locators. Unknown dates/scopes remain REVIEW; they never become a zero charge. Overlapping terms and invalid rates are refused. Partial component coverage never becomes a complete executable fee schedule.

The catalog records two delivery-STT intervals, one scoped zero-brokerage interval and one nominal settlement regime. For the reference Zerodha retail delivery account scope, earlier dates still lack brokerage coverage; later dates still lack exchange, regulator, indirect-tax, stamp and DP coverage. Contract-note aggregation/rounding and actual delivery classification remain unresolved. The catalog is deliberately separate from the synthetic cost adapters and does not bypass historical execution guards.

No strategy, historical trade, fill, client-cash release mapping or adjusted price series was created.

## Parallel checks and preservation

- **757 tests passed**, including eight new interval, boundary, missing-component, account/category and settlement-role tests.
- STT packet: **22 checks**, nine native source bodies, relevant PDF-page visual review and immutable replay.
- Settlement packet: **14 checks**, six native source bodies, PDF visual review and deterministic replay.
- Brokerage packet: **12 checks**, three native source bodies and capture-ID/hash verification.
- Final independent combined review: **28 checks**, including all 18 native hashes, four intervals, source-reference membership, scoped zero brokerage, remaining unknowns and the step-count plan.
- Root verification checks boundary dates, source hashes, code/output pins and missing-fee behavior. The first review verification is preserved; final verification v2 binds the completed 28-check review.

The native source bytes and retrieval metadata are preserved locally. One empty CSE response and the timed-out NSE tick-circular attempt are recorded as failed evidence, not used as support. No alternate URL was silently substituted into a successful-source claim.

The frozen market database, old price/source versions, known issue registry and old availability ledgers remain unchanged. Warehouse counts remain **4,834,412 observation source versions / 18,361 registered sources**. The 18 new reference bodies are local evidence artifacts, not new stock-price observations or warehouse imports.

## Remaining work inside package 2

1. Finish a bounded historical or explicitly modelled cost specification: broker/account scope for uncovered dates, exchange/regulator charges, service-tax/GST periods, state-dependent stamp duty, DP frequency, delivery classification and contract-note rounding/aggregation.
2. Bind tick, clearing-calendar, cash/security delivery and liquidity/capacity policies to the actual execution handoff. A timed-out tick-source retrieval does not establish a historical tick schedule.
3. Carry the unresolved 2017 LOW conflict, calendar question and conditional historical-information assumptions into predeclared scenarios where applicable. Do not repair prices or choose a favorable scenario after seeing returns.

Generic simulation needs public evidence plus explicit hypothetical delivery/reuse policies; it does not automatically require private-holder records. Actual custody reconciliation remains outside this project task.

## Artifacts

- [Reference terms](../outputs/historical-execution-20261220/combined/reference_terms.json)
- [Partial cost coverage](../outputs/historical-execution-20261220/combined/cost_coverage.json)
- [Fixed prerequisite plan](../outputs/historical-execution-20261220/combined/prerequisite_plan.json)
- [Combined source proof](../outputs/historical-execution-20261220/combined/source_proof.json)
- [Final verification v2](../outputs/historical-execution-20261220/final_verification_v2.json)
- [Independent final review](../outputs/historical-execution-20261220/settlement/final_reference_review.json)
- [Extended registry](../outputs/historical-execution-20261220/input_registry.json)

**Remaining: two prerequisite packages before bounded baseline testing; four research milestones, with the first already active. Collection remains 0 of 4 scoped milestones, 0% by milestone count—not missing-history or effort percentage.**
