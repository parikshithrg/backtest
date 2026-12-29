# Accelerated historical FX collection — 1 December 2026

Recovered earlier official-publisher FX observations in one batch, rather than spending this pass on individual calendar notices. Two strict source adapters/exports now preserve the earlier indicative definition separately; collection remains data-only.

| Newly collected series | Observations | First | Last | Definition |
|---|---:|---|---|---|
| FX:EURINR:ECB:INDICATIVE | 2,293 | 13 January 2000 | 31 December 2008 | ECB archive observations explicitly labelled “Indicative rate” |
| FX:USDINR:ECB_INDICATIVE_CROSS | 2,293 | 13 January 2000 | 31 December 2008 | Indicative INR per EUR / same-date reference USD per EUR |

**4,586 new series/date observations: 2,293 directly published values plus 2,293 derived crosses.** No formal reference rate was replaced, and no earlier indicative record was relabelled as a formal reference. This recovers an earlier ECB source window; it does not move the warehouse's overall earliest FX dates, since separate Fed USD/INR and Fed-input EUR/INR crosses already reach 1973 and 1999 respectively. The derived series mixes an indicative INR observation with a reference USD observation, and its name, payload, metadata and quality flag disclose that distinction. No prior-day rate is substituted for a missing same-date input.

## Primary sources and checks

The official ECB SDMX API returned 6,941 periods in both CSV and GenericData XML for [EXR.D.INR.EUR.SP00.A](https://data-api.ecb.europa.eu/service/data/EXR/D.INR.EUR.SP00.A?format=csvdata&startPeriod=1999-01-01&endPeriod=2026-11-30). Every date, value, observation status, observation comment and confidentiality marker agrees across formats. This checks two representations of the same publisher's data; it is not independent market-price accuracy certification.

Of those periods, 2,293 priced observations are explicitly labelled Indicative rate, 4,587 priced later observations match the existing [ECB reference CSV archive](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip), and 61 holiday periods have no price. XML NaN is treated as absent only for the explicit holiday status H, which agrees with blank CSV values. No holiday prices were created. Observation status A and the source's Indicative rate comment are preserved; A is not interpreted as removing the comment's qualification.

The independent import audit checked all 4,586 new stored cells against raw input values, both full exports, all four source hashes, and the same-date cross arithmetic. Offline replay made zero network requests and inserted zero duplicate rows. Export columns now retain source status/comment/confidentiality and the two cross input values. The normal macro collector includes the new reusable adapter; no separate strategy engine was developed.

All **277 project tests passed**, including known-answer cross arithmetic, duplicate/unit/key rejection, missing-input guards, definition boundaries and CSV/XML holiday disagreement checks.

Full storage verification passed for **18,213 registered source payloads** and **4,781,195 stored observation versions**. All **4,776,609 prior versions** retain the identical sorted fingerprint `eb84027d04dd4e2dffc354f11ff21e55aad5074b76b5bb095196fdd5fbc06740`. Existing prices were not changed or deleted.

## Current inventory and boundaries

The warehouse now holds **4,678,061 distinct series/period observations**, with 1,042 registered and 1,041 populated series. The earlier counts were 4,673,475 observations and 1,040/1,039 series. Existing stock, index, commodity and other FX cutoffs remain unchanged. This pass closes no individual stock-history gap; 34,746 such absences and 13 calendar questions remain open. Earlier copper and source-definition work remains unresolved. The local site API was unavailable because port 8521 was not serving; all checks reported here are source/storage/CLI checks, not a successful live UI check.

One of four collection milestones remains open: **25% by milestone count**, not a missing-price or remaining-effort estimate. Four research milestones remain deferred. No historical strategy/backtest was run.

## Next collection work

Continue in bounded batches that can recover observations: earlier freely available copper/metal history and dated historical identity mappings. Keep the 13 calendar questions as a separate evidence queue, and avoid repeating already processed empty/denied archives. Do not delay an entire recoverable source batch for one unresolved notice, or mark complete inception coverage merely because all accessible URLs were processed.

Evidence: `outputs/accelerated-collection-20261201/` holds source captures, staged summary, collection result, before/after coverage, preservation, raw-cell/export checks, cached replay, full storage verification and test log. Frozen batch scripts must not overwrite saved baselines.
