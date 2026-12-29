# BSE collection expansion — batch 5

26 November 2026. Public-data collection/storage only. Saved backfill cutoff: 24 November 2026. No strategy or engine work.

## Results

| Measure | Result |
|---|---:|
| Additional priced BSE histories | 25 |
| Annual windows reviewed | 900 |
| Additional distinct observations / source versions | 194,385 |
| New conflicting-date groups quarantined | 420 |
| Zero-byte windows retained for review | 84 |
| Total priced BSE histories | 111 |
| Total BSE observations | 844,200 |
| Warehouse distinct series/date observations | 3,066,395 |
| Warehouse observation source versions | 3,068,355 |
| Warehouse raw source payloads | 11,784 |
| Primary NSE priced instruments / official records | 500 / 501 |
| Exact-mapped supplementary BSE histories pending | 384 |

The BSE series remain separate from NSE. Current-ISIN matching does not establish historical economic continuity, adjusted returns or full IPO coverage. Conflicting dates retain every variant in review evidence without choosing a price; zero-byte responses do not prove nontrading.

## New histories

| Symbol | First returned BSE date | Latest returned date | Observations |
|---|---|---|---:|
| ABREL | 1991-01-03 | 2026-11-23 | 8,704 |
| AMBUJACEM | 1991-01-02 | 2026-11-23 | 8,693 |
| APOLLOHOSP | 1991-01-03 | 2026-11-23 | 8,561 |
| ASHOKLEY | 1991-01-02 | 2026-11-23 | 8,706 |
| ASIANPAINT | 1991-01-03 | 2026-11-23 | 8,706 |
| BAJFINANCE | 1995-05-02 | 2026-11-23 | 7,503 |
| BEML | 1995-05-02 | 2026-11-23 | 7,549 |
| CESC | 1995-05-02 | 2026-11-23 | 7,575 |
| EIHOTEL | 1991-01-03 | 2026-11-23 | 8,691 |
| ESCORTS | 1991-01-02 | 2026-11-23 | 8,713 |
| GRASIM | 1991-01-02 | 2026-11-23 | 8,696 |
| HEGAM | 1991-03-08 | 2026-11-23 | 8,469 |
| HEROMOTOCO | 1992-03-02 | 2026-11-23 | 7,603 |
| INDHOTEL | 1993-03-12 | 2026-11-23 | 8,286 |
| IPCALAB | 1994-05-06 | 2026-11-23 | 7,937 |
| JINDALSAW | 1992-03-02 | 2026-11-23 | 7,616 |
| KOTAKBANK | 1995-05-02 | 2026-11-23 | 7,631 |
| M&M | 1991-01-02 | 2026-11-23 | 8,708 |
| NATCOPHARM | 1995-04-17 | 2026-11-23 | 7,631 |
| SHREECEM | 1992-03-02 | 2026-11-23 | 7,487 |
| SHRIPISTON | 2025-02-04 | 2026-11-23 | 445 |
| TATACONSUM | 1991-01-03 | 2026-11-23 | 8,687 |
| TRENT | 1992-03-02 | 2026-11-23 | 7,628 |
| UNOMINDA | 2004-08-24 | 2026-11-23 | 5,472 |
| VOLTAS | 1991-01-03 | 2026-11-23 | 8,688 |

## Verification

- Independent raw-value, request-identity and quarantine checks passed for all 194,385 observations and 900 windows, including all 420 conflicting-date groups and 84 zero-byte cases.
- Annual-2000 data matched two half-year requests for 23 nonempty stock histories. Both sides were empty for SHRIPISTON and UNOMINDA; those remain review cases.
- All 49 available BSE bhavcopy stock/date comparisons matched on OHLC and volume. SHRIPISTON on 2 January 2007 was absent in both publications and was not counted as a match.
- Full storage verification passed for 11,784 raw sources and 3,068,355 observation payload hashes, SQLite integrity and source references.
- All 2,873,970 previously stored source versions, including prior BSE/NSE/macro series, are unchanged. Ordered fingerprint: `61c453ba9c06bc90265f905fdc870f475ba16daf465d0cdbfd7251177d706533`.
- A full cached replay inserted zero observations and reported zero failures.
- The new recovery operation was repeated from valid cache: zero new captures, zero observations inserted in recovery, and 900 resolved windows.
- All 222 project tests passed after the recovery workflow additions.
- Live collection API returned HTTP 200 with 111 BSE histories and unchanged NSE 500/501. Asian Paints CSV export returned 8,706 rows with BSE provenance.

The publication comparisons use two sources from BSE. These are reproduction, preservation and sampled-consistency checks, not provider-wide price accuracy or historical identity certification.

## Source exception and reusable recovery

UNOMINDA's 2002 request returned the official BSE moved-page HTML response and was rejected as non-CSV. The original capture and initial failure are preserved. One ordinary later request to the same URL returned zero bytes, recorded as review without an inferred price.

The recovery procedure is now reusable:

```bash
python3 scripts/recover_bse_batch.py \
  --manifest outputs/bse-expansion-v4/collection_result.json \
  --output outputs/bse-expansion-v4/source_review_resolution
```

It processes only known official moved-page responses or already-valid cached replacements for failed windows. HTTP refusal errors are excluded. Successful source windows cannot be replaced; their quarantine details survive merging. Unresolved failures remain failures. The resolved manifest retains original exceptions and fingerprints both parent manifests. Use a fresh output directory for another completed recovery run to preserve its evidence.

Six new checks cover refusal/foreign-host rejection, zero-byte review without invented prices, unresolved failures, source/quarantine preservation, incorrect code/unrequested-symbol rejection and reuse of an already recovered cache. An actual repeat produced no new captures or inserted observations.

## Evidence and continuation

[Batch plan](../outputs/bse-expansion-v4/batch_plan.json), [stock coverage CSV](../outputs/bse-expansion-v4/coverage_summary.csv), [initial manifest](../outputs/bse-expansion-v4/collection_result.json), [resolved manifest](../outputs/bse-expansion-v4/source_review_resolution/resolved_manifest.json), [retry evidence](../outputs/bse-expansion-v4/source_review_resolution/source_retry_evidence.json), [raw verification](../outputs/bse-expansion-v4/raw_verification.json), [source comparisons](../outputs/bse-expansion-v4/source_comparisons.json), [storage check](../outputs/bse-expansion-v4/storage_integrity.json), [preservation check](../outputs/bse-expansion-v4/existing_data_unchanged.json), [cached recovery repeat](../outputs/bse-expansion-v4/recovery_repeat_check.json), [next queue](../outputs/bse-expansion-v4/next_batch_plan.json).

Continue the saved historical queue with:

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_bse_history.py --next-uncollected 25
```

There are 384 exact-mapped BSE histories pending processed windows, six membership records without an exact active-equity BSE master link, and unresolved older-code/original-listing/pre-1991 coverage. One collection milestone remains open. Four original research milestones remain deferred.

Follow-up: [batch 6](BSE_EXPANSION_BATCH6.md) added 25 histories; figures above remain the batch-5 snapshot.
