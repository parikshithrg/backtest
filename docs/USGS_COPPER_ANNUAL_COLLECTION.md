# USGS annual copper producer-price collection

27 November 2026. Public-source collection only. No strategy or backtest study.

## Collected history

Added **242 annual values**, consisting of 121 years for each of two separate USGS series:

| Series | Periods | Definition | Units |
|---|---|---|---|
| ANNUAL:COPPER:USGS:NOMINAL | 1900–2020 | Annual U.S. producer copper price used as the unit-value estimate | Nominal USD per metric tonne |
| ANNUAL:COPPER:USGS:CONSTANT_1998_USD | 1900–2020 | USGS's CPI-adjusted version of that unit value | Constant 1998 USD per metric tonne |

The [USGS copper historical-statistics publication](https://www.usgs.gov/media/files/copper-historical-statistics-data-series-140) links the publicly released `ds140-copper-2020.xlsx`. The original workbook was preserved unchanged, SHA `8c5e3682ceae94a06146c4b5000c4499521b02fcbd7dda5954e9ac4eb17ffc3f`, with capture/retrieval metadata. The workbook marks its last modification as 27 June 2023; its last data year is 2020. A download in November 2026 does not make these 2026 prices.

Source coordinates are `Copper!A6:A126` for years, `K6:K126` for nominal values and `L6:L126` for constant-dollar values. The embedded `xl/embeddings/Microsoft_Word_Document.docx` defines the measures: the nominal unit value is estimated using the annual average U.S. producer copper price, while the other series applies USGS's CPI conversion with 1998 as the base. The source says its data may be calculated, estimated or reported. No new inflation adjustment was calculated here.

The embedded notes were extracted as source text without executing workbook formulas or document content. The reviewed worksheet contains no formulas. The original embedded file and all other source fields remain inside the immutable workbook. Production and consumption quantity columns were not imported as prices.

## Period handling

The warehouse now accepts a four-digit year only for a series explicitly registered as annual. Values retain periods such as `1900`, rather than an invented day or year-end close. Invalid years and year-only records in daily series are rejected. API/CSV output retains frequency, source year, worksheet/cell, period definition and inflation basis. The collection table displays Annual and the original year.

These annual U.S. producer unit values do not extend the daily copper futures or LME spot histories. They are historical context with their own definitions. Earlier unrestricted daily copper history remains unresolved. The Perth historical mass unit and chart timezone/aggregation questions also remain open; no additional definition was certified by this pass.

## Validation

- **257 tests passed**. New checks cover year-only period restrictions, nominal/constant-dollar separation, source formula and duplicate-year rejection, cutoffs and annual CSV provenance.
- A separate read-only workbook extraction reconciled all **242** normalised values with their exact source cells.
- All **4,673,169 prior source versions** retain pre-import fingerprint `1868697313f371cb67d006e2dc76cbae053da95fc88f2891784e2e1d4c712063`.
- Full storage verification passed **18,186 registered raw-source payloads**, **4,673,411 observation payloads**, SQLite integrity and source references.
- Cached replay inserted zero values. JavaScript rendering checks preserve Annual/1900 rather than Daily/a fabricated date. The reloaded server's API and both 121-row CSV exports passed.

The workbook download succeeded through the file link published by USGS. A direct command-line request for its landing page returned HTTP 403 and was not retried. The web source identifies the file as public-domain material; no authentication or licensing bypass was used. An initial local display verification requested the wrong `/static/collection.js` path and received 404; inspection confirmed the actual `/collection.js` route, which passed the corrected check. This was not a missing data endpoint.

Current warehouse: **4,671,451 distinct series/period observations**, **4,673,411 source versions**, **18,186 registered raw sources**. These counts combine different frequencies and instruments, not unique trading sessions.

Artifacts are in `outputs/usgs-copper-20261127/`: original workbook, source manifest, extracted notes, pre-import baseline, collection result, cell verification, storage result, cached replay, tests, annual rendering verification and live API/export verification. The normal macro collection path includes the reviewed USGS source. No original workbook was edited.

**One collection milestone remains open; four original research milestones remain deferred.** Next: resolve remaining source definitions and document accessible coverage boundaries before any research admission. Daily copper, historical stock gaps and original-listing continuity remain explicit limitations.
