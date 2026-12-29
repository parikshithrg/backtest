# Literal historical AE security collection — 2 December 2026

Added **94 raw AE quotes across 18 separate literal historical-security series**, observed 24 February–31 December 1998 within the approved 15 January–31 December scope. Three parallel reviews independently checked native annexure labels, original archive rows, and the historical segment definition. This follows the separately verified 15,819-observation BSES/HDFC/ORIENTBANK batch: **15,913 observations added across these two collection batches**.

## Scope and source evidence

The [dated NSE annexure, CMTR392](https://nsearchives.nseindia.in/content/circulars/cmtr0392.wri), issued21October1997, explicitly prints these symbols, AE codes and security labels. Native printed references are NSE/CMO/00392 and NSE/CMO/0022/97; the registered filename/reference is CMTR392. The relevant native WRI derivative pages2–3 were rendered and visually inspected, with hashes and native text lines saved for all18labels.

The [later NSE directive CMTR446](https://nsearchives.nseindia.in/content/circulars/cmtr0446.wri), issued12January1998, cancels the earlier account-period regime and defines AE depository market-lot trading under rolling T+5. CMTR392 is used as a dated label anchor, not as the applicable1998settlement rule. The collection does not claim exhaustive1998amendment-history certification.

| Literal raw symbol | Printed security label | Quotes |
|---|---|---:|
| APTECH | Aptech Limited | 2 |
| BOMDYEING | Bombay Dyeing & Mfg Co. Ltd | 2 |
| ESSAROIL | Essar Oil Limited | 3 |
| GLOBALTELE | Global Tele-systems Ltd. | 4 |
| HOCL | Hindustan Organic Chemicals Ltd | 1 |
| HOECHST | Hoechst Marion Roussell Ltd | 2 |
| INDOGULF | Indo Gulf Fertilizers & Chemicals Corpn. Ltd. | 5 |
| INDRAYON | Indian Rayon & Industries Ltd. | 6 |
| ITCBHADRA | ITC Bhadrachalam Paperboards Ltd. | 3 |
| JINDVIJSTL | Jindal Vijayanagar Steel Ltd | 2 |
| KESORAMIND | Kesoram Industries Ltd | 3 |
| MORGANSTAN | Morgan Stanley | 7 |
| PRISMCEM | Prism Cements Ltd | 2 |
| RCF | Rashtriya Chemicals And Fertilizers Ltd. | 1 |
| RELCAPITAL | Reliance Capital Limited | 11 |
| UNITEDPHOS | United Phosphorous Ltd. | 2 |
| USHAINDIA | Usha (india) Ltd | 36 |
| WARTDEISEL | Wartsila Diesel (India) Ltd | 2 |

These are stored as `NSE_HISTORICAL_AE:<raw symbol>` with the generic class **historical_market_segment_security**, not added to ordinary NSE equities. **MORGANSTAN says only “Morgan Stanley”** in the source. No legal issuer, fund identity, common-equity type or successor is invented. Printed spellings such as “Hoechst Marion Roussell Ltd” remain literal. All18rows carry an unverified-instrument-type status and no current/successor-series relation.

Raw OHLC, previous close, source volume/turnover and row numbers are preserved. No lot-to-share conversion, synthetic price adjustment, absent ISIN fill, current-security mapping or EQ admission was applied. All94rawISINfields are blank. These observations are collected evidence, not backtest-ready or independently price-certified data.

## Verification

**341 tests passed**, including four new cases for literal label preservation, missing current links, raw prices/ISINs, exact symbols/series and date scope, duplicates/archive mismatch and altered review/current-mapping rejection.

Independent extraction verified all94rawrows and658numericcells against240hash-verified registered archives. Eighteen complete CSV exports and all240receipt counts passed. Full offline collector replay inserted zero duplicates and retained receipt counts totalling94.

All **4,829,208 prior observation versions** retain fingerprint `9da1b7e261b989ec910d50c12a1c5661ca5a5911d22101643af2a39c6c3ca5ef`. Full storage integrity passed **18,243 source hashes /4,829,302 observation-payload hashes** with no errors. Quality flags: `{"CURRENT_SECURITY_MAPPING_NOT_ESTABLISHED": 94, "SEPARATE_HISTORICAL_MARKET_SEGMENT": 94}`. No source quotes were repaired. No readiness audit, strategy, execution admission or live-site verification ran.

## Progress without conflating identity states

- **35 symbols /167 AE quotes remain without a dated source-label classification** in this queue. See `unclassified_symbol_queue.json`.
- **18 symbols /94 quotes now have literal dated labels and separately collected raw series.** They have not acquired current-security or successor identities.
- **Current-security links remain unestablished for all53 symbols /261 quotes in this broader queue.** See `current_mapping_unresolved_queue.json`, which flags which literal segments have been collected. These totals are separate views of the same records, not quantities to add together.

Warehouse: **4,725,669 distinct observations;4,829,302 source versions;18,243 registered sources;1,148registered series (1,147populated)**. Ordinary current NSE stocks remain500 and ordinary-stock gaps34,746. Three ELGIEQUIPW1/N2 cases and13calendar questions remain unresolved.

Next: prioritize dated label/series evidence for MTNL, CASTROL, TNPL and NIIT from the35-symbol unclassified queue. Current/successor linking is a separate evidence task and should be done only where needed, not guessed to eliminate a queue. Original listing dates, security continuity and full-history completeness remain qualified.

**One of four collection milestones remains open—25% by milestone count**, not missing data or remaining effort. Four research milestones remain deferred. The lean readiness work plan stays gated; completed copper tables stay closed.

## Reproduction

```sh
python3 scripts/collect_unbound_historical_ae.py --output outputs/unbound-ae-replay-new
```

Use a fresh output directory. Policy: `data/public_collection/identity_evidence/literal_ae_anchors_20261202.json`. Native label review, independent raw extraction and scope review are saved under `outputs/annexure-ae-20261202/{anchor_review,raw_review,scope_review}`; import/replay and batch verification/export/queue artifacts are retained alongside them.
