# RELIANCE daily CLOSE inputs and return clocks

Completed 19 December 2026. The output directory retains 17 December, when this bounded run started. This supersedes the endpoint-only limitation for the specific daily observed-CLOSE input profile below; it does not release a strategy study.

| Item | Verified scope |
|---|---|
| Stock | NSE:RELIANCE, ordinary fully paid public eligible non-treasury holding; no voluntary corporate elections |
| Fixed requested window | 1 January 2007–31 December 2019 |
| Actual observed window | 2 January 2007–31 December 2019 |
| Native daily CLOSE records | 3,216 |
| Consecutive observed-close pairs | 3,215 |
| Elapsed calendar days | 4,746 |
| Observed weekend dates retained | 12 |
| Native blank ISIN fields retained | 1,107 |
| Bound source bodies | 3,236: 3,216 native ZIPs, 18 PDFs, 2 JSON sources |
| Candidate | INPUTS_READY, source-bounded retrospective daily CLOSE inputs excluding cash distributions |

## Prices, identity and units

Every daily CLOSE was checked against its native NSE archive CSV row, source hash and frozen observation payload. The ordered extraction includes every actual frozen observation in the fixed interval. It contains no price-based deletion, weekday filter, interpolated quote, price splice or rewritten ISIN. Original endpoint strings remain `1280.9` and `1514.05`.

The previously reviewed fourteen annual reports and 112 source-bounded claim-category assertions supply the ordinary-class continuity/action dependency. This is source-bounded evidence, not a claim that undisclosed events are impossible. No annual-report review was silently widened or cash-only exclusion changed into exclusion of noncash claims.

Two mandatory bonus events change the eligible-unit reference: 26 November 2009 and 7 September 2017, each doubling units. Row basis is 1 for 714 rows, 2 for 1,932 rows and 4 for 570 rows. Of the 3,215 pairs, 3,213 have multiplier 1 and two have multiplier 2. Events are assigned to `(left close, right close]`, effective on the documented ex-date before that date's close. These are hypothetical eligible-unit metadata; actual credit, settlement or sale availability is not certified.

Raw closes remain raw. Pair inputs declare `(right raw close × eligible-unit multiplier / left raw close) − 1` for later accounting; this run does not evaluate that formula. Cash dividends, reinvestment and total return are not included.

## Clocks

| Clock | State | Meaning |
|---|---|---|
| Observed-close ordinal | READY | Coordinates 0–3,215 over the actual 3,216 closes |
| Elapsed calendar days | READY | Actual date differences; pair intervals sum to 4,746 days |
| Complete certified exchange sessions | REVIEW | Not certified by this input contract |
| Annualization | Undeclared | No assumption of 252 sessions and no annualized result |

All 3,216 observation dates match the frozen source-bounded reference: zero missing/extra reference dates in this window. This equality does not establish the reference as an exhaustive authoritative exchange calendar.

The 26–28 November 2008 pair spans two calendar days and one observed-close step. The calendar question for 27 November remains explicit. A Wipro statutory filing hosted by the SEC corroborates closure, but it is issuer evidence rather than a direct NSE calendar notice. No quote or holiday row was invented, and full-session certification remains REVIEW. Raw jump flags at both bonus dates remain visible with unit metadata.

The 10 July 2017 LOW-source conflict remains globally unresolved. This contract requires CLOSE only; it does not waive that conflict or certify OHLC.

## Verification and reproducibility

All **689 project tests pass**, including 18 native-evidence, 8 clock and 27 daily-contract synthetic checks. These establish implementation behavior, not trading profitability.

Independent verification passed **34 checks with zero errors**, covering frozen ordered tuples/payloads, source metadata, exact dates, pair indices/gaps, every row unit basis and every pair multiplier. A separate final review found no blocking issue. Native extraction was hardened to handle conflict-field names without case sensitivity; v2 rows, summaries and source proofs are byte-identical to the preserved v1 evidence. The daily contract now binds the complete ordered date/source clock records and their digest, preventing a same-count but different interior-date clock from passing.

The integration verifies source bytes and retained capture metadata, reuses immutable native archive paths, and supports immutable replay. No thousands-of-archive duplication is required. Final preservation verification binds the frozen database, old input profiles, known issue registry, old availability ledgers and unchanged warehouse counts: **4,834,412 observation source versions / 18,361 sources**.

Prepared artifacts:

- [Candidate and full raw/unit/pair inputs](../outputs/daily-close-20261217/combined/candidate_result.json)
- [Summary](../outputs/daily-close-20261217/combined/summary.json)
- [Daily CLOSE CSV](../outputs/daily-close-20261217/combined/daily_closes.csv)
- [Pair-clock CSV](../outputs/daily-close-20261217/combined/pair_clock_inputs.csv)
- [Independent oracle](../outputs/daily-close-20261217/independent_oracle/report.json)
- [Final preservation/replay verification](../outputs/daily-close-20261217/final_verification.json)
- [Extended input registry](../outputs/daily-close-20261217/input_registry.json)
- [Next requirements](../outputs/daily-close-20261217/combined/next_review_queue.json)

The ten-profile registry preserves all nine parent entries and adds this one bounded daily input profile. Return, total-return, causal and historical-execution permissions are unchanged.

## Next work and remaining milestones

Next, fix the return-accounting and annualization conventions before calculating economic returns. Resolve direct calendar authority if a complete exchange-session clock is required. Cash/distribution accounting is needed for a total-return profile; causal information/sample selection and executable fills need their own applicable contracts. Broader-universe and full-history readiness remain separate from this one-stock window. Do not repeat unchanged annual/native reviews or add strategies to this run.

**Four research milestones remain:** (1) historical data readiness/economic-window release, active; (2) fixed baseline strategy; (3) walk-forward/leakage validation; (4) robustness/reporting. No actual-data backtest or execution is admitted here.

**Collection: 0 of 4 scoped milestones remain, 0% by milestone count.** This is not the percentage of missing history or remaining effort.
