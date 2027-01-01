# One delivery trend setup: market → sector → stock leadership

Rules frozen before this run. All500stocks; raw archives/economic cores/old reports unchanged. No site feature work.

## Exact setup

At a fresh20/50SMA bullish crossover: completedNifty50close>SMA200; existing20-session leave-one-out sector peer return>0and>Nifty50return; stock20-session return>peermean using exact same benchmark endpoints in one retained episode. Enter next observed open. Unknown coverage is excluded from both setup/reference opportunities, never treated as a loss.

INR25000entry;INR100000independent episode cash;5%stop/10%target; exit on stop,target or next open after bearish20/50cross, whichever is executable first. No new holding-time limit, market-filter exit or end-of-data liquidation. STOP_FIRST ambiguous daily bar rule. CENTRALprimary/HEAVYstress; HEAVY jointly changes execution/cost assumptions, not brokerage alone.

## Filled-entry outcomes

Counts below summarize opportunities, not pooled profit factor or independent Bernoulli trials. Entry-to-exit duration varies. Open/unresolved outcomes remain in all-entry denominators; closed-only target frequency is not a calibrated probability.

| Book / cost | Filled | Target | Stop | Trend exit | Open | Unresolved | Complete PF>1 /20+ stocks |
|---|---:|---:|---:|---:|---:|---:|---:|
| REFERENCE / CENTRAL | 4618 | 1563 | 2493 | 381 | 12 | 169 | 3 |
| REFERENCE / HEAVY | 4604 | 1527 | 2521 | 373 | 12 | 171 | 1 |
| SETUP / CENTRAL | 2833 | 971 | 1638 | 111 | 9 | 104 | 0 |
| SETUP / HEAVY | 2827 | 955 | 1654 | 103 | 8 | 107 | 0 |

REFERENCE uses the same crossover,market/sector gates and known-stock-return coverage,without stock-outperformance. Both are actually resimulated; differences are not causal proof or a winner-selection instruction. No past-PF stock admission is used.

## What this run found

Leadership closed-trade target frequency 35.70% versus reference 35.23%; all-entry target share 34.27% versus 33.85%, with censoring explicit. Median stock closed net R without known boundary claims -0.21 versus -0.18. This definition has not demonstrated a useful edge or calibrated high-probability trades. The prior5000-test correction does not cover this new hypothesis.

## Predeclared large-stock examples: CENTRAL

| Stock | Reference PF / trades | Leadership PF / trades | Leadership mean net R | HEAVY leadership PF / trades | Target / all entries |
|---|---:|---:|---:|---:|---:|
| RELIANCE | 0.97 / 21 | 0.00 / 4 | -1.26 | 0.00 / 4 | 0 / 4 |
| HDFCBANK | 0.68 / 19 | 0.59 / 9 | -0.29 | 0.34 / 10 | 2 / 11 |
| INFY | 2.07 / 19 | 0.69 / 6 | -0.28 | 0.51 / 6 | 2 / 8 |
| TCS | 0.80 / 25 | 0.90 / 11 | -0.09 | 0.61 / 11 | 4 / 12 |
| ICICIBANK | 0.94 / 17 | 0.24 / 7 | -0.83 | 0.18 / 7 | 1 / 8 |

Descriptive leadership stocks meeting completePF>1/min20in bothCENTRALandHEAVY: 0; symbols: none. Not validated edges. Paired stocks with closed trades in bothCENTRALbooks: 457; leadership mean netR greater than reference in 202. Different signals/occupancy/sample counts and censoring prevent treating this as an unbiased causal effect.

## Files

- stock_scorecard.csv:500stockrows,allreference/setupcostmetrics and sourceflags.
- primary_stock_results.csv:2000stock/book/costrows.
- entry_outcomes.csv:everyfilledentryoutcome includingopen/unresolved;alternateLOWpathsseparate.
- all_crossover_opportunities.csv:allcrosses,qualifyinggates,unknowncoverage,anddecisionclock.
- execution_decisions.csv:actualrejections;notcountedascompletedlosingtrades.
- stock_period_results.csv:already-viewedcalendarbuckets;entryandexitmustbothbeinsidebucket,cross-bucketexclusionsshown.
- unresolved_claims.csv:heldeconomicboundariesnotresolvedbythisrun.

## Limitations and interpretation

Sector is a current-industry leave-one-out peer proxy, not a verified dated sector index. Current-universe survivorship, provider retrospective adjustment, source identity/action/calendar uncertainty, omitted dividends, modeled charges/slippage and sellability/cash-release assumptions remain. Independent retained-episode resets are not shared capital or verified economic continuity. Raw NSE fills and Kite signal prices retain their original review flags. Unknown/failing gates, no-trade stocks, excluded trusts and unresolved accounts remain visible. Historical time buckets have already been viewed; no pristine OOS, calibrated trade probabilities, adjusted statistical significance or live-trade readiness is established.

This test can reject a weak setup or identify a question for further fixed-rule examination; it does not automatically promote a highPFstock. The primary question is whether leadership adds useful stock-wise evidence after costs, not whether any historical winner can be found.

## Verification

{"status": "PASS", "counts": {"paths": 2004, "entry_fills": 14906, "closed_trades": 14314, "signals": 16555}, "old_source_and_code_pins_preserved": 1538, "scope": "All filled-entry permissions, signal clocks, outcome counts, net PnL/R and individual PF reconciled independently from output; existing engine performs per-path cash/mark audit; not a second execution implementation."}

## Next and remaining

No feature expansion. Review the stock-wise reference/setup and later-period evidence before changing anything; do not tune leadership lookback,stop,target or gates to repair losing outcomes. One separate prospective-shadow research milestone remains INACTIVE; no future observation or orders started. Product0remaining;collection0/4remaining(0%bycount),notdata-cleanliness.
