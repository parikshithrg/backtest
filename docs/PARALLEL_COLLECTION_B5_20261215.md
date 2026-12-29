# Parallel collection batch 5 — 15 December 2026

Public collection only. Working stock scope starts 1 January 2000 or later first available observation. Macro/index ranges and raw older archives are unchanged. No strategies or readiness audits were run.

| Result | This batch | Current total |
|---|---:|---:|
| Qualified availability explanations | 1,619 | 14,165 |
| Active stock/date requests | −1,619 | 4,780 across 112 stocks |
| Retained working case ledger | unchanged | 18,945 |
| Standalone native marker quote variants | 88 across 44 date groups | Separately qualified BSE series |
| Awaiting marker-bearing native publication | −44 groups | 123 groups / 246 rows |
| Newly registered native payloads | 13 | 18343 sources including one new policy |
| Archived distinct observations | +88 | 4,730,759 |
| Working-scope observations | +88 | 4,338,685 |
| Quote source versions | +88 | 4,834,392 |
| Ordinary missing stock prices recovered | 0 | No synthetic fills |

## HSCL availability evidence

An NSE press release issued 18 September 2000 explicitly names Himadri Chemicals and Industries Ltd at table row 6 and withdraws permitted dealings effective 20 September 2000 until further notice. The registered 28 February 2007 admission release names HCIL / Himadri Chemicals & Industries / INE019C01018, effective 2 March 2007. Registered official symbol-change evidence links HIMADCHEM→HCIL and HCIL→HSCL.

The qualified half-open interval [2000-09-20, 2007-03-02) contains 1,619 active cases and zero stored NSE observations. The adjacent observed dates are 19 September 2000 and 2 March 2007. Eighteen HSCL cases outside that interval stay active. Central review independently verified the native withdrawal page visually, original admission text, case counts, boundary queries and source hashes.

The newly captured SEBI December 2000 demat timetable names Himadri but is not an NSE revocation/readmission notice. Adjacent releases do not establish an exhaustive amendment search. The disposition explains announced NSE permitted-dealings availability only; intervening supersession, every segment and economic/ISIN continuity are not certified. No all-exchange absence, adjusted price bridge or backtest admission follows from it.

## BSE native publications

Six bounded CSV requests produced two marker-bearing publications. They add 80 literal variants across 40 HCL request-code 532281 dates and 8 across 4 request-code506590 dates. All 88 new rows' first 13 cells match exactly to preserved old 13-column rows. The new 14th @/blank cells are retained verbatim in separate existing literal-marker series; old source rows are untouched and acquire no inferred label. The other four replies remain 13-column and are retained as negative publication evidence.

Historical marker semantics and code/security/ISIN continuity remain unverified. Blank does not imply demat. Ordinary BSE quarantine remains intact. New native publications are a separate evidence layer, not ordinary NSE missing-price recovery. The remaining publication queue is 123 groups: code 532281 has 42, code 532321 has 60, and code 532374 has 21. Every older raw publication and prior queue remains frozen.

## Other bounded queues

Seven other stocks retain all 1,433 cases: CEMPRO,ASAHIINDIA,TRIDENT,JBMA,TATAINVEST,NAVA,KPIL. Three primary documents were captured. The original NSE Abhishek/TRIDENT admission gives 21 February 2001; nine actual NSE observations punctuate its apparent 201-case block. Therefore no withdrawal interval was inferred. Issuer 2005 identity and the NSE 2002 yearbook are contextual evidence, not date-specific missing trades or a price splice.

A bounded calendar search found no new explicit cash-market/NSE-wide authority for 27 November 2008. The existing question remains open; research papers and clearing notices were not promoted to trading-calendar authority. The two active ordinary cross-exchange conflict cases also remain open.

## Verification

All 385 project tests passed. 20 native capture records / 19 unique payloads were checked for SHA-256, length, status and capture metadata. Every new quote has exact raw/source-line correspondence; 1,232 native cells and 704 numeric fields were independently checked against stored payloads. All 4,834,304 prior quote versions were preserved with their original fingerprint:

`ece211179bb6a5f6c93aa39a48dcd9ea9a9a2908cdbb9e179e7a16fda2d24fec`

The resulting full quote fingerprint is:

`b197f189c259d4018971f887ceb7cdc6a10023827668d31e5e1195a90414a85b`

Offline integration replay inserted 0 quotes and registered 0 additional sources. Ledger partition: 14,165 explained + 4,780 active = 18,945 retained; all 12,546 previous explanations are unchanged. No pre-2000case was silently closed. All 500 ordinary NSE stocks remain in scope; these marker rows do not enlarge the universe.

Reproduce with `python3 outputs/parallel-collection-b5-20261215/integrate.py`; existing files are immutable and a second run produces replay validation. Artifacts: validation.json, replay_validation.json, integration_sources.json, tests.log, working_availability_ledger.json, active_gap_worklist.json, remaining_marker_publication_queue.json and agent native-source manifests in that batch folder. Integration is serial under collector.lock.

## Next and remaining

Continue the largest unresolved named stock histories, the 123 native-publication groups, two ordinary conflict cases and one active calendar question. Start with current active_gap_worklist.json and remaining_marker_publication_queue.json rather than superseded earlier queues. Complete collection exceptions or explicit reviewed scope dispositions before freezing the shared readiness snapshot.

**One of four collection milestones remains: 25% by milestone count.** This is not a missing-data or effort percentage. Four research milestones remain deferred; no readiness executor or historical strategy was run.
