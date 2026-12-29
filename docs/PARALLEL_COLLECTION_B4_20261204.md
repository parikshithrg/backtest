# Parallel collection batch 4 — 4 December 2026

Continued public-data collection and dated evidence review only. Stock working scope remains 1 January 2000 onward; raw pre-2000 archives remain preserved. No strategies, adjustment splices or readiness admissions were run.

| Result | This batch | Current total |
|---|---:|---:|
| Qualified availability explanations | 4,567 | 12,546 |
| Active stock/date availability cases | −4,567 | 6,399 across 112 stocks |
| Full retained working case ledger | unchanged | 18,945 |
| Ordinary missing prices recovered | 0 | No synthetic fills |
| Newly registered native evidence payloads | 16 | 18,329 sources |
| Archived distinct observations | unchanged | 4,730,671 |
| Working-scope observations | unchanged | 4,338,597 |
| Source quote versions | unchanged | 4,834,304 |

## Supported availability dispositions

| Stock | Announced withdrawal | Next documented admission | Explained cases | Cases outside interval retained |
|---|---|---|---:|---:|
| Force Motors | 22 April 2002 | 19 August 2019 | 4,309 | 496 |
| NCC | 1 October 2002 | 14 October 2003 | 258 | 3 |

Intervals are half-open: withdrawal inclusive, admission exclusive. Force's primary NSE/CML/41893 of 16 August 2019 names FORCEMOT/EQ/INE451A01017 and admits dealings effective 19 August 2019. It replaces the previously rejected 2024 endpoint; 1,039 archived NSE dates contradict using 2024. The March 2002 withdrawal names BAJAJTEMPO, linked by the registered official symbol-change CSV.

NCC's original 4 September 2002 withdrawal names NAGARCONST; the 27 September revision's 16 exceptions do not include it. The 10 October 2003 primary release admits Nagarjuna Construction effective 14 October 2003. A separately fetched 13 October release was unrelated and is retained as rejected context. The official 2011 NAGARCONST→NCC bridge is pinned at case level. Old and current ISINs remain distinct; this is not economic continuity certification.

Central validation checked zero stored NSE observations inside both intervals, exact active-case counts, adjacent observed dates, native source SHA-256/length/capture records, and all prior explanations unchanged. Force also received an independent second review. Native NCC withdrawal and admission pages were visually reviewed centrally.

These explain announced NSE permitted-dealings availability only. Superseding notices and implementation across every intervening session/all segments have not been exhaustively certified. Neither all-exchange absence nor adjusted price continuity is inferred. No missing price was manufactured or recovered, and no stock is admitted to backtests by this disposition.

## Evidence that did not justify closing cases

HSCL remains 1,637 active cases: the 2 March 2007 admission and adjacent quotes do not establish a dated withdrawal boundary. MINDACORP remains 412 and FACT 411. The original December 2011 NSE admission and issuer FY2012–13 reference to limited NSE trading add context but do not prove individual absent sessions. FACT's April 2002 probe was unrelated.

BSE's public JSON display responses were preserved separately. Across 19 Zydus date groups / 38 rows, seven core numerical fields match uniquely to the old CSV, but 30 weighted-average-price cells differ in precision. Only one group has distinct @/dash display markers; the other 18 have two dash markers. HCL's display response has 31 rows with 14 repeated dates and no disambiguating marker, and is incomplete relative to the corresponding CSV history. These facts do not authorize assigning form labels to the older 13-column CSV. The 167 unlabelled groups / 334 rows remain unresolved. No JSON quotes were normalized into the price warehouse.

## Validation and reproducibility

All **385 tests passed** using `PYTHONPATH=src python3 -m unittest discover -s tests`. Twenty-one native capture records / twenty unique payloads were verified; sixteen payloads were new. Registration was replayed with zero new sources. Quote versions and their ordered fingerprint are unchanged:

`ece211179bb6a5f6c93aa39a48dcd9ea9a9a2908cdbb9e179e7a16fda2d24fec`

Full ledger partition is 12,546 explained + 6,399 active = 18,945 retained cases. Earlier 7,979 explanations are preserved verbatim. The 15,801 pre-2000 archived cases are outside working scope, not resolved.

Artifacts: `outputs/parallel-collection-b4-20261204/{validation.json,integration_sources.json,availability_policy.json,working_availability_ledger.json,active_gap_worklist.json,tests.log}`. Bounded reproducible integration: `python3 outputs/parallel-collection-b4-20261204/integrate.py`; it validates the frozen inputs and registers sources idempotently under the warehouse lock. Separate BSE review: `markers/review.json`. Agent primary-source reports and negative probes remain in their respective folders.

## Remaining work

Use this batch's active queue. Prioritize HSCL's missing withdrawal boundary and the next largest named stock histories; retain MINDACORP/FACT date-specific requests until supported. Continue BSE publication-definition exceptions, the two active cross-exchange conflict cases, and primary cash-market evidence for 27 November 2008. Do not infer a price or a calendar rule from an absent response.

**One of four collection milestones remains: 25% by milestone count.** This is not the percentage of missing history or effort. Four research milestones remain deferred; the prepared universe-readiness plan has not been executed.
