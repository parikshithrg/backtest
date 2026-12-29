# Event/accounting gates and window readiness — 16 December 2026

## Outcome

Audited all 37 remaining matched native-ISIN boundaries and partitioned the frozen 500-stock universe into dated raw-description windows. Added exact reconstruction inventory constraints, preserved unresolved compound terms and connected all 136 original boundary cases to affected windows. No prices were adjusted and no strategy or execution study was admitted.

| Work completed | Result |
|---|---:|
| Previously matched native boundaries checked | 37 / 37 |
| Literal split declarations verified | 37 |
| Additional compound bonus-denomination reviews found | 3 |
| Native boundary quote rows checked | 74 |
| Exact native OHLCV/previous-close cells checked | 444 |
| Stocks partitioned | 500 / 500 |
| Raw descriptive windows | 17,021 |
| Structurally retained observations | 1,995,170 |
| Existing flagged rows excluded | 33 |
| Windows with at least 252 observations | 1,355 across 402 stocks |
| Windows intersecting reviewed boundary facts or lock-in interval | 273 |
| Economic-return / execution windows released | 0 |
| Implementation tests | 522 passing |
| Cached window results | 500 / 500 identical |

The 252-observation count is a length diagnostic, not a one-year limit or a strategy eligibility filter. All retained dates from the working scope are represented. Splitting at known actions, label changes and dated exceptions prevents an observed pair from silently crossing a barrier. Full calendar completeness, economic identity and action completeness remain separate REVIEW capabilities.

## Matched boundary audit

All 37 cases retain their exact original keys. Frozen native API rows verified 40 action references; 74 raw exchange quote rows verify old/new labels and dates. Thirty-four cases have literal split terms without a same-day bonus; three also have bonus terms: **360ONE (2 March 2023), CGCL (5 March 2024), BAJFINANCE (16 June 2025)**. Their combined entitlement multipliers remain unset pending primary bonus-denomination/order evidence. No price-jump fit was used.

**VBL (12 September 2024)** declares a 5:2 split. Some whole old-share quantities generate fractions, so settlement cannot be assumed or rounded favourably. All 37 still retain their distinct implementation, eligible-holder, credit/listing and contemporaneous-knowledge checks. Verifying literal declared terms does not close those checks.

The nine prior compound entitlement rules remain preserved. **GPIL's primary ratio conflict remains REVIEW**, with no canonical multiplier. Its previous source documents were not silently overridden by this run.

## YESBANK reconstruction

A newly captured issuer filing hosted by NSE confirms actual depository release at the **start of 13 March 2023**. This is a dated operational confirmation rather than a computed three-year anniversary. Page 1 retains the source statement; original scheme-effective and new-ISIN dealing dates remain 13 and 16 March 2020 respectively.

The original exchange notice's first page quotes an exemption for holdings below 100, while its second page describes covered holdings above 100. The exactly-100 boundary and beneficial-holder aggregation are not automatically resolved. This pass does not claim a complete authoritative scheme interpretation or a verified historical holder classification.

The implementation therefore requires an explicitly verified covered cohort before exposing a 75% locked / 25% unrestricted exact-unit constraint. It preserves fractions and applies no rounding. Unknown cohorts remain REVIEW. Actual release removes only this documented restriction from that date; it does not certify other restrictions, causal historical knowledge, settlement, shorting or trade execution. Six recorded fixtures and nine unit tests exercise covered, unknown, fractional, pre-scheme and actual-release boundaries. No ordinary split factor was assigned to reconstruction.

Source: `outputs/event-window-20261216/special_accounting/YESBANK_release_20230313.pdf`, page 1; captured native SHA256 `9ce0f6617a872d3d50d7c9d8a58c5f0b2874550ddc2bed37836fbf0592eec29f`. Native bytes and capture metadata are frozen in the coordinator.

## Window capabilities and limits

The window output retains **1,411,908 native-labelled observations and 583,262 blank-label observations**. Blank labels remain visible with identity REVIEW. They are not dropped to make coverage look better. Each window exposes raw observation, native-label, observed-reference, exhaustive calendar, economic identity, action-completeness and execution capabilities separately.

All 136 original reviewed boundary cases are preserved in the event catalog. Dated event/native-label facts and the YESBANK restriction interval attach to 273 affected windows. Other windows are not assigned a local event defect merely because another date has an exception. An interval without one of these reviewed boundaries is not certified free of all corporate actions. The 10,900 previously collected action variants remain source evidence, not proof that the action history is exhaustive. No economic-return performance should be calculated from these raw windows under an implied clean-history assumption.

The 33 structural exclusions are unchanged from the original audit. Historical native-label gaps, unresolved calendar/availability evidence and current-universe survivorship limits are retained. Neither missing quotes nor holder histories are invented.

## Validation and execution status

All 522 tests pass. Four local workers computed the 500-stock partition; all 500 cached results replay identically. The 37-case source audit also replays identically. Independent verification covers every window's native date/label rows, range counts, action/calendar barriers, all 136 catalog keys, source hashes and prior-input preservation. Original warehouse counts remain **4,834,412 source versions and 18,361 sources**. No warehouse mutation was performed.

Three evidence agents were started in parallel. The 37-case audit completed; an agent usage limit interrupted the other workstreams. Their saved code and source material were retained. The primary agent completed the window runner, special constraints, consolidation and verification locally. No uncompleted supplemental three-compound source investigation is reported as finished.

## Current artifacts

- [Window results](../outputs/event-window-20261216/combined/windows.csv)
- [136-case event catalog](../outputs/event-window-20261216/combined/event_catalog.json)
- [Matched-boundary table](../outputs/event-window-20261216/matched_terms/cases.csv)
- [Independent verification](../outputs/event-window-20261216/independent_verification.json)
- [Remaining gate queue](../outputs/event-window-20261216/combined/next_review_queue.json)

## Next and remaining milestones

Next priorities are primary basis evidence for the three newly found compound events, GPIL's conflicting ratio, VBL fractional settlement and applicable YESBANK holder accounting. Continue shared action/calendar/identity capability checks for specific proposed study windows. Do not reopen small archival collection batches as the critical path or treat all literal terms as executable events.

**Collection: 0 of 4 milestones remaining — 0% by milestone count within the accepted available-source scope.** This is not a percentage of missing data or remaining effort.

**Four research milestones remain:**

1. Historical data readiness / study-window release — active; raw-description partition complete, economic windows gated.
2. Fixed baseline strategy — pending.
3. Walk-forward / leakage validation — pending.
4. Robustness / reporting — pending.
