# Merger-predecessor collection — 2 December 2026

Added **7,531 raw quotes in six standalone predecessor-security series** from 3,273 cached, hash-verified NSE archives. ICICI Limited is separate from ICICI Bank; old RELPETRO and IPCL are separate from Reliance Industries. These are not ticker aliases or backward extensions of successor stock prices.

## Dated cash-market boundaries

- ICICI Limited, literal symbol ICICI: suspended effective 31 May 2002 for amalgamation with ICICI Bank. Last permitted collection date: 30 May. [NSE/CML/3390](https://nsearchives.nseindia.in/content/circulars/cmls3390.wri).
- Reliance Petroleum Limited, literal symbol RELPETRO: suspended effective 10 October 2002 for amalgamation with Reliance Industries. Last permitted collection date: 9 October. [NSE/CML/3625](https://nsearchives.nseindia.in/content/circulars/cmls3625.htm).
- Indian Petrochemicals Corporation Limited, literal symbol IPCL: suspended effective 5 October 2007, closing trading on 4 October, for amalgamation with Reliance Industries. [NSE/CML/9471](https://nsearchives.nseindia.in/content/circulars/cmls9471.htm).

EQ uses these cash-market notices, not inferred derivative expiry dates. Native originals and exact discovery captures are preserved. The 2002 metadata contains some misleading subjects (e.g. CML3387); native document bodies determine relevance. Unrelated fetched notices are retained as research evidence, not price-import policies. Reviewed AE scope remains 15 January–31 December 1998 under CMTR446.

## Data added

| Security series | Quotes | First observed | Last observed |
|---|---:|---|---|
| NSE_LEGACY:ICICI:AE | 218 | 1998-01-15 | 1998-12-29 |
| NSE_LEGACY:ICICI:EQ | 1,868 | 1994-11-07 | 2002-05-30 |
| NSE_LEGACY:IPCL:AE | 147 | 1998-01-16 | 1998-12-31 |
| NSE_LEGACY:IPCL:EQ | 3,212 | 1994-11-07 | 2007-10-04 |
| NSE_LEGACY:RELPETRO:AE | 143 | 1998-01-15 | 1998-12-31 |
| NSE_LEGACY:RELPETRO:EQ | 1,943 | 1994-11-30 | 2002-10-09 |

**7,023 EQ quotes and 508 AE quotes**. Earliest dates are observations in available archives, not certified original listing dates. All 7,531 source rows lack historical ISIN values; none was filled from successor/current master data. Earlier identity continuity is unverified, including IPCL quotes predating the listing date shown by a modern NSE quote page. These records require historical identity reconciliation before any continuous-security study. RELPETRO here is the historical security involved in the 2002 merger, not an assumed mapping to a later petroleum listing.

No share-exchange ratio, cash entitlement, bonus/split adjustment or merged continuous price series was calculated. No strategy or backtest ran. Current tradable-stock universe remains 500; no ordinary-stock gaps were closed.

## Validation

- All **315 tests passed**, including six new merger-boundary, separate-identity, AE scope, successor-symbol exclusion and policy integrity tests.
- Verified all 7,531 rows against independently staged raw CSV records, **52,717 numeric cells**, literal symbols, dates, source rows, missing ISINs and relationship labels.
- Six complete CSV exports checked. All 3,273 source receipts reconcile to inserted per-archive counts. Offline parser replay reproduced the exact source/date set without network calls or price writes.
- Hash-verified 14 newly acquired native research documents and two dated annual discovery captures. Four policy sources include the three suspension notices plus the previously accepted AE definition.
- Full storage integrity: **18,231 source hashes / 4,799,244 observation-payload hashes**, no errors.
- All **4,791,713 prior source versions** preserved with fingerprint `bee0bc6aaf20ad5b0bd87ee78b9b539a95bb44f5aceb3b436ddab399b734eda5`.

**118 new source OHLC range inconsistencies were retained unchanged and flagged.** See `raw_anomalies.json`. These checks establish faithful source collection and preservation, not clean-candle admission, independent price accuracy or full identity continuity. No live site verification was performed.

## Inventory and next work

Warehouse: **4,695,611 distinct observations; 4,799,244 source versions; 18,231 registered sources; 1,118 registered series / 1,117 populated**. Prior inventory and raw files remain preserved. Three queue symbols now have documented merger-boundary classification and separately collected histories; their earlier identity is still qualified. Remaining unmapped AE queue: **59 symbols / 642 rows**, saved alongside this report’s run outputs. Ordinary-stock gaps remain 34,746; three ELGIEQUIP W1/N2 cases and 13 calendar questions remain.

Next: dated evidence for remaining high-volume symbols (ARVINDMILL, RANBAXY, CORPBANK), with membership scope and merger continuity kept separate. Previously completed copper tables remain closed. **One of four collection milestones remains open—25% by milestone count**, not a missing-data or remaining-effort percentage. Four research milestones remain deferred.

## Reproduction

Use a fresh output directory to preserve frozen run artifacts:

```sh
python3 scripts/collect_merger_predecessors.py --plan outputs/predecessor-boundaries-20261202 --output outputs/merger-predecessor-replay-new
```

The original run policy is `data/public_collection/identity_evidence/merger_predecessors_20261202.json`; raw inputs, validation, exports and remaining queue are in `outputs/predecessor-boundaries-20261202/`.
