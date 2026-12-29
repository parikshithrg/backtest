# Separate-exchange coverage review

27 November 2026. Public-data collection and validation only. No strategy, price adjustment, exchange splicing or execution study was run.

## Findings

All 498 mapped BSE request histories have been processed. This review measures how those histories relate to the remaining NSE observation absences. It does not label the histories complete since listing.

| Finding | Instrument/date observations |
|---|---:|
| NSE absences within observed stock spans | 34,746 |
| Separate BSE quote available, historical identity unverified | 22,868 |
| Conflicting BSE date quarantined | 6 |
| No collected BSE row on the absent NSE date | 11,872 |
| Earlier BSE observations before the first collected NSE quote | 197,706 |

The earlier BSE observations belong to **178 instruments**. They are already stored; this pass added no prices. BSE calendars, raw prices and historical-identity qualifications remain separate from NSE. A quote on BSE neither fills an NSE gap nor establishes that historical corporate/security identity is continuous.

The 11,872 pairs with no collected quote on either exchange affect **160 instruments**. They form 5,016 intervals when consecutive dates in the observed NSE reference are grouped. This reference is the union of observed NSE security dates, not a certified exchange calendar. Absence is not proof of suspension, nontrading or a failed download.

## Priorities for further source research

| Stock | Largest unresolved interval | Reference dates in interval |
|---|---|---:|
| BEL | 19 May 1995–11 October 1996 | 351 |
| FORCEMOT | 22 September 2000–6 December 2001 | 302 |
| FACT | 5 June 1996–28 May 1997 | 242 |

By total unresolved dates, the largest are FACT (1,393), BEL (611), FORCEMOT (573), TATACOMM (504), BALKRISIND (412) and MINDACORP (412). These are source-research priorities, not approved replacement-price requests. Investigate dated identifiers, admission/delisting/permitted-trading records and archive availability before importing any alternate record. Original listing dates and pre-1991 source availability remain separate open questions.

Previously retained Force Motors admission evidence is described in [BSE history collection](BSE_HISTORY_COLLECTION.md). A further primary-source search in this pass did not establish the status of its earlier archived segments; no new historical-identity claim was accepted.

## Verification

- A fresh independent NSE coverage audit reconciled 501 membership records, 500 priced instruments and all 34,746 absences. DUMMYHEG remains an unpriced index placeholder.
- A separate SQL verification reproduced every gap classification and the earlier-BSE counts without using the new comparison functions. All 643 raw source hashes referenced by normalised BSE gap evidence passed checksum verification.
- The collection database was opened read-only. Before/after observation fingerprints matched for all 4,544,662 source versions. Fingerprint: `c4cb35efb80915f4b1905641a9f9ad31586794379c3fb7e5e14f6d88845dd3b1`. Warehouse price count remains 4,542,702 distinct series/date observations.
- All **236 tests passed**. Seven new tests cover mapping ambiguity/contradiction, quarantines, quality flags, distinct OHLC variants, numeric-equivalent duplicate versions, earlier dates and unpriced records. These are implementation checks, not proof that the source histories are complete or economically continuous.

## Reproduction and evidence

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/audit_cross_exchange_coverage.py --output outputs/cross-exchange-next
```

Use a new output directory; existing evidence is not overwritten. The tool writes a per-stock CSV and per-date source/identity evidence, and never inserts quotes. Conflicting-date issue/source links for this run are saved separately.

Artifacts: `outputs/cross-exchange-coverage-20261127/` contains `cross_exchange_coverage.json`, `coverage_summary.csv`, `gap_evidence.json`, `remaining_intervals.csv`, `quarantine_evidence.json`, `regression_tests.log` and the independent `verification/verify.py` script and `independent_verification.json` result. The fresh NSE baseline is in `outputs/cross-exchange-nse-baseline-20261127/`.

**One collection milestone remains open. Four original research milestones remain deferred.** Next: dated identity/archive investigation for the largest intervals above, followed by unresolved original-listing/pre-1991 coverage. No overall completeness percentage is asserted because the original tradable lifetime and calendar are not yet certified.
