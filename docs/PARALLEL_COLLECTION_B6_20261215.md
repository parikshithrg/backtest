# Parallel collection batch 6 — 15 December 2026

Continued public collection only, using three bounded independent queues and one serial warehouse integration. Working stock history starts 1 January 2000; macro/index ranges and preserved older archives are unchanged. No strategy, readiness audit or trade execution work was run.

| Result | This batch | Current total |
|---|---:|---:|
| Separate native BSE marker quote variants | 20 across 10 dates | Stored in existing literal-marker series |
| Dates awaiting marker-bearing republication | −10 | 113 groups / 226 rows |
| Stock/date availability requests | Unchanged | 4,780 across 112 stocks |
| Qualified availability explanations | Unchanged | 14,165 |
| Full retained working case ledger | Unchanged | 18,945 |
| New native source payloads | 17 | 18361 sources including one new policy |
| Archived distinct observations | +20 | 4,730,779 |
| Working-scope observations | +20 | 4,338,705 |
| Quote source versions | +20 | 4,834,412 |
| Ordinary missing prices recovered | 0 | No inferred fills |

## Native BSE publications

Six fresh bounded CSV requests produced one marker-bearing November 2000 publication for request code 532374. Its 20 literal @/blank rows cover 10 dates. Every first 13-cell sequence matches exactly to the older 13-column source. The new native 14th cell is retained verbatim in separate existing BSE_MARKER series; the old publication is unchanged and receives no inferred label.

The other five replies still contain 13 columns. These negative publication results are preserved to avoid repeating the same windows. Blank does not imply demat; a current publisher legend does not certify historical form semantics. Historical request code/security/ISIN continuity remains qualified and ordinary BSE quarantine is unchanged.

Current remaining marker-publication queue: code 532281 has 42 groups, code 532321 has 60, and code 532374 has 11; total 113. This is distinct from the 4,780 ordinary availability cases, and the two counts must not be added into a missing-history percentage.

## Bounded stock evidence

FACT's 411 cases remain active. Its 178 actual NSE observations punctuate the reviewed 2000–2002 range; none of six primary notices establishes a FACT withdrawal/resumption boundary. A newly captured 4 October 2001 notice names 23 other issuers, but was not generalized to FACT.

The six-stock AEGISLOG/MOTHERSON/AARTIIND/SHRIRAMFIN/COROMANDEL/KPIL review retains all 739 cases. A dated 25 April 2000 notice anchors Kalpataru Power Transmission's old ISIN and Depository Segment availability on 26 April 2000, distinct from the current master date. This is segment identity evidence, not original inception or current-unit continuity certification. Aegis's 18-case block still lacks primary withdrawal evidence. Unrelated probes and exact selected stored-quote checks remain in the native manifests. No availability status was changed merely because a quote is absent.

## Verification

All 385 tests passed. 19 native capture records / 19 unique payloads passed SHA-256, byte-length, HTTP-status and capture-metadata checks. All 20 new stored rows reproduce 280 native cells and 160 numeric fields, with original source lines, literal markers and payload hashes. Two separate series exports were written. No series metadata changed.

Every prior 4,834,392 quote version retains its original fingerprint:

`b197f189c259d4018971f887ceb7cdc6a10023827668d31e5e1195a90414a85b`

The new full quote fingerprint is:

`a888d2fb16f779b3756d1ec5869dc5dbd81edb6fe17fc973ba3e02d45262130a`

Offline replay added 0 quotes and 0 sources. The B5 active queue, full 18,945-case ledger and availability policy retain their exact hashes. The one active cash-market calendar question and two ordinary cross-exchange conflicts remain open; they were not reclassified in this pass.

Artifacts: outputs/parallel-collection-b6-20261215/validation.json, replay_validation.json, integration_sources.json, tests.log, remaining_marker_publication_queue.json, exports/ and central/unchanged_ledger_inputs.json. Three isolated source reports/manifests remain under markers/,fact/,other_intervals/. Reproduce with `python3 outputs/parallel-collection-b6-20261215/integrate.py`; native source registration and quote insertion are idempotent and locked. All existing artifacts remain immutable.

## Next and remaining

Continue the 113 remaining marker-bearing publication requests using new nonrepeated windows, and stock-specific sources where they can explain individual gaps. The new 23-company withdrawal list is discovery evidence for future exact-name reviews, not a blanket disposition. Use the B5 active_gap_worklist and B6 remaining_marker_publication_queue; earlier snapshots remain historical inputs.

**One of four collection milestones remains: 25% by milestone count.** Missing-data and remaining-effort percentages remain unquantified. Four research milestones remain deferred.
