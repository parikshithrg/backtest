# Same delivery setup, verified current charges

All500stocks were rerun through an isolated fee-only adapter. Frozen20/50cross,market/sector/stock gates,25kentry/100kindependent episode cash,5%stop/10%target and bearish-cross exit remain unchanged. Entry dates,quantities,fillprices,exitdates and grossresults match the original runs. No feature expansion.

## Verified fee schedule

Sources: [Zerodha calculator](https://zerodha.com/brokerage-calculator/), [Zerodha charges](https://zerodha.com/charges/), [NSE circular FA73061](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf), [NSE statutory levies](https://www.nseindia.in/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies), [DP tariff](https://support.zerodha.com/category/account-opening/resident-individual/ri-charges/articles/what-do-dp-charges-mean). Six live synthetic calculator examples were checked component-by-component; see source_validation.json and tests.log.

| Charge | Current retail-individual NSE delivery model |
|---|---|
| Brokerage |0|
| STT |0.1%buy and sell|
| NSE transaction+IPFT |0.00307%each side,total;IPFTnot added twice|
| SEBI |10per crore each side|
| Stamp |0.015%buy|
| Trading GST |18%on brokerage/exchange/IPFT/SEBI|
| DP |Standard13+2.34GST=15.34per delivery sale,once per symbol/day|

Same-day CNC roundtrips use intraday brokerage=min(0.03%of order value,20),sell-sideSTT0.025%,buy stamp0.003%,and noDP. Buy fees are provisionally delivery at entry and reconciled only on an actual same-day exit; no future outcome changes entry admission.

The live calculator excludes DP. A flat25000buy/sell example shows55.88plus15.34DP=71.22. OldCENTRAL reserve charges were about300. The old residual reserve was a stress assumption, not ordinary Zerodha brokerage; interpreting it as realistic baseline fees overstated routine charges.

## What changed and what did not

The0.5%/1%residual charge reserves were removed and replaced by itemized fees. CENTRALstill uses0.1%modeled market-fill slippage;HEAVY0.25%. Capacity,gap rejection,modeled cash-credit delays5/10observations,STOP_FIRSTand target-limit execution remain unchanged. HEAVYnow changes operational assumptions,not the published fee schedule. It is not an alternative broker tariff.

This applies CURRENTverified tariffs uniformly to historical prices; it is NOT actual historical fees since2000. Historical brokerage,GST/service tax,stamp,exchangefees and account tariffs differed. Zerodha did not operate throughout this full history. One-paise contract-note minimum/account-day aggregation and account-specific DP discounts are not inferred. Component rounding can differ by around1rupeepluspaise from aggregate calculator quotes. See docs/VERIFIED_DELIVERY_COSTS.md.

## Results: mean R per closed trade, not pooled PF

| Book / execution assumptions | Closed trades | Gross R unchanged | Old charge R | Corrected charge R | Old net R | Corrected net R |
|---|---:|---:|---:|---:|---:|---:|
| REFERENCE / CENTRAL | 4437 | 0.120 | 0.242 | 0.056 | -0.123 | 0.063 |
| REFERENCE / HEAVY | 4421 | 0.077 | 0.443 | 0.056 | -0.366 | 0.021 |
| SETUP / CENTRAL | 2720 | 0.091 | 0.242 | 0.056 | -0.151 | 0.035 |
| SETUP / HEAVY | 2712 | 0.054 | 0.442 | 0.056 | -0.388 | -0.001 |

Correcting the fees makes CENTRALmean setup expectancy modestlypositive. The unchangedHEAVYexecution assumptions nearly erase it. This is a thin descriptive result, not a validated tradable edge or calibrated probability. Shared capital was not rerun; independent episode resets and boundary claims remain.

## Stock-wise CENTRAL comparison

| Stock | Closed trades | Old PF | Corrected PF | Corrected net R | Recent corrected PF / trades | Unresolved entries |
|---|---:|---:|---:|---:|---:|---:|
| RELIANCE | 4 | 0.00 | 0.00 | -1.076 | 0.00 / 3 | 0 |
| HDFCBANK | 9 | 0.59 | 0.80 | -0.108 | 0.77 / 6 | 2 |
| INFY | 6 | 0.69 | 0.89 | -0.093 | 0.00 / 2 | 2 |
| TCS | 11 | 0.90 | 1.19 | 0.096 | 0.81 / 4 | 1 |
| ICICIBANK | 7 | 0.24 | 0.31 | -0.650 | 0.92 / 3 | 1 |
| HINDUNILVR | 12 | 1.58 | 2.11 | 0.514 | 0.60 / 5 | 0 |
| ABB | 11 | 2.38 | 3.11 | 0.847 | No losses / 3 | 0 |
| LT | 8 | 1.02 | 1.36 | 0.166 | 1.82 / 7 | 0 |

All500names,including no-trade stocks and exclusions,are in stock_scorecard.csv. These are closed-trade descriptions; unresolved accounts are not complete outcomes. No stock has20closedsetuptrades(maximum17),so positivePFsremain small-sample evidence. No-loss samples are not infinite edges. PFweightsrupeeprofits/losses;meanRnormalizesindividualstoprisk,so signs can differ.

## Later entry cohorts, CENTRAL setup

| Entry cohort | Closed trades | Old net R | Corrected charge R | Corrected net R | Open / unresolved |
|---|---:|---:|---:|---:|---:|
| EARLY_2000_2015 | 481 | -0.032 | 0.055 | 0.160 | 0 / 73 |
| LATER_2016_2019 | 528 | -0.268 | 0.056 | -0.084 | 0 / 31 |
| RECENT_2020_2026 | 1711 | -0.148 | 0.056 | 0.037 | 9 / 0 |

Entry-cohort assignment includes later exits through frozen24December2026;open/unresolved entries remain attached to their entry cohort. Recent cohorts and the wider history are already viewed,notfreshOOS. Fee correction does not remove the weak2016-2019gross price result or establish a stable stock-leadership advantage.

## Validation and limitations

- Six live calculator cases match expected quote components; ten known-answer/kernel tests pass.
- Exact rational independent calculation checks every actual fill component,DPclassification and same-day reconciliation.
- Legacy adapter mode matches the original kernel fixture; original engine and all original results are preserved.
- All14,290common NATIVE closed trades retain identical entry/exit prices,quantities and grossPnL; no added/removedNATIVEentries.
- Existing path cash/equity audit passed every scenario/episode before marks were discarded for storage.

{"status": "PASS", "counts": {"fills_component_checked": 29220, "trade_pnl_checked": 14314, "same_day_buy_reclassifications": 612}, "independent_fee_method": "EXACT_FRACTIONS_HALF_UP_NO_COST_MODULE_IMPORT", "baseline_artifacts_preserved": 509, "all_prior_study_input_code_pins_preserved": 1538, "stock_rows_checked": 2000, "entry_cohort_rows": 6000, "cash_path_audits": "ALL_PASS_DURING_SIMULATION", "same_day_DP_waived": true, "delivery_DP_charged_once_per_symbol_day_per_independent_path": true}

The source flags remain: current-universe survivorship,currentindustryproxy,provideradjustmenthistory,identity/action/calendar uncertainty,omitteddividends,independent economic resets and conservative execution assumptions. New fees do not certify historical execution.104CENTRALsetupboundaryentries across77stocks and9openentriesremain;107HEAVYboundaryentries across83stocks and8openentriesremain.

## Files

- stock_scorecard.csv:500stock-wise old/correctedCENTRAL/HEAVY/later metrics and flags.
- stock_cost_comparison.csv:2000stock/book/cost comparisons.
- stock_period_cost_comparison.csv:6000entry-cohort comparisons.
- itemized_fill_charges.csv:every actual charge component,including same-day classification.
- entry_outcomes.csv and unresolved_claims.csv:open/unknown outcomes retained.
- execution_comparison.csv:old/new entry,fill and gross-outcome reconciliation.

## Remaining

One separate prospective-shadow research milestone remains inactive;product0remaining;collection0/4remaining(0%bycount),notdata-cleanliness. No feature expansion,parameteroptimization,prospectiveactivation or liveorders. Keep this corrected-current-fee result alongside the original reserve-based study; do not erase the earlier assumptions or claim a historical contract-note reconstruction.
