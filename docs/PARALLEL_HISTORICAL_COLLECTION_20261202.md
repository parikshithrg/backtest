# Parallel historical collection — 2 December 2026

Three independent primary-evidence queues ran in parallel: ARVINDMILL, RANBAXY and CORPBANK. A fourth review checked the three unresolved ELGIEQUIP W1/N2 rows. Source scans and independent checks ran concurrently; price imports used one locked warehouse writer.

Added **14,145 raw quotes**, comprising **13,874 EQ + 271 AE**, to six separate historical symbol/security slices. None was spliced into current-stock histories or admitted to a trading/backtest engine.

## Boundaries and results

| Historical symbol | EQ quotes | AE quotes | First EQ observed | Last EQ observed | Evidence |
|---|---:|---:|---|---|---|
| ARVINDMILL | 3,399 | 122 | 1994-11-07 | 2008-07-04 | Rename to ARVIND effective 7 July 2008 |
| RANBAXY | 5,049 | 82 | 1994-11-10 | 2015-04-01 | Merger suspension effective 6 April 2015, explicitly closing 1 April |
| CORPBANK | 5,426 | 67 | 1997-12-05 | 2020-03-19 | Suspension effective 20 March 2020, closing 19 March |

ARVINDMILL is an old symbol before a documented rename, **not a merger predecessor**. [NSE/CML/10895](https://nsearchives.nseindia.in/content/circulars/cmls10895.htm), 26 June 2008, establishes the name/ticker boundary. It does not certify uninterrupted earlier economic/security continuity; ARVIND is outside the current constituent snapshot.

Ranbaxy is a separate merged predecessor related to Sun Pharmaceuticals Industries Limited. [NSE/CML/29253](https://nsearchives.nseindia.in/content/circulars/CML29253.pdf), 25 March 2015, supplies the cash-market cutoff; derivative notice FAOP29256 is corroboration only.

Corporation Bank is a separate merged predecessor related to Union Bank. [NSE/CML/43832](https://nsearchives.nseindia.in/content/circulars/CML43832.pdf), 12 March 2020, supplies the cash-market cutoff. The [company filing hosted by NSE](https://archives.nseindia.com/corporate/CORPBANK_05032020190616_CORPBANK_RD.pdf), 5 March 2020, confirms amalgamation into Union Bank effective 1 April 2020. Relevant native PDF page 1 was rendered and visually checked; embedded later pages in the company filing produce Poppler warnings and were not used for price conversion.

The initial gap-evidence archive list ended Corporation Bank at 1 February 2020. Searching registered sources outside that list recovered **32 additional cached tail archives/quotes** from 3 February through 19 March. They are now included; 1 February was not treated as the last trading date. No new historical bhavcopy download was needed.

All AE collection remains bounded to 15 January–31 December 1998 under the previously reviewed dated definition. Literal source ISINs were retained: **11,152 blanks; 891 INE112A01015; 1,164 INE112A01023; 938 INE015A01028**. Older blanks were not filled from later masters. Different source ISINs and unadjusted prices remain visible; no capital-action adjustment or exchange-ratio calculation was made. First observed dates are not original-listing certifications.

## Verification and expedited collection implementation

- **323 tests passed**, including six new historical-slice boundary/identity tests and two stored-receipt accounting tests.
- All **14,145 raw rows / 99,015 numeric cells** checked against a separate literal CSV extraction; native symbols, dates, ISINs and row references match.
- **6,189 archive hashes**, six full CSV exports and all per-source receipt counts checked. All five policy-source hashes/signatures passed.
- Full storage integrity: **18,236 registered sources / 4,813,389 observation-payload hashes**, no errors.
- All **4,799,244 prior observation versions** preserved with fingerprint `c66d51f88d9b4f2a8175c08b913c3af013aae4acdd571de111cb462c26e32367`.
- Full offline collector replay inserted **zero duplicates** and retained all 6,189 receipt entries totalling 14,145 stored rows. No network calls in replay.

**107 source OHLC range inconsistencies were retained unchanged and flagged**. Raw source fidelity does not establish clean-candle or execution admission, independent price accuracy, or complete historical security identity. No live site verification was performed.

A repeated per-source full-table receipt query was detected during import. That first transaction was interrupted and its rollback to 4,799,244 prior versions was verified before rerunning. Receipts now use bounded, indexed series scans through `collection_receipts.policy_source_counts`; both this collector and the earlier merger collector use the helper. Its replay semantics count stored rows, even when new inserts are zero. The interrupted-run audit is preserved.

## ELGIEQUIP queue

Both the main review and independent review verified the three literal excluded rows: W1 on 25/26 September 1997 and N2 on 12 November 1997. The reviewed cached 1997 metadata has no ELGI-specific definition. Peer prices or modern series meanings do not establish historical security type or units. **All three cases remain unresolved and excluded from ordinary EQ; zero gap closures.** This bounded source search is not proof that no historical notice exists.

## Inventory and remaining work

Warehouse: **4,709,756 distinct observations / 4,813,389 source versions / 18,236 registered sources / 1,124 registered series (1,123 populated)**. Ordinary current NSE stocks remain **500**. Ordinary-stock gaps remain **34,746**, with **13 calendar questions** and the **three ELGI series cases** still open.

The raw AE classification queue decreased from 59 symbols / 642 rows to **56 symbols / 371 rows**. These three symbols now have dated boundary classification and separate raw histories; complete earlier identity continuity is still qualified. Next high-volume queues: BSES (47 AE rows), MTNL (39), HDFC (36), USHAINDIA (36), ORIENTBANK (27). Use the latest queue under this batch output, retaining earlier frozen inventories.

**One of four collection milestones remains open—25% by milestone count**, not the percentage of missing data or remaining effort. Four research milestones remain deferred. Completed copper tables stay closed.

## Reproduce

```sh
python3 scripts/collect_historical_symbol_slices.py --plan outputs/parallel-evidence-20261202/batch --output outputs/parallel-symbol-replay-new
```

Use a fresh output directory. Policy: `data/public_collection/identity_evidence/parallel_symbol_slices_20261202.json`. Evidence queue folders are under `outputs/parallel-evidence-20261202/{arvind,ranbaxy,corpbank,elgi}`; the combined batch holds immutable run results, raw extraction, exports, anomaly list, remaining queue, tests and verification records.
