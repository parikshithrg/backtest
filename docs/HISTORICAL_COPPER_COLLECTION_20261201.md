# Historical copper quotation collection — 1 December 2026

Added **500 directly published daily domestic copper producer quotations**, covering **2 January 1962–31 December 1963**, from the U.S. Mint's public report in the Federal Reserve Bank of St. Louis FRASER archive. The full source also contains daily copper tables for 1964–1968, which have been saved but are not yet approved as normalized prices.

| Reviewed table | Quoted dates | First | Last |
|---|---:|---|---|
| a — 1962 | 250 | 2 January 1962 | 31 December 1962 |
| b — 1963 | 250 | 1 January 1963 | 31 December 1963 |

The source prints each imported quotation as **31.00 U.S. cents per avoirdupois pound**, described as domestic producer electrolytic copper delivered to U.S. destinations. The footnote credits quotations published in American Metal Market. These are literal historical producer quotations, not copper futures, LME spot assessments, OHLC bars, executable closes or an actively changing exchange price. Source-date entries remain as printed, including the January 1963 observation. No modern market calendar was used to relabel or repair the source.

New series: `QUOTE:COPPER:USMINT:DOMESTIC_ELECTROLYTIC`. Existing daily copper futures, annual USGS unit values and monthly World Bank benchmarks remain separate. This adds an earlier kind of daily copper observation; it does not extend the copper futures series or certify continuous daily copper history from 1962 onward.

## Source and transcription

The [U.S. Mint report](https://fraser.stlouisfed.org/files/docs/publications/usmint/usmint_1968_annual-report.pdf), PDF page **49**, printed page **38**, supplies tables a and b. Its native PDF is preserved unchanged (125,829,736 bytes), SHA256 `252cba40b2e688cb519f38501eedb29d462c3a3557128fe751df09da3b5b396b`.

PDF pages 49–53 were rendered for inspection. Embedded OCR shifts some numeric entries into adjacent dates and misreads punctuation, numbers and markers. A staged OCR candidate is therefore insufficient for import. The active manifest explicitly records reviewed source cells, their dates, printed/PDF pages, table letters, bounding boxes, raw OCR text and reading method. The two whole tables and enlarged ambiguous cells were checked against the scan. Forty-four final quote entries require explicit manual transcription; no global OCR spelling substitution or weekday price filling was applied.

An enlarged second review found a printed quotation on 5 April 1963 that the initial OCR geometry had placed in the previous row. The original 499-quote transcription was retained; a new 500-quote transcription adds that one date. The warehouse consequently retains **999 source versions for 500 distinct quoted dates**. No previously stored quotation value was changed or erased. Both review manifests and the amendment decision are preserved, including the superseded non-price classification of that cell.

The remaining 230 calendar-date cells in the reviewed tables contain non-price markers. Those are preserved as source cells, without converting them into zero, forward-filled quotes or claims of exchange closure. Tables c–g (1964–1968) remain outside the price warehouse: they include uncertain OCR, ranges and later changes in quotation definition that require further review.

## Validation

- All **283 project tests** pass. Added known-answer tests cover literal cents units, no invented OHLC, source/definition/scope guards, date mismatch and duplicate rejection, unapproved OCR candidates, non-price markers and cutoffs.
- All 999 stored quote versions reconcile to their respective retained review manifests; all 500 distinct quote dates reconcile to a separate manual reading of printed non-price markers for these specific tables. That comparison is an audit only, not a generator or a general U.S. exchange calendar.
- Native PDF and both review-manifest hashes pass. All-version CSV export retains transcription/source provenance and blank OHLC fields.
- Offline replay made zero HTTP requests and inserted zero duplicate rows.
- Full warehouse integrity passed: 18,216 registered source hashes, 4,782,194 observation payload hashes and SQLite/source-reference checks.
- All 4,781,195 prior observation versions retain fingerprint `7d1baec17a7e806e1f2fe0adbe66f478b7bdee2a64eef6762d1f56a54020c477`.

These checks establish faithful collection of the reviewed published table. They do not independently certify historical market accuracy or admit the series for backtesting. No strategy or engine study ran.

## Inventory and next work

Warehouse: **4,678,561 distinct series/period observations**, 4,782,194 stored source versions, 18,216 registered source payloads. There are 1,043 registered and 1,042 populated series. No individual stock gap or calendar question was closed: 34,746 stock-date gaps and 13 calendar questions remain. Existing stock/index/futures/FX cutoffs remain unchanged.

The normal macro collector can reproduce this fixed historical import from the reviewed manifest and cached public PDF. It deliberately reuses the historical PDF instead of downloading 126 MB on every live refresh. CSV exports now include printed/PDF page, table, raw cell text, transcription method and original source identity. This pass did not perform a live site/UI check.

Next: finish reviewing the already saved 1964–1968 copper tables, preserving quote ranges and definition changes; continue dated stock-identity work in batches. No additional report download is required for those saved tables.

**One of four collection milestones remains open: 25% by milestone count**, not a missing-data or remaining-effort estimate. Four research milestones remain deferred.

Evidence folder: `outputs/copper-archive-20261201/` contains the original report and extracted text, rendered source pages, OCR geometry/candidate staging, enlarged review images, both transcription decisions, before/after inventories, source-cell/export checks, full storage integrity, preservation, replay and test log. The active reviewed manifest is `data/public_collection/commodity_evidence/usmint_copper_1962_1963.json`. Frozen scripts must not overwrite saved baselines or review history.
