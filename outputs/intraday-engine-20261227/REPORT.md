# Native five-minute cash intraday execution

Implemented and run 27 December 2026. Offline research backend only; no live orders, options, website activation or delivery-engine mutation. The user requested long/short execution with independent work in parallel and retained flags.

**The engine is implemented. Historical execution eligibility is not certified.** Native prices are never rescaled. Real-data outputs below are conditional model simulations on a retrospectively screened source cohort, not an ex-ante selectable trading universe or evidence of an edge.

## Frozen diagnostic and execution rules

| Setting | Contract |
|---|---|
| Data | Native five-minute published strict usable sessions; 75 bars, 09:15–15:25 IST |
| Strategy | True20/50 SMA crossover of completed closes; reset every day; no seeded opening trend |
| Entry | Following bar open; first possible default signal execution13:30; no entries after14:55 |
| Side paths | LONG_ONLY, SHORT_ONLY and LONG_SHORT, each with STOP_FIRST and TARGET_FIRST |
| Model capital | ₹1,00,000 **independently per stock and path**, equity carried across sessions; one open position; no cross-stock shared portfolio |
| Entry budget | ₹25,000 ceiling, whole shares sized using previous completed close and adverse price model; gap and fees must fit budget |
| Brackets | 5%stop/10%target, modeled₹0.05tick; gap losses are not capped at5% |
| Slippage | 10basis points adverse for market fills; hypothetical, not calibrated to improve scores |
| Capacity | Entry at most1%of previous completed five-minute volume; current-bar volume does not size orders |
| Feasibility | Positive-volume, non-single-price bar; new modeled fill must lie within candle range; this is ex-post OHLC feasibility, not an order-book proof |
| Exits | Gap stop/target, opposite crossover, intrabar bracket; target requires penetration, not mere touch; no same-bar re-entry/reversal |
| Scheduled flat |15:10open; an unfillable mandatory exit becomes an unresolved claim, locks that account and blocks subsequent trades |
| Short proceeds | Restricted; not credited as spendable capital; same-day cover only under explicit eligibility/liquidity hypothesis |
| Historical data permissions | Default EQ_RESEARCH_HYPOTHESIS; STRICT_RECORDED refuses sessions without dated permission evidence. V1 has no such historical evidence feed loaded |

The two daily-candle ambiguity branches are retained for **each five-minute candle** too. No strategy search or parameters changed in response to outcomes. Synthetic fixtures test mechanics and are not statistical research trials. Brackets, current fill feasibility, shortability and exit liquidity are hypotheses; no claim that every modeled order was historically available or fillable.

## Source cohort and limitations

All500stocks were processed in four workers, with no worker errors. The entire published strict usable stream contains82,705,800bars /1,102,744sessions; native observed/raw/quarantined streams remain intact. Of these complete sessions:

| Session state | Count |
|---|---:|
| Conditional NSE OHL anchored research price hypothesis |525,470|
| Native five-minute aggregate versus raw NSE OHL unresolved |458,117|
| Known daily/intraday basis discrepancy |110,128|
| Current RR series blocked |3,247|
| Current BE series blocked |2,922|
| No prepared raw NSE execution session |2,860|

The525,470conditional sessions are **47.65%of the strict complete-session stream**, not47.65%of certified historical data.494stocks have at least one such session; six have none: BOSCHLTD, OLAELEC, STLTECH, BAGMANE, BIRET and EMBASSY. These have different reasons: source-basis/prepared-execution coverage for the first two, BE policy for STLTECH, and RR asset scope for the trusts. See [all500stock coverage](stock_coverage.csv).

The conditional price gate independently checks native five-minute aggregate open/high/low against prepared raw NSE values within₹0.05and rejects known mixed-timeframe discrepancy dates. It does not fit adjustment factors, recover missing candles or prove every underlying trade price. Provider retrospective adjustments, identity, calendar and shortability remain REVIEW. The gate and complete-session publication use information from later in the same session: **cohort selection is retrospective and must not be sold as an ex-ante executable backtest or leakage-free validation**. SMA orders themselves use only completed prior bars.

Known HDFCBANK/INFY2019missing-minute issues remain in the original assessments; incomplete/nonstandard/known-gap sessions stay excluded from the strict input. RELIANCE historical basis issues are not fixed by five-minute aggregation. Full-session source checks exclude some legitimate special sessions too. Current EQ membership is retrospective, and historical trade-to-trade, circuits, broker shortability, margins and tick changes are not fully reconstructed.

## Actual stock-wise results

The run saved **3,000 stock/path rows**:2776 COMPLETE_CONDITIONAL,188 UNRESOLVED_EXECUTION and36 NO_ADMITTED_SESSIONS. The188unresolved paths affect42distinct stocks; they are not188stocks. The combined STOP_FIRST primary path has453conditional completions,41unresolved stocks and6no-admission stocks. Closed-trade PF for unresolved paths is retained for audit but excluded from PF filtering and placed last in numeric sorts; incomplete claims have no invented ending-equity valuation.

[500primary stock results](primary_stock_results.csv) · [all3000stock/path results](runs/5d4a3ccab8ec9603675d31e2e775e8ba562fdc9d8407fd078146aed3a3dd9ef0/stock_results.csv) · [188unresolved path records](unresolved_execution_paths.csv). These are individual stock metrics, not pooled PF. Separate directional/path account trades overlap and must not be added as a single deployable portfolio.102of500primary rows have fewer than20closed trades; very small samples and no-loss PF states remain explicit.

Representative combined STOP_FIRST outputs, without selecting winners:

| Stock | Conditional sessions | Closed trades | Individual net PF | Closed net P&L₹ | Conditional basis coverage |
|---|---:|---:|---:|---:|---|
| RELIANCE | 446 | 50 | 0.393 | -1,636.86 | 2024-10-28–2026-12-24 |
| HDFCBANK | 241 | 19 | 0.854 | -174.63 | 2025-08-26–2026-12-24 |
| INFY | 13 | 1 | 0.000 | -147.69 | 2026-12-07–2026-12-24 |
| BOSCHLTD | 0 | 0 | NO_TRADES | 0.00 | None |
| OLAELEC | 0 | 0 | NO_TRADES | 0.00 | None |

The basis coverage span is dataset eligibility, not proof of inception coverage or uninterrupted simulation. A locked path stops on its claim date even when later source sessions are available. `admitted_sessions` records sessions actually visited by that book; `conditional_basis_sessions` records the entire screened source cohort.

## Charges and accounting

A separate intraday fee model includes per-order brokerage, sell-side STT (on short entry or long exit), buy-side stamp duty (on long entry or short cover), NSE exchange/IPFT anchor, SEBI and GST. No delivery DP fee is applied to assumed completed intraday trades. The scheduled manual exit does not assert broker auto-square-off charges; unfilled shorts remain unresolved, with no invented auction/penalty estimate.

The frozen anchor uses brokerage min(0.03%turnover,₹20), sell STT0.025%, buy stamp0.003%, exchange0.00307%, SEBI₹10/crore, GST18%on brokerage+exchange+SEBI, with per-fill component paise rounding. Source: [Zerodha charges](https://zerodha.com/charges/), [brokerage calculator](https://zerodha.com/brokerage-calculator/), [exchange/IPFT explanation](https://support.zerodha.com/category/account-opening/resident-individual/ri-charges/articles/exchange-transaction-charges), and [NSE levies](https://betanseapi.nseindia.com/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies).

**This is a constant current-tariff scenario applied to historical data, not a certified historical contract-note schedule.** Actual tax rounding/aggregation, historical rates, tick sizes, spreads, depth and failed-square-off costs remain limitations. The engine holds full notional collateral even for shorts, gives no leverage and never finances another stock from short proceeds. Drawdown output is explicitly realized-equity drawdown, not full intrabar mark-to-market risk.

## Verification and reproducibility

- **980tests PASS**.17 new intraday fixtures cover long/short tax sides, independent known-answer charges, no short-proceeds funding, adverse gap loss, stop/target ambiguity, target-touch rejection, daily/prefix signal timing, prior-bar capacity, pending exits and unresolved-account locks. Service fixtures exercise strict permission refusal, source mutation rejection, immutable run identity, cache reuse and corrupted-result rejection.
- Independent four-worker verifier checks **all82,705,800bars' session membership/gates**, and replays all**172,180closed trades** plus188open claims (**172,368entries**): completed-bar crossover timing, budget/volume, leg quotes/source references, bracket/cost arithmetic, short cash and final balances/PF. It does not perform a second full strategy simulation of every rejected opportunity or certify historical permissions. [Verification](independent_verification.json).
- Strict recorded-eligibility smoke across RELIANCE/HDFCBANK/INFY correctly returns **no admitted sessions and no trades**. No evidence gap silently becomes PASS.
- Re-running the universe config with two workers reused the identical run ID, with artifact verification. [Cached receipt](cached_record.json).
- Frozen pre-run code/policy hashes and raw/analytical dependency hashes are in the run manifest;32pinned code/policy files are archived in `input_capsule`. Data remain in their original immutable versions. Raw active selection, prior daily delivery profile and source/old-research preservation pins PASS. [Preservation](preservation_verification.json).

Universe ID:`5d4a3ccab8ec9603675d31e2e775e8ba562fdc9d8407fd078146aed3a3dd9ef0`. Full runtime:2026-12-27T11:06:20.359800+00:00–2026-12-27T11:08:24.150815+00:00. Fixed config [here](universe_config.json). Each stock has compressed `trades.jsonl.gz`, `sessions.jsonl.gz` and `summary.json` under the run's `stocks` directory. The initial smoke under the earlier integration revision is retained separately, not used for parameter selection. All attempts are listed in [experiment index](experiment_index.json).

## Next work and milestones

The requested five-minute engine extension is complete as a conditional research backend. **Three existing product milestones remain:** reliable background jobs/progress/cancel/resume (next), stock-wise results website, and release verification. Price-basis exclusions, historical permissions and42stocks with any unresolved execution path remain a visible exception queue; they are not automatically cleared or prerequisites for building the job/results product. One prospective research milestone remains separate/inactive. Scoped collection0/4milestones remaining(**0%by count**),0/24,500retrieval requests pending; these are not cleanliness or remaining-development percentages.
