# Strict endpoint-input gate audit — 16 December 2026

Three parallel workstreams examined primary action coverage, listed-equity continuity and a reusable endpoint-only input contract. The work targets an explicit multi-year candidate rather than repeating an unchanged whole-universe raw audit. It does not shorten the stored history or run a strategy.

## Candidate and outcome

The predeclared candidate is NSE RELIANCE ordinary fully paid equity, requested 1 January 2007 through 31 December 2019. The source-observed boundaries are **2 January 2007** and **31 December 2019**. This retrospective complexity-isolation interval follows the separate 2006 demerger requirements and precedes the 2020 rights issue; it includes the 2009 and 2017 bonuses. It was declared before computing any result. No returns were computed, so it is not a performance-selected sample or a causal strategy universe.

The requested profile prepares two native CLOSE observations and implemented unit changes, excluding cash distributions. It does not exclude unknown non-cash shareholder claims, certify a complete daily path, calculate total return or imply holder sellability.

| Requirement | Result |
|---|---|
| Exact native endpoint CLOSE observations | Verified against source archive rows |
| Original blank native ISIN at first endpoint | Preserved; not filled from current identifier |
| Primary period endpoint listed ordinary-equity class bridge | Supported, with intervening coverage condition retained |
| Implemented 2009 and 2017 bonus rules | Verified; both declare two total units per eligible old unit |
| Full-interval historical economic continuity | REVIEW |
| Complete applicable held-unit and non-cash-claim coverage | REVIEW |
| Strict candidate state | **REVIEW — not released** |
| Implementation tests | **604 passing** |
| Native sources and attribution independently checked | **12** |

There are no source-integrity blockers in the prepared candidate. Two coupled documentary requirements remain: full-interval economic identity and held-unit/claim coverage. The lack of that evidence is not converted into a statement that no other claims existed.

## Field-specific endpoint integrity

The native endpoint closes are 1280.9 on 2 January 2007 and 1514.05 on 31 December 2019. Each value was checked against an exact NSE archive member and CSV line, its raw ticker/series, date and preserved source hash. The contract binds raw ticker RELIANCE and series EQ to the requested series; a valid quote for another security cannot be substituted.

The first endpoint's raw ISIN is blank. Primary issuer disclosures from the 2006–07 period and 2018–19 report support the listed ordinary fully paid FV10 class bridge. This source-backed endpoint bridge is retained as a partial fact; it does not independently establish every intervening economic event. The raw identity packet remains frozen, while the strict normalized identity assertion stays REVIEW pending the intervening coverage join.

The known 10 July 2017 LOW conflict remains unresolved and globally unwaived. CLOSE-only endpoint preparation does not require that LOW or the intermediate day's quote. This scope decision is retained alongside the conflict; it does not repair, delete or approve the LOW for an OHLC/daily-path study.

## Actions and coverage

Primary issuer documents establish the two implemented bonus unit rules, with distinct ex, record, allotment and dealing roles retained. The action inventory uses the source ex-dates of 26 November 2009 and 7 September 2017 for the implemented unit schedule. Allotment and trading dates were not substituted as price-unit dates. Ordinary eligible-holder scope and the issuer's subsidiary-held-share exception remain explicit.

Seventeen issuer capital records were classified. Six carry exact dates; eleven are fiscal-year aggregates, which are not silently turned into daily dates. Incoming-merger allotments, warrants and ESOS issues are not automatically treated as multipliers of existing ordinary-holder units. An issuer statement concerning the 2020 rights issue corroborates the bounded rights history; it is not a universal lifecycle certificate.

The decisive limitation is that an equity-capital allotment ledger is not a complete inventory of non-cash shareholder claims. For example, a distribution or demerger can affect holder claims without changing the parent's paid-up capital. Returned corporate-action API rows and the absence of an additional row cannot prove completeness. A bounded additional official-source search found historical demerger references but did not establish the missing interval-wide inventory.

The strict cash-distribution-only exclusion has therefore **not** been weakened into a profile excluding all distributions merely to obtain a ready result. A separately labelled parent-unit-only research packet is preserved as weaker evidence and is not counted as an economic gate closure.

## Reusable contract

`prepare_endpoint_inputs(request, endpoints, identity_evidence, action_evidence, source_proof, conflicts=...)` now:

- Requires explicit observed endpoints inside a predeclared range, with no fabricated dates or extrapolation.
- Checks exact raw archive CLOSE rows, source identity, hashes and byte counts.
- Requires source/locator-bound, interval- and class-qualified primary identity and held-claim coverage.
- Prepares implemented split/bonus schedules only; unsupported claim events and ambiguous same-day sequences remain gated.
- Applies unresolved conflicts to required fields and observations, preserving nonblocking conflicts rather than clearing them.
- Does not demand an exhaustive session calendar, private holder histories or predictive announcement timestamps for this retrospective two-endpoint input profile.
- Never admits daily-path, total-return, causal-selection or execution studies, and computes no price/value return.

The 25 new synthetic tests exercise fail-closed scopes, raw quote identity, source tampering, missing/unsupported events, explicit boundaries, conflicting fields and retained blank native identifiers. Synthetic cases validate implementation; they are not market-performance evidence.

## Validation and preservation

All **604 project tests pass**. Candidate preparation and both evidence packets replay identically. Independent verification checks 12 source bodies and attribution records: seven PDFs, three archived quote files and two API payloads. Eight content-addressed capture records and four legacy metadata records are checked, including the `original_capture_metadata` alias that the initial coordinator did not validate directly. The final verification seal binds that additional provenance check.

The continuity work checked 3,216 frozen payloads and retained 1,107 blank native ISIN labels. Full-interval continuity was not inferred from those labels. No warehouse records were inserted or overwritten. The original snapshot, known-issue file and availability ledgers retain their hashes; warehouse counts remain **4,834,412 observation source versions / 18,361 sources**.

The existing 500-stock registry, 17,021 raw windows, 9,964 recorded-pair input windows and 70 hypothetical unit calculations remain unchanged. No broader profile was silently upgraded by this one candidate audit.

## Artifacts

- [Strict candidate result](../outputs/economic-window-20261216/combined/candidate_result.json)
- [Verified partial capabilities](../outputs/economic-window-20261216/combined/partial_capabilities.json)
- [Specific next evidence requirements](../outputs/economic-window-20261216/combined/next_review_queue.json)
- [Independent verification](../outputs/economic-window-20261216/independent_verification.json)
- [Audit seal](../outputs/economic-window-20261216/combined/audit_seal.json)

Primary sources, capture manifests, rendered review pages, temporal qualifications and source-specific reports are preserved under `outputs/economic-window-20261216/{actions,continuity,contract}/`. Original and normalized assertions are stored separately.

## Next and remaining milestones

Next: establish a source-bounded inventory of applicable non-cash holder distributions/reorganizations over the candidate interval, then join it with the period equity-class bridge. Do not repeat verified endpoints, choose a more convenient return period, demand irrelevant private records, or replace the requested profile with a weaker metric. Broader historical-universe accounting and complete-session study requirements remain separate.

**Collection: 0 of 4 milestones remaining — 0% by milestone count within the accepted available-source scope.** This is not a missing-data or effort percentage.

**Four research milestones remain:**

1. Historical data readiness / economic study-window release — active; strict candidate still REVIEW.
2. Fixed baseline strategy — pending.
3. Walk-forward / leakage validation — pending.
4. Robustness / reporting — pending.
