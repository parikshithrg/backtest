# Unchanged delivery setup, verified current-cost scenario

The entry/exit, market/sector/stock gates, universe, data, INR25000allocation, INR100000independent episode cash,5%stop,10%target and bearish-crossover exit remain frozen. This rerun replaces the old arbitrary residual reserve with published charges and handles same-day CNC netting. There is no website feature expansion.

## Verified sources

- [Zerodha live brokerage calculator](https://zerodha.com/brokerage-calculator/): six synthetic examples captured in outputs/delivery-leadership-cost-corrected-v1/source_validation.json.
- [Zerodha charges](https://zerodha.com/charges/): retail individual delivery brokerage, statutory rates and DP tariff.
- [NSE circular NSE/FA/73061](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf), dated27February2026,effective1March2026: cash market transaction306.99plusIPFT0.01=307rupees per crore each side.
- [NSE levies](https://www.nseindia.in/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies): STT, SEBI, stamp and GST.
- [Zerodha DP charges](https://support.zerodha.com/category/account-opening/resident-individual/ri-charges/articles/what-do-dp-charges-mean): standard13plus18%GST=15.34per stock sold per day. Discounted account tiers are not inferred.
- [Same-day CNC treatment](https://support.zerodha.com/category/account-opening/resident-individual/ri-charges/articles/brokerage-charged-for-partial-delivery): intraday brokerage applies to shares bought and sold in the same session.
- [BTST](https://support.zerodha.com/category/trading-and-markets/trading-faqs/general/articles/how-to-do-btst): DP applies to next-day delivery sales too.

## Modeled cash charges

| Component | Overnight delivery | Same-day netted CNC |
|---|---|---|
| Brokerage | Zero for retail individual | Lower of0.03%or20per executed order |
| STT |0.1%each side |0.025%sell only |
| NSE transaction plus IPFT |0.00307%each side,total,not double counted |Same |
| SEBI |10per crore each side |Same |
| Stamp |0.015%buy |0.003%buy |
| GST trading |18%on brokerage/exchange/IPFT/SEBI |Same |
| DP |Standard13+2.34GST on a delivery sale |None |

There is one full position and no re-entry after an exit on the same stock/day, so each execution path has at most one delivery sell per symbol/day. Each alternative path is a separate hypothetical account, not an additional sale in the same real account. No partial-order or cross-account netting model is invented.

DP GST is added once and is excluded from trading GST. The calculator excludes DP in its displayed total. A flat25000buy/sell example shows55.88plus15.34DP=71.22,versus roughly300under the old CENTRAL reserve.

## Fee-only execution adapter

Original product_independent.py and earlier results are preserved. verified_fee_kernel.py copies the existing function with only side-aware fee calls and same-day charge reconciliation. cost_profile=None retains exact legacy output for fixtures; the verified profile replaces fees only. For a same-day exit, provisional delivery buy fees are reclassified at the exit, both legs use intraday charges, and the cash/spendable adjustment is recorded. No future exit is used to admit an entry. Existing daily cash replay validates the adjustment. Unsupported funding deficits fail; no borrowing is added.

Slippage remains0.1%per market fill for CENTRAL and0.25%for HEAVY. Prior-volume proxy, allocation/gap rejection, modeled cash-release delays5/10observations,STOP_FIRSTand target-limit treatment remain unchanged. Scenario.reserve is retained in old scenario metadata for identity but is ignored by the new fee callback. These operational assumptions are not exchange charges or verified current settlement rules. Neither slippage nor cash-release timing has been improved to obtain better returns.

## Historical and rounding limits

This is a CONSTANT CURRENT-TARIFF SCENARIO on historical prices, not a reconstruction of Zerodha fees since2000. Zerodha did not exist throughout that history; historical brokerage, state-specific stamp, GST/service tax, exchange rates and account-specific discounts differed. Current rates are deliberately applied uniformly so present-tariff economics can be compared under unchanged signals. No historical fee-certification claim.

STT and stamp use half-up rupee rounding; other components use paise rounding. Actual contract-day aggregation across orders/stocks can differ. Calculator examples aggregate delivery STT across both legs; the execution model charges each fill/day separately, so differences of roughly1rupee plus paise can occur. Its quoted delivery brokerage remains zero; the published1paiseaccount-day contract-note minimum is not allocated across independent stock accounts. This is not a reconstruction of an actual contract note. AMC, interest, call-and-trade, account discounts, income tax and MTF are outside this unlevered self-executed trade-cost scope.

## Reproduce

From project root, with the pinned raw data present:

```
PYTHONPATH=src:tests python3 -m unittest test_zerodha_delivery_costs
PYTHONPATH=src python3 scripts/run_verified_cost_study.py
```

The runner refuses an existing manifest. Preserve the accepted outputs and any failed attempt; use a new explicitly configured output folder to rerun. Do not overwrite earlier reserve-based research or change thresholds in response to this cost comparison.
