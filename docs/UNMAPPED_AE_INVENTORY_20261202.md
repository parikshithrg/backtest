# Unmapped historical AE inventory — 2 December 2026

Extracted and preserved all **1,150 unresolved raw AE quotes across 62 symbols**, covering the reviewed 15 January–31 December 1998 collection period. These rows are a quarantined evidence inventory, not new admitted price observations. Existing warehouse totals remain **4,688,080 distinct observations / 4,791,713 source versions**.

## Recorded ticker chains

The registered NSE symbol-change source supplies chains for 13 symbols / 196 raw quotes. None ends in the current constituent snapshot. This means outside this snapshot, not delisted or inactive; current listing status and economic continuity were not established. Recorded chains do not prove an uninterrupted historical security or entitlement relationship.

| Raw symbol | Recorded terminal symbol | Queued quotes |
|---|---|---:|
| ARVINDMILL | ARVIND | 122 |
| BSES | RELINFRA | 47 |
| INDRAYON | ABIRLANUVO | 6 |
| GLOBALTELE | GTL | 4 |
| HCL-HP | HCL-INSYS | 3 |
| ICI | JSWDULUX | 3 |
| EMERCK | PGHL | 2 |
| HOECHST | SANOFI | 2 |
| PRISMCEM | PRSMJOHNSN | 2 |
| WARTDEISEL | WARTSILA | 2 |
| HOTELEELA | HLVLTD | 1 |
| ORCHIDCHEM | ORCHIDPHAR | 1 |
| P&G | PGHH | 1 |

The other **49 symbols / 954 quotes** lack a chain in the reviewed registered symbol-change source. They remain unresolved. No guessed mappings were made for ICICI, IPCL, RELPETRO, HDFC or other merger predecessors. All 62 identity cases remain open.

## Validation

Verified SHA-256 and registered provenance for all 240 input archives; checked every queued symbol count and first/last date. Every saved row retains the literal CSV fields, source hash, URL, path and row number. Verified the native registered NSE symbol-change source hash. Repeating extraction produced byte-identical immutable rows and symbol review artifacts, with zero network requests. All **309 existing project tests passed**. No new parser tests were added; this run also performed the described full-batch checks.

Warehouse was opened read-only; before and after source-version counts match. No price data was imported, modified or admitted. This verifies faithful staging and reproducibility, not independent price accuracy, active listing status, or corporate continuity.

## Artifacts

- `outputs/unmapped-ae-inventory-20261202/quarantined_raw_rows.jsonl`: all 1,150 source-linked raw records.
- `outputs/unmapped-ae-inventory-20261202/symbol_review.json` and `.csv`: 62-symbol review inventory with ticker-source references.
- `outputs/unmapped-ae-inventory-20261202/verification.json`: input/output hashes and count checks.
- `scripts/stage_unmapped_ae.py`: reproducible read-only extraction.

## Next and remaining

Prioritise dated exchange/company evidence for high-volume unresolved predecessors and investigate the three ELGIEQUIP W1/N2 cases. Keep records outside current membership distinct from missing current-stock histories. Ordinary-stock gaps remain 34,746; calendar questions remain 13. One of four collection milestones remains open (**25% by milestone count**, not missing-data or remaining-effort percentage). Four research milestones remain deferred.
