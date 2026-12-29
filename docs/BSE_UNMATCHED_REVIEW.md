# BSE unmatched-record review and listed-unit collection

27 November 2026. Public collection only. Historical request cutoff remains 24 November 2026.

The earlier 211-stock run completed all495 equity-master mappings, added683,727 observations, and resolved its remaining primary/auxiliary requests. That snapshot is preserved in BSE_REMAINING_211.md. This follow-up addresses the six identities absent from that equity-only master.

## New dated mappings and collection

The official BSE bhavcopy for23November2026 contains exact unique ISIN/code matches for three units in series IF, although they are absent from the Equity master. Capture SHA `91f39965091fd2469c4c681af15fc8f2915fa7710feb13bc90c9cee31fd00480`; source: [https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_20261123_F_0000.CSV](https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_20261123_F_0000.CSV). All mappings are generated from the original checksum-verified archive and the retained NSE membership snapshot, not names or manually copied issuer codes.

| Symbol | BSE code | First returned date | Latest returned date | Observations |
|---|---|---|---|---:|
| EMBASSY | 542602 | 2019-04-01 | 2026-11-23 | 1,896 |
| BIRET | 543261 | 2021-02-16 | 2026-11-23 | 1,430 |
| BAGMANE | 544758 | 2026-05-14 | 2026-11-23 | 133 |

3,459 observations were added. Separate BSE coverage now contains **498 priced instruments / 2,320,507 observations**. Warehouse totals: **4,542,702 distinct series/date observations**, 4,544,662 source versions and 18,173 raw source payloads. Primary NSE membership is unchanged at500priced/501records. All498 mapped BSE instruments have processed request windows; since-inception and historical identity are not certified.

The reusable registry is data/public_collection/bse_supplemental_mapping.json. The loader verifies capture metadata/body hashes, official BSE archive URL, publication date, cash-market/source/unit series, unique exact ISIN and six-digit code, and refuses contradictory mappings. Units are labelled INRperlistedunit; their ticker basis is the dated bhavcopy, not the price CSV. Observations explicitly retain historical-code-continuity-unverified status. No prices are spliced into NSE or adjusted.

## Remaining three records

| Record | Verified local status | Handling |
|---|---|---|
| BSE | NSE history from2017-02-03;2,429 observations through2026-11-23 | No verified BSE mapping; retain NSE data and do not invent a BSE code. This review does not establish exchange-listing exclusivity. |
| CDSL | NSE history from2017-06-30;2,330 observations through2026-11-23 | Same handling; no unsupported cross-exchange history. |
| DUMMYHEG | No traded-price observations;NSE Indices confirms a dummy corporate-action index inclusion | Retain the source membership record, but do not turn the index placeholder's zero into a traded-price bar. |

The [NSE Indices notice dated3September2026](https://niftyindices.com/Press_Release/ind_prs03092026.pdf) describes DUMMYHEG's zero-price index inclusion effective7September2026 following the HEG demerger. Both PDF pages were rendered and inspected; immutable PDF SHA `5086c32763739c50f450a6bbbf0c7fa648ea8ac918b4bb3748e96471c77a211a` is retained under unmatched_evidence. This is evidence of index treatment, not permission to fabricate market quotes. Classification details are in data/public_collection/unmatched_identity_reviews.json.

## Verification

- Independent raw/request verification passed all108 windows and3,459 rows. Zero-byte windows: 93; new conflicting-date groups: 0. Empty responses are not proof of nontrading.
- Three modern bhavcopy OHLCV samples matched. All three2000annual-versus-half-year cases were empty and remain review; all three2007bhavcopy cases were absent and were not counted as matches.
- Full storage verification passed18,173 raw hashes and4,544,662 observation payload hashes, SQLite and source references. A completed initial report had an interrupted shell exit143; that report is preserved and a clean-exit confirmation rerun passed.
- All4,541,203 earlier source versions remained unchanged. Fingerprint: `71311961c01c69d8cbf50574db2a754aaf10356c5f345cddc9e9ead5fea43e5d`.
- Cached replay inserted zero observations and had zero failures. The sole initial BIRET1996moved-page response was preserved; one ordinary later response was empty. Its original failure was not erased.
- All229 project tests passed, including five new identity tests covering wrong date/ISIN/series/exchange/code, ambiguous/contradictory mappings, capture tampering and default-workflow preservation.

## Remaining collection work

The mapped-request queue is empty. Original listing/pre1991history, historical identity/ISIN changes, source gaps, calendars and existing quarantined values remain explicit collection/verification work. No strategy or backtest study was run. One collection milestone remains open; four research milestones remain deferred.

Artifacts: outputs/bse-unmatched-review-20261127 contains source captures, dated identity rows, targeted-master empty responses, mapping/batch plans, original/recovered manifests, raw/source/storage/preservation/replay results, coverageCSV/JSON and the classification review.

Live site verification passed at http://127.0.0.1:8521/: collection API reports 498 BSE instruments and 500 priced NSE records out of 501 membership records. CSV exports matched all 3,459 new rows, their BSE codes, listed-unit labels and historical-identity qualifiers. Evidence: `outputs/bse-unmatched-review-20261127/site_verification.json`.
