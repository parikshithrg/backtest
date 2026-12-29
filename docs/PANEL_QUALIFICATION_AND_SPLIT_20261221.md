# Stock-panel qualification and locked split — 21 December 2026

All499remaining stocks were assessed alongside the Reliance control. **No new stock execution admissions were issued.** The work improves source qualification, identifies exact blockers, recovers the missing benchmark and locks calendar reservations; it does not turn incomplete economic evidence into PASS. No stock returns, SMA signals or new strategy backtests were calculated.

## Flowchart

Saved before the qualification batch: [testing-process-flowchart.png](../testing-process-flowchart.png). Reproduce the software diagram with scripts/render_testing_flowchart.py.

## Native-source qualification

| Check | Result |
|---|---:|
| Stocks assessed | 500, including all499 remaining |
| Stored stock observations/source versions | 1,995,203 |
| Native archives checked once per shared source | 6,691 |
| Literal numeric/source binding comparisons | 15,961,624 |
| Remaining native row/source mismatches | 0 |
| Source-field candidate observations | 1,395,601 |
| Stocks with candidate windows ≥52bars | 497 |
| Candidate windows ≥52bars | 877 |

The initial scan rejected2,500rows across five recent archives because their capture records use `status/capture_id` rather than `success/status_code`. The new adapter verifies exact original hash, length, capture identity, status and origin, and supplies a normalized in-memory metadata view. All2,500rows then matched their native CSVs. Of these,2,475 became field candidates;25 still have other exclusions. No source bytes, prices, capture metadata or original scan artifacts were rewritten. The original scan and versioned correction are both retained.

A field candidate is not an admitted strategy path. Blank native ISINs, unsupported labels,33sourceOHLC anomalies and the retained2017LOWconflict stay visible. Label-valid runs cannot be stitched across exclusions or interpreted as exhaustive exchange calendars. Blank native labels may be resolvable through separate dated identity evidence; they do not prove the stock lacked historical data.

## Economic and execution gates

The shared economic review checked17,021existing profile windows,10,900event variants and10,876exact native APIrowreferences. Generic strict economic/causal/execution profiles remain REVIEW; the separate conditional Reliance2007–2019pilot remains valid within its original scope.

| Qualification state | Stocks |
|---|---:|
| Existing conditional Reliance pilot only | 1 |
| Still needs scoped economic/causal/execution evidence | 496 |
| Instrument scope unsupported by company-equity model | 3 |

The three scope exclusions are **BAGMANE, BIRET and EMBASSY**. Retained metadata names them as REIT/listed trusts and their native series is RR. Their raw histories exist; their units/distributions and applicable execution treatment cannot be silently handled as ordinary company equity. All500names remain in the assessment.

The current STTreference anchors cover2007–2019only. **194candidate windows across127stocks** fit those dates. Excluding Reliance gives the next practical queue: **193windows across126remainingstocks**, selected by evidence availability, never profitability. Of those193windows,114have no recorded unit barrier,52have recorded integer-term candidates, and27need unsupported/ambiguous handling. Absence of a recorded event is not proof of complete mandatory claim coverage.

Latest native-window boundaries were reclassified after the metadata correction; the economic_v2packet binds the refreshed window catalog. Core shared tasks remain: source-bounded claim/identity coverage, the common reference pack outside2007–2019, and fractional/compound/rights/merger handling where applicable. Do not repeat raw collection or commission499independent brokerage investigations.

## Nifty50 benchmark recovered

The frozen SQL store contained only Nifty500series. A broader search found the required Nifty50in retained public captures under data/raw/RELIANCE/verification-2026-11-23. **158payloads /8,575priceversions** yield **6,685unanimous positive CLOSEdates,3January2000–20November2026**. Duplicate CLOSEconflicts:0. Native query identity, exact aliases, metadata/byte hashes and requested date windows were checked; no substitute Nifty500series or new download was used.

[Benchmark profile](../config/research/benchmark_nifty50_v1.json) binds the source-bound CLOSEcandidate file and raw provenance. It qualifies observed price-index CLOSEinputs only. Historical publication/revision timing, causal strategy admission and any total-return/investability claim remain unverified. No200SMA or market filter has been calculated. The stock snapshot extends through30November2026; the benchmark suffix is shorter and must not be forward-filled.

## Locked evaluation split

| Calendar interval | Label | Pristine OOS? |
|---|---|---|
| 2000–2015 | Development | No |
| 2016–2019 | Already-viewed pilot/replay | No |
| 2020–2026 | Retrospective validation; earlier Workspace exposure disclosed/unknown | No |
| 2027–2028 | Reserved prospective evaluation | Not activated |

[Immutable split contract](../config/research/evaluation_split_v1.json) and its recorded hash bind these dates. The future interval uses first/last actual official NSEsessions within the calendar bounds; no session count or complete future calendar is invented. The source snapshot cutoff is30November2026, so partition dates do not imply observations exist through the partition end.

**Reservation is not strategy preregistration or a running forward test.** Activation requires exact frozen hypothesis/control/code/input digests, qualified inputs, universe/membership policy, benchmarks, inference/stopping rules and independently checked prospective logging **before1January2027**. The guard uses that conservative calendar deadline. Without activation, reserved dates refuse development, retrospective and prospective access through the guarded API. If the deadline is missed or protected outcomes influence rule choice, a new future contract is required.

The standalone calendar/exposure guard does not replace execution admission, certify supplied attestations or automatically retrofit legacy research runners. Future trial entry points must bind this contract and call the guard. No prospective activation receipt has been issued. Training/selection outcomes overlapping an evaluation interval must be purged using their actual horizons; there is no arbitrary fixed embargo for the unbounded holding rule.

```bash
python3 scripts/check_evaluation_split.py --session 2025-05-20 --purpose retrospective_evaluation
python3 scripts/check_evaluation_split.py --session 2027-01-04 --purpose prospective_evaluation
# Second command refuses until the required activation exists.
```

## Verification and remaining work

All **834project tests** pass, including12new split/capture tests. Economic assessment:12,433checks; original split metadata:515checks; supplemental Nifty50:17,943checks. Serial integration/preservation: **1248checks**. Check counts describe data/accounting consistency, not independent statistical observations.

**Four milestones remain in the five-part research phase.** Input qualification/split is still in progress because economic and execution admissions are unresolved, even though the all-stock assessment and split reservation are complete. The next work is the193window/126stock evidence queue plus shared missing capabilities, followed by the preregistered comparison, unseen shared-capital validation and prospective observation. Earlier fixed Reliance pilot remains complete. **Scoped collection:0of4remaining (0%by milestone count)**, not a missing-history or effort percentage.

## Artifacts

- [All500 qualification CSV](../outputs/panel-qualification-20261221/stock_qualification.csv) and [assessment config](../config/research/universe_qualification_v1.json).
- [Prioritized windows](../outputs/panel-qualification-20261221/priority_windows.json), [native v2summary](../outputs/panel-qualification-20261221/native_v2/summary.json) and [refreshed economic summary](../outputs/panel-qualification-20261221/economic_v2/summary.json).
- [Consolidated result](../outputs/panel-qualification-20261221/summary.json).
