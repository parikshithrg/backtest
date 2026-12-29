# Remaining copper tables completed — 1 December 2026

Completed the review and import of all five remaining copper tables in the saved U.S. Mint report, covering 1964–1968. Together with the previously collected 1962–1963 tables, all seven copper tables from this particular source are now processed. This completes the saved-source task, not continuous since-inception copper coverage.

**Added 1,761 normalized observations representing 1,261 quoted dates:** 761 point quotations and 1,000 endpoints from 500 published quotation ranges. Endpoints are separate observations of the same source interval, not additional trading dates.

| Source table | Year | Quoted dates | Point quotes | Range cells | Normalized observations |
|---|---:|---:|---:|---:|---:|
| c |1964|253|250|3|256|
| d |1965|253|252|1|254|
| e |1966|252|252|0|252|
| f |1967|252|4|248|500|
| g |1968|251|3|248|499|
| Total |1964–1968|1,261|761|500|1,761|

## Definitions and literal values

The original [U.S. Mint report](https://fraser.stlouisfed.org/files/docs/publications/usmint/usmint_1968_annual-report.pdf), PDF pages 50–53 (printed 39–42), describes quotations in **U.S. cents per avoirdupois pound** and credits American Metal Market. The existing native PDF was reused; no new report download was required. SHA256 remains `252cba40b2e688cb519f38501eedb29d462c3a3557128fe751df09da3b5b396b`.

Four caption definitions remain distinct:

| Printed scope | Description retained |
|---|---|
|1964–1966 and 3–6 January 1967|Domestic producer electrolytic copper delivered to U.S. destinations|
|9 January–31 December 1967|Domestic producer electrolytic cathode, full-plated|
|2 January–1 April 1968|Delivered to U.S. destinations, electrolytic cathode, full-plated|
|2 April–31 December 1968|Delivered to U.S. destinations, electrolytic cathode, full-plate|

The last distinction retains the source wording. It does not assert that the spelling change establishes a different economic product. Separate series prevent an unsupported continuity assumption.

The four early intervals are 13/16 March 1964(31.00–32.00), 22 September 1964(32.00–34.00), and 4 May 1965(34.00–36.00). Every interval retains its two published endpoints. No midpoint, bid/ask interpretation, close or intraday high/low was created. Point quotations remain single observations; range-only dates do not receive fabricated point quotes.

The printed 35.00 value on 16 March 1965 was retained with a source-value flag. The three printed 41.85 point quotations on 27–29 March 1968 were retained as points. The 1 April 1968 interval 41.85–41.875 remains distinct from the 41.00–41.875 interval beginning 2 April. No value was smoothed, repaired or selected to improve a later study.

## Source review and validation

The full scans and enlarged table sections were read directly. Quoted month/day lists were transcribed explicitly; OCR candidates and weekday calendars did not generate prices. All 1,827 calendar-date cells in the five tables are represented in the reviewed manifests: 1,261 quoted cells and 566 non-price cells. No non-price marker was converted to a zero, forward-filled quote or claim of exchange closure.

Independent checks compared the quoted date sets against a separate reading of printed non-price markers for these tables. This is a date-set audit, not a general U.S. trading calendar. Every imported value and endpoint, point/range status, table/page reference and quotation definition was compared with its retained manifest. Particular transition dates and the printed 35.00 exception were checked explicitly.

All **295 project tests passed**, including endpoint arithmetic/identity, range-versus-point rejection, non-price handling, source/year/page/unit guards, date-definition boundaries, duplicate rejection and cutoff handling. All 10 affected series exported successfully with page, original-source identity, literal source-cell text, range endpoints and definition metadata; OHLC columns remain blank. Cached replay made zero HTTP requests and inserted zero duplicate records.

Full storage verification passed 18,218 registered source hashes, 4,783,955 observation payload hashes, SQLite integrity and source-reference checks. All 4,782,194 prior versions retain their complete sorted fingerprint `0d26805207843a2ecef6c1bf12d12fea5ead52dbc31fd91d8d807a9aeb775eda`. No prior quotation or other price record was overwritten or deleted.

## Current collection state

Warehouse: **4,680,322 distinct series/period observations**, 4,783,955 source versions, 18,218 registered sources, 1,052 registered series and 1,051 populated series. Nine new definition/bound series were added; the existing producer point series was extended only where the printed definition matched. Existing futures, spot, monthly and annual copper series remain separate.

There are **zero unreviewed copper tables left in this saved report**. The full source now represents 1,761 quoted dates for 1962–1968 across 2,261 distinct point/bound observations, including the earlier 500 point quotations. The report does not bridge 1969 onward or resolve earlier copper market history, continuous futures construction, or other copper-price definitions.

No stock-date gap or calendar question was closed in this batch: 34,746 individual stock-date gaps and 13 calendar evidence questions remain. No strategy, engine admission or historical backtest ran. No live site/UI verification was performed.

**One of four collection milestones remains open: 25% by milestone count.** This is not an estimate of missing data or effort. Four research milestones remain deferred. Next: resume the batched historical stock-identity and unresolved-source queue; this copper report requires no further table-collection pass.

## Reproduction and artifacts

The normal macro collector now loads all three reviewed copper manifests, reusing the immutable historical PDF. Scope/unit/definition checks reject unreviewed cells. Immutable new manifests are:

- `data/public_collection/commodity_evidence/usmint_copper_1964_1966.json`
- `data/public_collection/commodity_evidence/usmint_copper_1967_1968.json`

Evidence remains in `outputs/copper-tables-1964-1966-20261201/`. The folder name reflects the initial sub-batch; its final records cover 1964–1968. It contains enlarged source tables, literal transcriptions, both import results, inventories, preservation, source-cell/date-set checks, full storage checks, all-version exports, zero-insert replay and the 295-test log. Earlier 1962–1963 source/review artifacts remain unchanged in `outputs/copper-archive-20261201/`.
