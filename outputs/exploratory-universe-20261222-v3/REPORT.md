# Available-data universe baseline — 22 December 2026

**Actual exploratory simulation completed. The unchanged baseline does not show a positive net edge under any declared cost case in this data/model.** This is a reproducible model result, not certification of historical tradable profits or a statistical proof about future performance.

## Fixed rules

True 20/50 SMA cross, next observed open, ₹25,000 maximum entry notional, ₹1,00,000 initial cash per independent episode, whole shares, 5% stop, 10% target. No regime filter, optimization, pyramiding or forced final sale. Fixed prior-volume capacity, adverse tick rounding, delayed cash release and LIGHT/CENTRAL/HEAVY cost scenarios are unchanged. A stop is a trigger: gaps, blocked exits and source issues can produce losses larger than 5%.

## Actual outcomes

| Cost case | Closed trades | Win rate | Pooled net profit factor | Stocks with positive closed P&L |
|---|---:|---:|---:|---:|
| LIGHT | 10,842 | 37.35% | 0.940 | 212 / 497 |
| CENTRAL | 10,868 | 36.20% | 0.792 | 142 / 497 |
| HEAVY | 10,834 | 34.72% | 0.567 | 59 / 497 |

Primary CENTRAL/STOP_FIRST: 10,868 closed trades; pooled closed net P&L **₹-2,104,454.45** across independent accounts. Median finite stock profit factor **0.772**. 489 stocks have closed trades; 8 have none. 143 episodes finish with a marked open position.

**Do not treat the summed P&L as the return on one ₹1 lakh portfolio.** Every episode has its own ₹1 lakh initial model account. Profit factor pools closed-trade gains/losses; it is not an average stock return. Histories and episode lengths differ. Model costs include fees on open entries; closed-trade PF only includes completed round trips. Final open positions have no assumed exit fee.

| Intrabar path | LIGHT PF | CENTRAL PF | HEAVY PF |
|---|---:|---:|---:|
| STOP_FIRST | 0.940 | 0.792 | 0.567 |
| TARGET_FIRST | 0.943 | 0.794 | 0.568 |

The alternate Reliance LOW sensitivity applies only to its affected episode, not the entire universe. All six native cost/intrabar combinations and all applicable Reliance alternate paths are saved.

## Coverage and limitations

- All **500 frozen labels** were processed by four workers; **497 stocks simulated, 3 trusts excluded** (BAGMANE, BIRET, EMBASSY), zero calculation errors.
- **1,991,253 / 1,995,203 source observations retained** (99.802%). 755 independent episodes, observed dates 2000-01-03 to 2026-11-30. These are observed coverage percentages, not historical completeness.
- 69 invalid/conflicting/unsupported native bars quarantined; 410 otherwise valid observations fall in segments shorter than 52 bars. The remaining excluded observations belong to the three trusts.
- 325 declared integer unit events modeled. Unsupported complex/fractional/unclear events split episodes; no position or equity is carried across those boundaries. New episodes restart flat and require fresh warm-up. Boundary selection uses source evidence, not profitability.
- **583,262 structurally valid source observations have blank native ISINs.** Historical security identity and shareholder-claim continuity remain uncertain. Missing action records and source ex-date/quote timing can cause artificial jumps. No annual-report clearance is implied.
- All-episode diagnostics retain **196 close changes exceeding ±30% after the declared unit factors**, and **14 primary closed trades exceeding ±20% net return**. These are review flags, not automatically errors, and no outcomes were removed after seeing profitability. Some extreme outcomes may reflect missing actions, special distributions or blocked execution.
- Current NIFTY 500 membership is applied retrospectively: survivorship and selection bias remain. These are not point-in-time constituent portfolios. The source clock does not certify every historical exchange session, listing-date coverage or tradability.
- Raw exchange OHLC is retained. Cash dividends and other unmodeled shareholder claims are excluded. This is not total-return accounting.
- Costs are modeled reserves, not reconstructed Zerodha invoices. The original reference rates are extrapolated outside 2007–2019 as explicit assumptions. Tick, slippage, capacity, sellability and settlement conventions are hypotheses rather than verified historical fills.
- No fresh out-of-sample performance, independent-trade p-value or future edge is claimed. The 2027–2028 prospective reservation remains inactive.

## Time slices of the same primary run

Grouped by trade exit date; not separate optimized or independently fitted strategies. Episodes can cross these dates.

| Existing evaluation bucket | Closed trades | Pooled net PF |
|---|---:|---:|
| 2000–2015 development | 3,257 | 0.866 |
| 2016–2019 previously viewed replay | 2,029 | 0.675 |
| 2020–2026 retrospective validation | 5,582 | 0.794 |

## Reproducibility and checks

This final v3 release supersedes the preserved initial and intermediate attempts. Source-only parser corrections recognize abbreviated unit notices and prevent bonus debentures/NCRPS claims from being treated as equity-share bonuses. Strategy parameters were unchanged.

- Frozen input/code manifest, per-stock normalized inputs and per-stock compressed results are saved here. Original strict admission records were not weakened.
- All daily cash/equity arithmetic and closed-trade accounting were independently replayed during every complete path. Separate review reconciled all aggregate tables and eight deterministic stock samples against native sources and causal signals.
- All 12 original sealed Reliance paths match the new execution kernel exactly apart from explicit cost-evidence labels. Full project tests: 865 passed, including source-abbreviation and noncash-security claim regressions.

```bash
cd /home/parikshith/Documents/Backtests
PYTHONPATH=src python3 scripts/run_available_universe.py --out outputs/exploratory-universe-20261222-v3 --workers 4
```

Resume requires matching manifest and shard hashes. Different code or input data requires a new output directory. Use `--symbols RELIANCE TCS` with a separate output directory for a reproducible subset.

## Revised work order

1. Shared collection freeze and reusable runner: complete.
2. Available-data unchanged baseline across the universe: complete, with the exclusions/assumptions above.
3. Next: preregister one regime-conditioned comparison against this unchanged baseline; fix only identified source/execution defects and report sensitivities. No parameter search.
4. Then: dependence-aware robustness and a shared-capital portfolio test; previously viewed history cannot become fresh OOS.
5. Finally: activate preregistered prospective observation before its start.

**Three of five research milestones remain. Scoped collection milestones remaining: 0 / 4 (0% by milestone count); unresolved historical coverage is documented rather than declared complete.**
