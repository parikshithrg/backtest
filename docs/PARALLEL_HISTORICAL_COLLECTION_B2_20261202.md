# Parallel historical collection, batch 2 — 2 December 2026

Added **15,819 source observations in six separate BSES/HDFC/ORIENTBANK series**: 15,709 EQ +110 AE. All are distinct series/date observations. Three primary-source evidence queues ran in parallel; a single locked writer imported the batch. The complete registered native bhavcopy inventory through 2023 was searched, rather than only archives in the older gap worklist. No new price archive download was needed.

## Data added

| Series | Observations | First observed | Last observed |
|---|---:|---|---|
| NSE_LEGACY:BSES:AE | 47 | 1998-03-03 | 1998-12-29 |
| NSE_LEGACY:BSES:EQ | 2,333 | 1994-11-03 | 2004-03-11 |
| NSE_LEGACY:HDFC:AE | 36 | 1998-01-22 | 1998-12-29 |
| NSE_LEGACY:HDFC:EQ | 7,128 | 1994-11-03 | 2023-07-12 |
| NSE_LEGACY:ORIENTBANK:AE | 27 | 1998-06-24 | 1998-12-21 |
| NSE_LEGACY:ORIENTBANK:EQ | 6,248 | 1995-02-08 | 2020-03-20 |

These start dates are literal archive observations, not certified IPO or original-listing dates. Security/ISIN continuity before dated evidence anchors remains unverified.

## Dated boundaries

- **BSES:** [NSE/CML/4834](https://nsearchives.nseindia.in/content/circulars/cmls4834.htm), issued 27 February 2004, changes BSES Limited / BSES to Reliance Energy Limited / REL effective 12 March 2004. BSES collection ends 11 March. Relation to RELINFRA is explicitly a multistep ticker association, using the [registered NSE symbol-change CSV](https://nsearchives.nseindia.com/content/equities/symbolchange.csv): BSES→REL 12 March 2004, REL→RELINFRA 16 May 2008. Both steps match literal register rows. This is a rename, not a claimed merger or uninterrupted economic price series. RELINFRA remains outside the current500 snapshot.
- **HDFC:** [NSE/CML/57423](https://nsearchives.nseindia.in/content/circulars/CML57423.pdf), issued 4 July 2023, explicitly suspends HDFC EQ from 13 July, closing trading 12 July. The [issuer announcement](https://www.hdfc.bank.in/press-release/2023/q2/hdfc-ltd-to-merge-into-hdfc-bank-effective-july-1-2023) separately confirms merger into HDFC Bank legally effective 1 July. Legal merger effectiveness is not substituted for the trading cutoff.
- **ORIENTBANK:** [NSE/CML/43819](https://nsearchives.nseindia.in/content/circulars/CML43819.pdf), issued 11 March 2020, explicitly suspends from 23 March, closing trading 20 March. The [issuer filing hosted by NSE](https://archives.nseindia.com/corporate/ORIENTBANK_05032020173122_ShareExchangeRatio.pdf) corroborates amalgamation into Punjab National Bank. Its cutoff differs from CORPBANK, so no shared cutoff was assumed.

No successor stock prices were spliced in, and no share conversion, corporate-action adjustment or earlier ISIN fill was made. AE stays within the reviewed 15 January–31 December 1998 window under CMTR446. Literal source ISINs remain visible: 10,666 blanks, 2,987 INE001A01036 and 2,166 INE141A01014. These raw unadjusted security histories are not admitted backtest inputs.

## Parser and collection checks

One registered native archive, `cm13JUL2020bhav.csv.zip`, reports its timestamp as **13-Jul-20**. Initial strict staging rejected the format; no data was imported by that failed scan. The collection parser now accepts a short year only when exactly one explicit full archive-session anchor matches the raw day/month/two-digit year. The scan derives this full date from the preserved native URL. It does not use a rolling century pivot. The original short timestamp and resolution basis are retained in the stored HDFC row and CSV export. An optimized repeat scan verifies distinct timestamp strings once per archive rather than reparsing the same timestamp on every unrelated stock row. Interrupted read-only scans and initial format rejection did not write price data.

**337 tests passed**, including seven new cases for cash-market cutoffs, different bank suspension dates, unambiguous short-year anchoring, raw timestamp retention, multistep ticker qualification, native CSV header validation and unreviewed-policy rejection. The same collector now accepts an explicit reviewed policy file; the previous frozen policy and default command remain supported.

Independent checks covered all **15,819 raw rows /110,733 numeric cells**, literal dates/ISINs, all six CSV exports and **7,251 archive hashes/receipt counts**. All seven policy-source hashes/signatures passed; relevant suspension PDFs were rendered and visually inspected by the evidence queues. Offline full collector replay inserted **zero duplicates** and retained receipt counts totalling 15,819.

Full warehouse storage integrity passed **18,242 registered source hashes /4,829,208 observation-payload hashes**, with no errors. All **4,813,389 prior observation versions** retain fingerprint `b2afa36931d98cc06df69bf0e59b823055aa077ba7842644bdfd4d765bc3871e`.

**117 source OHLC inconsistencies remain unchanged and flagged** in this batch. Checks establish source fidelity and preservation, not independently verified price accuracy, historical security continuity or clean-candle execution eligibility. No strategy, readiness audit or live-site verification ran.

## Current inventory and next work

Warehouse: **4,725,575 distinct observations; 4,829,208 source versions; 18,242 sources; 1,130 registered series (1,129 populated)**. The ordinary current NSE universe remains 500 priced stocks. Ordinary-stock gaps remain34,746; three ELGIEQUIP W1/N2 cases and13 calendar questions remain open.

The unresolved historical AE queue is now **53 symbols /261 rows**, down from56/371. These three symbols now have dated boundary classifications and separate histories; complete earlier identity continuity remains qualified. Next high-volume queues include MTNL, USHAINDIA, CASTROL, TNPL and NIIT. The latest queue is saved under this batch; prior frozen queues are retained.

**One of four collection milestones remains open—25% by milestone count**, not a missing-data or remaining-effort percentage. Four research milestones remain deferred. The lean 500-stock readiness plan remains gated until collection scope is signed off and an immutable snapshot is prepared. Completed copper tables stay closed.

## Reproduction

```sh
python3 scripts/collect_historical_symbol_slices.py --plan outputs/parallel-collection-b2-20261202/batch --output outputs/parallel-b2-replay-new --policy data/public_collection/identity_evidence/parallel_symbol_slices_b2_20261202.json
```

Use a fresh output directory. Native research evidence is under `outputs/parallel-collection-b2-20261202/{bses,hdfc,orientbank}`. Raw candidates, frozen archive list, raw-row checks, six exports, anomalies, remaining queue, tests, storage and preservation checks are under its `batch` folder.
