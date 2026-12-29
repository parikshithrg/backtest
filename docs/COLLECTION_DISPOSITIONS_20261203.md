# Collection evidence dispositions — 3 December 2026

Created a reproducible collection ledger of **321 stock-history tickets covering34,746 observed-reference absences across182stocks**. Every original stock/date case is preserved. A missing observation relative to the union of other stocks’ dates is **not proof that a trade or quote should exist**. This ledger classifies remaining evidence work; it does not fill prices, certify history, close ordinary-equity gaps or admit a backtest.

## Stock-history ledger

| Evidence category | Reference-date cases | Disposition |
|---|---:|---|
| Separate BSE quote exists; dated cross-exchange identity remains unverified |22,864|Retain BSE separately; require dated security/code/ISIN evidence before any continuity claim|
| No matching row under reviewed NSE identifiers |11,867|Retain absence; retry only when new native bytes or dated listings/dealings/suspension evidence becomes available|
| Conflicting BSE source rows |5|Keep quarantine; do not select a preferred price|
| Historical series cases with unresolved definitions |3|ELGIEQUIPW1/N2; no ordinary-equity eligibility assumed|
| Historical AE definition clarified, ordinary EQ absence retained |7|VSNL AE is stored separately; definition clarification does not recover seven EQprices|

Each ticket has a stable symbol/task ID, original dates, evidence counts, case-manifest hash and concrete new-evidence trigger. Full per-date records retain archive/source references. The321tickets combine repeated dates for the same symbol/task; they are not321different stocks or proofs of321independent defects. The ledger recommends against rereading unchanged verified archives. These recommendations are advisory: existing collector retry scheduling was not changed.

## Five conflicts independently inspected

| Stock | Date | Source close values |
|---|---|---|
|BPCL|9July1998|325 /323|
|BSOFT|5November2001|17.55 /19|
|CONCOR|21December1998|240 /239.20|
|HEGAM|29October2001|31.50 /34|
|TATACOMM|26February1999|690 /680|

For each case, the two different rows occur **inside one official annual BSE CSV**, not two independent providers. All raw CSV fields, line numbers, issue IDs, native/capture hashes and the corresponding NSEsource archive hash were preserved and checked. No accepted BSErow or ordinary NSEquote exists for those five dates in the collection. An official same-date bhavcopy or publisher correction explaining the rows is the next useful evidence, with historical identity still separately qualified. No favorable selection was made.

The seven VSNLcases were also independently checked against their separate15-row AEseries and source definitions: raw dates, row references and numeric values match. **Zero of the ten original ordinary-series dates acquired an EQobservation.**

## One failed request retried

The archive request for **6September1995** remains failed. Its original record reports a non-ZIP response. A fresh, single bounded request to the [official NSE archive](https://nsearchives.nseindia.com/content/historical/EQUITIES/1995/SEP/cm06SEP1995bhav.csv.zip) again returned **HTTP200/application-zip with zero bytes**. The new capture and prior capture are both preserved; their empty-body SHA256is identical. No ZIP or price data was imported. A zero-byte response neither proves a market holiday nor proves a valid archive exists.

The request table currently contains1FAILED,128UNAVAILABLE,1IMPORTED_LOCAL and1,255IMPORTED records, with no other pending statuses. These are statuses of this particular request ledger, **not counts of missing trading sessions or all historical archives**. Much locally imported history is outside this ledger. Default retry behavior and the original FAILEDentry were preserved; the new evidence is linked from the disposition packet. Future work should use a valid replacement response or an independently identified official source, rather than repeatedly parsing the same empty bytes.

## Macro/source inventory checked

| Class | Populated series | Series-period observations |
|---|---:|---:|
|Commodities|45|166,732|
|Forex|6|34,260|
|Indices|2|12,040|

All53macro/indexseries are populated. Their213,032combined observations are **series/period records, not213,032distinct sessions**, and mix daily, monthly and annual definitions. The only unpopulated warehouse series is **NSE:DUMMYHEG**, the known index placeholder. It is not an uncollected real stock. There remain500priced ordinary current NSEstocks.

All seven saved1962–1968copper tables are complete: zero saved tables await extraction. Published quotation bounds and different definitions stay separate. Twenty Perth series retain unresolved mass-unit/timezone/aggregation differences; no continuous futures or original-inception history is inferred. The complete53-series inventory and definition dependencies are saved in the macro-scope review. This inventory is not a price-quality or readiness audit.

## Supporting queues and collection exit

- Seven calendar dates remain unresolved under the primary cash-market evidence rule.
- UTIUS64-CI remains one unidentified literal label/one raw quote.
- Current/successor links for53historical symbols remain unestablished; existing literal histories stay separate.
- Primary annual notices for1994–1996remain unverified.
- Original-inception/economic identity continuity, publisher conflicts and instrument-definition limitations remain explicit.

These categories overlap in scope and must not be added into a single missing-data percentage. The ledger does **not** mark collection signed off. To progress toward signoff, distinguish specific new-source requests from bounded-review limitations and preserve any eventual scoped exclusions in the frozen dataset manifest. Original-inception completeness cannot be claimed from current-master listing dates, empty responses, alternate-exchange presence or zero quote counts. No silent price interpolation or gap-free synthetic history is authorized.

## Validation

**365 tests passed**, including five new disposition tests for absence-vs-defect wording, AE-vs-EQ distinctions, stable grouping, preserved conflicts, duplicate/unknown-task rejection and no admission claims. All34,746original ordinary NSEdates were rechecked against indexed warehouse lookups; none has silently acquired a price. Ten input artifacts were frozen and hash-verified, including the mutable progress snapshot. Frozen-input replay reproduced all321tickets and34,746case records exactly.

The warehouse was opened read-only for ledger construction; only temporary SQLite tables were used. Before/after fingerprints match all **4,829,468observation versions**, SHA256 `d8dfafd4b16b49d921cf6638b82d597174d4c063c6daf110478c05e2833a4d25`. No main-database writes or network calls occurred during consolidation. The separate one-request archive retry captured empty bytes but imported nothing. This run did not repeat the preceding full storage hash audit or run any readiness/backtest checks.

Warehouse remains **4,725,835distinct observations /4,829,468source versions /18,262registered sources**. **One of four collection milestones remains open—25% by milestone count**, not remaining data or effort. Four research milestones remain deferred.

## Files and reproduction

[Stock-ticket CSV](../outputs/collection-dispositions-20261203/ledger/stock_tickets.csv), detailed `ledger.json`, compact `summary.json`, frozen `inputs/`, `input_snapshots.json` and validation/replay artifacts are under `outputs/collection-dispositions-20261203/ledger/`. Independent BSE, series-definition and macro reviews are alongside it.

```sh
python3 scripts/consolidate_collection_dispositions.py --output outputs/collection-dispositions-next
```

Use a fresh output folder. The CLI validates against the current warehouse while preserving input bytes; it does not execute the recommended source searches or change milestone/admission states.
