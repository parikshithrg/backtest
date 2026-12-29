# Causal price inputs and historical information availability

Completed19December2026 for the fixed RELIANCE2007–2019 CLOSE window. Mechanical input preparation is complete under explicit assumptions; strict historical information availability remains REVIEW. No strategy, indicator, trade signal or fill was calculated.

| Item | Result |
|---|---:|
| Native observations / candidate decision records | 3,216 /3,216 |
| Declared warm-up | 50observed bars |
| Conditionally ready decision records | **3,166** |
| Strict historical-availability ready records | **0** |
| First conditional decision date | 16March2007 |
| Last decision /last usable source CLOSE | 31December2019 /30December2019 |
| Project tests | **728passed** |

A decision record is an input snapshot, not a trade opportunity or a signal. Fifty warm-up bars are a predeclared mechanics example; no lookback was optimized and no moving average was computed.

## Information boundary and transform

The [declared policy](CAUSAL_INPUT_POLICY_20261219.md) prepares inputs before the next source-observed session's open. Each record can consume only CLOSE observations dated strictly earlier than its decision session. The decision-date CLOSE is excluded. No opening quote, UTC decision timestamp, final-date extra decision or full exchange calendar is invented.

The analytical value is raw CLOSE multiplied by cumulative eligible-unit factors effective by that source bar: a forward share-value index excluding cash distributions. Both documented bonuses enter once. Future bonuses never rescale earlier stored features. This analytical index is not an executable price; raw CLOSE values remain preserved separately.

Warm-up counts the50trailing observed bars, including actual gaps and special/weekend observations. It does not mean50calendar days. All unit events affecting the index basis remain information dependencies, even after their ex-date leaves the trailing price window.

## What historical evidence actually establishes

The availability audit checked3,216native CLOSE source records and both bonus events within the3,236bound source-body packet. All CLOSE retrieval receipts are from2026. The packet has no recovered historical publication/availability timestamp; both event API broadcast fields are null. Observation dates, ex-dates, record dates, allotment dates and later annual-report statements establish other facts; they are not automatically proof of when a historical trader knew the captured version.

Consequently, no retrieval timestamp was backdated. The strict lane requires source-bound historical availability for each needed price version and action term. A verified known-on date must be earlier than the pre-open decision date; same-day date-only evidence is insufficient. Prices cannot be known before their observation date. Any future availability evidence must be authenticated against native source bytes by the integration layer, not merely declared in an input object.

The conditional lane assumes captured CLOSE versions were available by the next observed session, with no unknown historical revision, and captured bonus terms were known by their ex-date. Every resulting row remains explicitly CONDITIONAL. A verified late-publication fact blocks that model row as well until the information is known; assumptions do not override contradictory evidence. These assumptions are not historical certification.

This contract supports a fixed retrospective stock/window. It does not certify point-in-time NIFTY500 membership, a historical tradable universe or performance-independent selection of stocks across the universe.

## Parallel checks and preservation

The728-test suite includes19new timing/leakage tests. Independent checks cover unknown and late availability, same-day exclusion, event-term/source mismatches, no decision-date CLOSE, observed-count warm-up, missing event bars, gaps, future-price/action mutations and unchanged historical prefixes.

Separate source-evidence review passed10checks; code/policy review passed15synthetic checks. Independent oracle reports contain30generic synthetic checks and29pre-open model checks. The independent production comparison passed36checks: all3,216records match a separate Fraction/date/index oracle, and future mutations/truncations preserve earlier records around both bonus dates. Root verification additionally replays10actual-data prefixes, including both bonus boundaries, checks every source cutoff and all3,216CSV records, and reproduces all decision rows exactly.

Prior daily and return-accounting seals were authenticated in parallel with preservation checks. The frozen database, prior source/version evidence, old availability ledgers and known issue file remain unchanged. Warehouse counts remain4,834,412observation source versions and18,361sources. No new downloads, warehouse writes, price changes, ISIN fills or strategy calculations occurred.

The27November2008 calendar-authority question and10July2017LOW-source conflict remain explicit. Neither is silently promoted to a full-calendar or OHLC pass. The earlier retrospective return-accounting release is unchanged.

## Artifacts

- [Prepared strict/conditional decision rows](../outputs/causal-inputs-20261219/combined/inputs.json)
- [Summary](../outputs/causal-inputs-20261219/combined/summary.json)
- [Decision-input CSV](../outputs/causal-inputs-20261219/combined/decision_inputs.csv)
- [Historical-availability evidence audit](../outputs/causal-inputs-20261219/availability_review/report.json)
- [Independent pre-open oracle](../outputs/causal-inputs-20261219/oracle/preopen_report.json)
- [Independent all-row comparison](../outputs/causal-inputs-20261219/oracle/production_comparison.json)
- [Final verification](../outputs/causal-inputs-20261219/final_verification.json)
- [Extended input registry](../outputs/causal-inputs-20261219/input_registry.json)
- [Next requirements](../outputs/causal-inputs-20261219/next_review_queue.json)

## Next and remaining milestones

Next prepare the bounded execution-input handoff: required OPEN/OHLC fields, next-session mapping, eligible versus credited units, costs, settlement and ambiguity handling. Keep the conditional information assumptions visible. Historical publication/version evidence remains an explicit strict-profile requirement; do not block unrelated mechanical work by repeatedly recertifying unchanged price/annual sources. Actual strategy testing remains deferred by this phase.

**Four research milestones remain:** historical data readiness/economic-window release(active); fixed baseline strategy; walk-forward/leakage validation; robustness/reporting. Conditional inputs for this one stock do not complete wider-universe/full-history readiness.

**Collection:0of4scoped milestones remain,0%by milestone count.** This does not quantify missing history or remaining effort.
