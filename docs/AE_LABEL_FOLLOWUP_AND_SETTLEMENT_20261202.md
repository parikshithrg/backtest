# Historical label follow-up and settlement metadata correction — 2 December 2026

Added **144 raw AE observations across31literal historical-security series** and corrected an earlier overly broad settlement label through versioned read-time annotations. Native originals, prior quote payloads, earlier reports and CSV artifacts remain preserved. Three parallel evidence queues checked labels, native tables and settlement rules.

## Correction to earlier settlement metadata

The earlier stored description of all1998AEquotes as T+5 was too broad. [NSE/CMPT/634](https://nsearchives.nseindia.in/content/circulars/cmpt0634.wri), issued24September1998, contains the clearing notice and embedded CMTR634. It introduces **Wednesday market-lot T+3 from7October1998**, while the other regular weekdays remain T+5. [NSE/CMPT/732](https://nsearchives.nseindia.in/content/circulars/cmpt0732.wri), issued21December1998, extends the published market-lot schedule through31December. Both originals were rendered and all6PDFpages visually inspected.

The64printedAnnexureAperiods were independently transcribed and compared. Published multiperiod groups include29–30September and20–22October; no weekday arithmetic replaces these printed groups. AnnexureBauction dates are not used as market-lot trade settlement dates.

**Published schedules are prospective, not certification of actual settlement.** The September schedule lists25November, later declared a holiday, and omits later-added Saturday trading dates31October/21November. No actual holiday-adjusted settlement dates were invented. Special-session lags remain unresolved where evidence is absent.

`ae_settlement_annotations.py` applies the reviewed interpretation to collection API/page data, report metadata and CSV exports. `stored_settlement_basis` preserves the earlier parser assumption; `settlement_basis` exposes the reviewed date-specific rule. Planned dates use an explicitly named `published_settlement_date`, with publication-source SHA, period boundaries, review hash and a not-actual-settlement confirmation status. Raw SQLite quote payloads are not rewritten. Direct raw-database consumers must honor this sidecar; the raw old T+5 field is superseded historical metadata. Existing frozen exports are retained; newly generated view exports carry the annotation version.

All **3,561 current AE quote views** checked: **220 Wednesday T+3**, **3,324 regular T+5**, **17 special-session rule unverified**. There are1,388views with a printed planned settlement date, not an actual settlement claim. No prices, numeric fields or source dates were altered by the correction.

## New dated security labels

Exact literal tables/list entries supply31labels; they are not current-issuer mappings or AE-eligibility certification. The1998AEdefinition is independently supported by CMTR446, while individual label anchors may be later than some raw quote dates. Every imported label records its source date/type and explicitly unverified earlier identity.

| Native source | Date | Use |
|---|---|---|
| [CMPT0534](https://nsearchives.nseindia.in/content/circulars/cmpt0534.wri) |29May1998|Bare CASTROL label; no expanded issuer inferred|
| [CMPT0646](https://nsearchives.nseindia.in/content/circulars/cmpt0646.wri) |12October1998|Literal EQ symbol/security-name table; includes TNPL and MTNL|
| [CMPT0688](https://nsearchives.nseindia.in/content/circulars/cmpt0688.wri) |23November1998|Bare NIIT label; no expanded issuer inferred|
| [CMPT0721](https://nsearchives.nseindia.in/content/circulars/cmpt0721.wri) |11December1998|Literal EQ symbol/security-name table|

| Raw symbol | Printed security label | AE quotes |
|---|---|---:|
| BPL | BPL Limited | 2 |
| CADBURY | Cadbury India Ltd | 1 |
| CASTROL | CASTROL | 17 |
| DIGITALEQP | Digital Equipment (India) Ltd. | 3 |
| EMERCK | E.Merck (India) Ltd | 2 |
| ESSARGUJ | Essar Steel Ltd. | 2 |
| GLOBLTRUST | Global Trust Bank Ltd. | 1 |
| GNFC | Gujarat Narmada Valley Fertilizer Co. Ltd. | 1 |
| GODREJSOP | Godrej Soaps Ltd. | 2 |
| HCL-HP | HCL Hewlett Packard Ltd | 3 |
| HOTELEELA | Hotel Leela Venture Ltd. | 1 |
| ICI | ICI India Ltd. | 3 |
| INGERRAND | Ingersoll Rand (India) Ltd. | 1 |
| KGDENIM | K G Denim Ltd | 1 |
| MANALIPET | Manali Petrochemicals Ltd | 1 |
| MASTGROW93 | UTI - Master Growth 93 | 1 |
| MTNL | Mahanagar Telephone Nigam Ltd. | 39 |
| NALCO | National Aluminium Co. Ltd. | 2 |
| NESTLE | Nestle India Ltd. | 2 |
| NIIT | NIIT | 14 |
| ORCHIDCHEM | Orchid Chemicals & Pharmaceuticals Ltd | 1 |
| P&G | Procter & Gamble India Ltd. | 1 |
| PENTSFWARE | Pentafour Software Ltd | 10 |
| PFIZER | Pfizer Ltd. | 3 |
| PUNJABTRAC | Punjab Tractors Ltd. | 3 |
| RHONEPOULN | Rhone Poulenc (India) Ltd. | 1 |
| SPIC | Southern Petrochemicals Industries Corporation  Ltd. | 5 |
| TNPETRO | Tamilnadu  PetroProducts Ltd. | 2 |
| TNPL | Tamil Nadu Newsprint & Papers Ltd | 17 |
| UNIONCARBI | Eveready Industries Ltd | 1 |
| USHAISPAT | Usha Ispat Ltd | 1 |

The class remains generic `historical_market_segment_security`; MASTGROW93 explicitly labels a UTI-MasterGrowth scheme, so these are not all common stocks. Bare NIIT/CASTROL are retained literally. UNIONCARBI’s dated label is preserved as printed, without certifying an earlier legal/economic identity. No successor association, original-listing date, ISIN fill, lot conversion, price splice or EQ admission was inferred. Quote scope remains15January–31December1998.

## Verification

**352 tests passed.** New tests cover the datedWednesdayrule, year-end planned date, printed multiday periods, special sessions, scope exclusions, immutable original metadata, read-time API/CSV handling and pinned label/annotation lineage. Future readiness policy1.1 now includes metadata-annotation hashes in cache dependencies; no readiness audit ran.

All **144 raw rows/1,008numericcells**,31CSVexports,240registeredarchivehashes/receipt counts checked. All64printedperiods matched the independent visual transcription. Complete collector replay inserted zero duplicates and preserved receipt counts. Full storage integrity passed **18,251source hashes /4,829,446payload hashes**, no errors. All **4,829,302prior quote versions** retain fingerprint `21cab182141ac6f9012870073ca5098a8c18e96e8a70c169f72d9bd34bb2b590`. Newquotequalityflags: `{"CURRENT_SECURITY_MAPPING_NOT_ESTABLISHED": 144, "SEPARATE_HISTORICAL_MARKET_SEGMENT": 144}`.

These checks establish collection/source fidelity and metadata provenance, not independent historical price accuracy or backtest admission. No strategy or live-site verification was performed.

## Remaining collection work

Four source-label cases remain, **23AEquotes**: **COCHINREFN12, TVSSUZUKI8, INDAL2, UTIUS64-CI1**. Native name-only references for the first cases do not establish exact ticker links. Additional bond/delivery-lot tables were checked and their negative findings preserved.

Across the broader53-symbol/261-quote cohort, **49symbols/238quotes now have separately collected dated literal labels**. Current-security/successor links remain unestablished for all53; this is distinct from the four labels still missing. Earlier identity and instrument type remain qualified.

Warehouse: **4,725,813distinct observations;4,829,446source versions;18,251registered sources;1,179registered series (1,178populated)**. Ordinary current NSE stocks remain500, ordinary-stock gaps34,746, ELGIEQUIPW1/N2cases3, calendarquestions13. Settlement special-session uncertainty is separately recorded, not counted as a closed calendar issue.

Next: inspect further dated listings/unit registers for the four exact-label cases, then continue calendar and historical-identity scope dispositions. **One of four collection milestones remains open—25% by milestone count**, not missing data or remaining effort. Four research milestones remain deferred; the lean universe audit stays gated until collection signoff.

## Reproduction and files

```sh
python3 scripts/collect_unbound_historical_ae.py --output outputs/ae-label-followup-replay-new --policy data/public_collection/identity_evidence/literal_ae_followup_20261202.json
```

Use a fresh output folder. The frozen annotation policy is `data/public_collection/series_evidence/ae_settlement_annotations_1998.json`. Native settlement sources, visual review and64periods are under `outputs/ae-label-followup-20261202/settlement/`. Label reviews are in `tnpl_niit/` and `other_labels/`; raw-row checks,exports,remainingqueue,storage and replay audits are in `label_batch/`.
