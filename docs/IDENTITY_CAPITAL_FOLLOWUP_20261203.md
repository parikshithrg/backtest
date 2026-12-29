# 2000-onward issuer evidence follow-up — 3 December 2026

Collected two new native issuer sources for NEULANDLAB, adding 12 dated capital-change records (2000–2018) and 10 annual dividend-history rows (2017–2026). These are collection evidence, not executable corporate-action terms or newly recovered daily prices.

## Sources and evidence boundaries

- [Issuer equity and dividend history](https://www.neulandlabs.com/en/investors/investor-services/equity-and-dividend-history), SHA256 `f443c50031333c755cba46592c5fe84138d5a8fd193087bca1fd9914fcb2c54b`. Native HTML and exact table cells preserved. Signed forfeiture/merger reductions remain negative, and absent prices/percentages remain unknown rather than zero. Allotment dates are not inferred ex-dates. Annual percentages are not converted to cash-per-share amounts.
- [Issuer annual report 2016–2017](https://www.neulandlabs.com/sites/neulandlabs/files/neuland-labs/Investors/financials-and-reports/annual-report/previous/neuland-annual-report-2016-17.pdf), redirect to issuer CMS, SHA256 `6f279a0524c412c5768dcd1dfb457c78f4fa2ca0c29c01a20bf13e544686d603`. Visually checked PDF page49/printed47: BSE524558, NSENEULANDLAB, ISININE794A01010. Its price table concerns2016–17 and listing fees2017–18. It corroborates a later identity anchor; it does not establish uninterrupted earlier identity or correct every old conflicting document.

The previously preserved 2017 merger document prints BSE532406, unlike the annual report and current exact-ISIN master. Both originals remain retained; no source is overwritten or universally promoted to truth. Earlier dates still require dated corroboration. Neuland has 1,545 active identity-task absences plus 13 archive/listing cases (1,558 total), all unresolved; the earlier 1,545 count referred only to the identity-task subset.

One bounded older annual-report URL probe returned404. That response is retained as a failed request, not proof the report does not exist. No repeated search of unchanged price archives was run. Native evidence captures live in data/public_collection/identity_research; the registered sidecar is data/public_collection/identity_evidence/neuland_capital_history_20261203.json. Pre-2000 table rows remain only in the full preserved source, outside the working extraction.

## Validation

369 tests passed. Independent regex-based table extraction checked all22 saved rows against the native HTML, both native content hashes checked, annual report identity page visually checked, and offline replay produced the identical evidence ID. Raw-price fingerprint remains unchanged over4,829,468 source versions: `d8dfafd4b16b49d921cf6638b82d597174d4c063c6daf110478c05e2833a4d25`.

Warehouse remains4,725,835 archived distinct observations; sources increase18,262→18,264. Working observation scope remains4,333,761; source registration adds no prices. All18,945 active reference absences across113 stocks remain open. No readiness audit, adjustment, strategy or backtest was run.

Artifacts: outputs/identity-followup-2000plus-20261203/{captures.json,evidence.json,validation.json,tests.log,offline-replay/evidence.json,annual2017-identity-page49.png,fetch_sources.py,verify_evidence.py}. Reusable extraction: src/backtests/issuer_capital_history.py and scripts/collect_neuland_capital_evidence.py. The pinned PDF hash prevents applying manually reviewed claims to a different file.

Next: dated pre2012 Neuland dealings/security-code evidence, then the larger FORCE/HSCL identity queues; two2001BSE conflicts and27November2008calendar evidence remain active. One of four collection milestones remains (25%by milestone count; remaining missing-data/effort percentage unquantified). Four research milestones remain deferred.
