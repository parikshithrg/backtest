# BSE collection expansion — batch 3

25 November 2026. Public data collection/storage only; no strategy or engine changes.

Follow-up: [batch 4](BSE_EXPANSION_BATCH4.md) subsequently added 25 histories on 26 November. Figures below describe batch 3.

## Results

| Measure | Result |
|---|---:|
| Additional priced histories | 25 |
| Annual windows reviewed | 900 |
| Additional distinct BSE observations / source versions | 194,195 |
| Conflicting-date groups quarantined | 295 |
| Zero-byte windows kept for review | 60 |
| Total priced BSE histories | 61 |
| Total BSE observations | 462,431 |
| Warehouse distinct series/date observations | 2,684,626 |
| Warehouse observation source versions | 2,686,586 |
| Warehouse raw source payloads | 10,166 |
| NSE priced instruments / official membership records | 500 / 501 |
| Exact-mapped supplementary BSE histories pending | 434 |

BSE quotes remain separate from NSE quotes. Current master/ISIN mapping does not establish historical code continuity or IPO-to-date completeness. Source conflicts retain every numeric variant and contribute no selected price on the disputed date. Empty responses are not proof of nontrading. The primary NSE population and its recorded coverage gaps remain unchanged.

## New histories

| Symbol | First returned BSE date | Latest returned date | Observations |
|---|---|---|---:|
| ADANIENT | 1994-11-25 | 2026-11-23 | 7,710 |
| AEGISLOG | 1992-03-02 | 2026-11-23 | 7,483 |
| ATUL | 1992-03-03 | 2026-11-23 | 7,542 |
| AUROPHARMA | 1995-04-10 | 2026-11-23 | 7,586 |
| BBOX | 1992-03-02 | 2026-11-23 | 7,424 |
| BRITANNIA | 1991-01-02 | 2026-11-23 | 8,449 |
| CANFINHOME | 1991-01-02 | 2026-11-23 | 8,242 |
| CARBORUNIV | 1992-11-13 | 2026-11-23 | 7,620 |
| CGPOWER | 1992-03-02 | 2026-11-23 | 7,617 |
| CRISIL | 1995-05-02 | 2026-11-23 | 7,375 |
| CUMMINSIND | 1991-01-03 | 2026-11-23 | 8,445 |
| EIDPARRY | 1992-03-13 | 2026-11-23 | 7,497 |
| ELGIEQUIP | 1991-01-03 | 2026-11-23 | 8,423 |
| EXIDEIND | 1992-03-11 | 2026-11-23 | 7,596 |
| GILLETTE | 1991-01-02 | 2026-11-23 | 8,606 |
| GODFRYPHLP | 1992-03-02 | 2026-11-23 | 7,337 |
| GRAPHITE | 1991-01-03 | 2026-11-23 | 8,213 |
| INDIACEM | 1995-05-05 | 2026-11-23 | 7,740 |
| JBMA | 2004-12-17 | 2026-11-23 | 5,300 |
| MARICO | 1996-05-02 | 2026-11-23 | 7,411 |
| MFSL | 1992-03-02 | 2026-11-23 | 7,473 |
| SCHAEFFLER | 1991-01-03 | 2026-11-23 | 8,522 |
| SHRIRAMFIN | 1991-01-09 | 2026-11-23 | 8,398 |
| TRIDENT | 1993-09-10 | 2026-11-23 | 7,692 |
| ZENSARTECH | 1991-01-02 | 2026-11-23 | 8,494 |

## Source exception and recovery

The initial AEGISLOG 1994 annual request returned an HTML response redirected to the official `api.bseindia.com/error_Bse.html` moved-page destination. It was rejected as non-CSV, with no partial imports. One ordinary request to the identical URL later returned zero bytes. The original response, retry response and both capture records are preserved. The window was recorded as source review, with no manufactured quote.

A focused cached Aegis replay recorded that window. The [resolved manifest](../outputs/bse-expansion-v2/resolved_manifest.json) contains all 900 unique windows and fingerprints both original parent manifests. Existing successful windows were not replaced. The [initial manifest](../outputs/bse-expansion-v2/collection_result.json) still shows the original rejected response; the exception was not erased.

The client now refuses to reuse only that exact known moved-page destination as cached price data, making one ordinary same-URL request on a later attempt. Valid cached responses are reused. HTTP refusals, including 403/429, are not retried or bypassed. Three new tests cover original-capture preservation, cache reuse and no refusal retries.

## Verification

| Check | Result |
|---|---|
| Independent raw values, request identity and quarantine evidence | All 194,195 observations and 900 windows passed; 295 conflict groups excluded and 60 zero-byte labels verified |
| Annual 2000 versus two half-year requests | 24 nonempty histories match; one empty case remains review |
| Separate BSE bhavcopies | All 50 stock/date comparisons match on OHLC and volume |
| Full warehouse storage check | 10,166 source payloads and 2,686,586 observation hashes, SQLite integrity and references passed |
| Before/after existing-data fingerprint | All 2,492,391 pre-existing source versions, including earlier BSE/NSE/macro observations, unchanged |
| Cached 25-stock replay | Zero inserts, zero failures |
| Full test suite | 213 passed |
| Live API/download | HTTP 200; 61 BSE histories, primary NSE 500/501, Marico CSV 7,411 rows with BSE provenance |

These checks establish raw reproduction and sampled consistency between BSE publications. They do not certify historical economic continuity, complete exchange calendars, provider-wide accuracy or suitability for execution studies.

## Evidence and next work

[Batch plan](../outputs/bse-expansion-v2/batch_plan.json), [coverage CSV](../outputs/bse-expansion-v2/coverage_summary.csv), [independent raw verification](../outputs/bse-expansion-v2/raw_verification.json), [publication/window comparisons](../outputs/bse-expansion-v2/source_comparisons.json), [storage verification](../outputs/bse-expansion-v2/storage_integrity.json), [existing-data proof](../outputs/bse-expansion-v2/existing_data_unchanged.json), [ordinary retry evidence](../outputs/bse-expansion-v2/ordinary_retry_evidence.json), [retry capture verification](../outputs/bse-expansion-v2/retry_capture_verification.json), [cached replay](../outputs/bse-expansion-v2/repeat_check/collection_result.json), [next queue](../outputs/bse-expansion-v2/next_batch_plan.json).

Continue with:

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_bse_history.py --next-uncollected 25
```

There are 434 exact-mapped BSE histories still pending processed source windows, plus six membership records lacking an exact link in the active-equity BSE master. Earlier codes, original listings and pre-1991 sources also remain unresolved. One collection milestone remains open; four original research milestones remain deferred.
