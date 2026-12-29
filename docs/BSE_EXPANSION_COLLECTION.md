# BSE collection expansion — batch 2

25 November 2026. Public collection and storage only. No strategies or engine changes.

Follow-up: [batch 3](BSE_EXPANSION_BATCH3.md) subsequently added another 25 histories. The figures below describe batch 2.

## Completed work

| Measure | Result |
|---|---:|
| Additional stock histories | 25 |
| Annual source windows processed | 900 |
| Added distinct observations / source versions | 184,534 |
| New conflicting-date groups quarantined | 226 |
| Zero-byte windows retained for review | 89 |
| Request/parser failures | 0 |
| Total priced BSE histories | 36 |
| Total BSE observations | 268,236 |
| Total warehouse distinct observations | 2,490,431 |
| Total warehouse source versions | 2,492,391 |
| Warehouse source payloads | 9,326 |
| Current NSE priced instruments / official records | 500 / 501 |
| Exact-mapped BSE histories still pending download attempts | 459 |

BSE prices remain separate from NSE prices. Current-ISIN mapping does not establish historical code continuity, corporate-action adjustments or IPO-to-date completeness. Conflicting source dates retain every numeric variant in review records; no variant was selected. Zero-byte responses do not establish nontrading.

## New histories

| Symbol | First returned BSE date | Latest returned date | Observations |
|---|---|---|---:|
| AARTIIND | 1992-06-04 | 2026-11-23 | 8,206 |
| ASAHIINDIA | 1991-01-02 | 2026-11-23 | 7,375 |
| BEL | 1995-05-18 | 2026-11-23 | 7,285 |
| BOSCHLTD | 1991-01-03 | 2026-11-23 | 8,583 |
| CEMPRO | 1991-01-03 | 2026-11-23 | 8,401 |
| CONCOR | 1996-02-02 | 2026-11-23 | 6,982 |
| COROMANDEL | 1991-01-02 | 2026-11-23 | 7,852 |
| ENGINERSIN | 1997-10-20 | 2026-11-23 | 6,863 |
| HONAUT | 1991-01-03 | 2026-11-23 | 8,372 |
| IOC | 1995-08-09 | 2026-11-23 | 7,305 |
| ITI | 1993-08-18 | 2026-11-23 | 7,981 |
| KPIL | 1995-02-21 | 2026-11-23 | 7,479 |
| KSB | 1992-03-03 | 2026-11-23 | 7,493 |
| LINDEINDIA | 1992-01-23 | 2026-11-23 | 8,095 |
| MINDACORP | 2015-02-23 | 2026-11-23 | 2,897 |
| MOTHERSON | 1993-09-09 | 2026-11-23 | 7,603 |
| MRF | 1991-01-02 | 2026-11-23 | 7,986 |
| NAVA | 1995-11-21 | 2026-11-23 | 6,735 |
| NCC | 1995-05-02 | 2026-11-23 | 7,248 |
| SCI | 1993-04-13 | 2026-11-23 | 7,742 |
| SUNDARMFIN | 2006-12-28 | 2026-11-23 | 4,919 |
| TATACOMM | 1995-05-04 | 2026-11-23 | 7,134 |
| TATAINVEST | 1991-03-22 | 2026-11-23 | 8,080 |
| VEDL | 1991-01-07 | 2026-11-23 | 7,798 |
| WIPRO | 1991-01-25 | 2026-11-23 | 8,120 |

These 25 histories provide separate BSE quotes on 4,229 stock/date pairs absent from the existing NSE collection. The NSE observations and the original 34,746 reference-date absences were left unchanged; BSE quotes were not used to fill them.

## Verification

- Independent raw-value, request-identity and quarantine checks passed for all 184,534 observations and 900 windows, including the 226 conflicting-date groups and 89 zero-byte cases.
- Annual-2000 histories matched two independently requested half-year windows for 23 nonempty stocks. Both sides were empty for MINDACORP and SUNDARMFIN; these remain review cases.
- All 49 available stock/date comparisons against separate BSE bhavcopy publications matched on OHLC and volume. The MINDACORP comparison for 2 January 2007 was unavailable in both publications and was not counted as a pass.
- Full storage verification passed: 9,326 source payloads, 2,492,391 observation payload hashes, SQLite integrity and source references.
- A before/after ordered fingerprint confirms all 2,224,155 pre-existing non-BSE observation source versions are unchanged. Fingerprint: `ed61d889e3dc809fde170f6a0036c7593d665c362706184e8af411407f32817f`.
- The full cached batch replay inserted zero rows and reported zero failures. All 210 tests passed, including deterministic batch selection and partial-download resumption.
- The live collection API returned HTTP 200 with 36 BSE histories and the unchanged NSE 500/501 count. The Wipro CSV download returned 8,120 rows with BSE exchange provenance.

These checks establish source reproduction, preservation and sampled consistency between publications from BSE. They do not certify universal price accuracy, tradability, historical identity or calendar completeness.

## Repeatable continuation

The new `--next-uncollected N` option resumes partially processed instruments first, then selects stocks with the largest unexplained NSE reference-date absences. Ties are ordered by symbol. This is a source-coverage priority, with no use of market returns or strategy performance. Download receipts denote processed source windows, not complete economic history. The selection plan is saved with each run.

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_bse_history.py --next-uncollected 25
```

Without `--output`, each run gets a fresh timestamped artifact folder. Explicit output folders remain available for controlled resumption. Previous evidence is preserved. The current next-batch plan contains 459 pending exact-mapped instruments, plus six original membership records without an exact BSE active-equity-master link.

Two additional bounded public requests for Reliance (1978 and 1990) returned zero bytes. The [probe evidence](../outputs/bse-expansion-v1/pre1991_probes.json) records those responses. These two requests do not prove that all pre-1991 sources are unavailable, and no earlier coverage was claimed.

## Evidence

[Selection plan](../outputs/bse-expansion-v1/batch_plan.json), [window manifest](../outputs/bse-expansion-v1/collection_result.json), [stock coverage CSV](../outputs/bse-expansion-v1/coverage_summary.csv), [independent raw verification](../outputs/bse-expansion-v1/raw_verification.json), [publication/window comparisons](../outputs/bse-expansion-v1/source_comparisons.json), [storage verification](../outputs/bse-expansion-v1/storage_integrity.json), [unchanged-data check](../outputs/bse-expansion-v1/non_bse_unchanged_verification.json), [cached replay](../outputs/bse-expansion-v1/repeat_check/collection_result.json), [next batch](../outputs/bse-expansion-v1/next_batch_plan.json).

Next: continue the remaining exact-mapped BSE histories, then investigate older codes, original listings and pre-1991 sources. One collection milestone remains open; four original research milestones remain deferred.
