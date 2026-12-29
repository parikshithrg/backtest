# Individual-stock regime comparison — 22 December 2026

## Fixed comparison

New BUY crosses require the previous completed stock-session Nifty 50 close > its trailing 200 observed-close SMA. Equality is non-bullish. Existing SMA/bracket exits remain unchanged; turning bearish never forces liquidation. Blocked entries are not retried without a new cross. ₹25,000 entry budget, ₹1 lakh per independent episode, 5% stop, 10% target, all costs/execution assumptions and all source episodes are unchanged. No parameter search.

Three references are retained: original unfiltered baseline; a matched control that blocks entries only when the benchmark is UNKNOWN; and the bullish-regime arm. The matched control prevents missing index coverage being mistaken for a regime benefit.

## Stock-level actual results

All headline PF values below belong to individual stocks and include modeled costs. No universe-pooled PF is used to select stocks.

| Primary CENTRAL/STOP_FIRST measure | Matched control | Regime filter |
|---|---:|---:|
| Stocks with closed trades | 489 | 469 |
| Stocks with individual PF > 1 | 140 | 152 |
| Stocks with PF > 1 and at least 20 closed trades | 64 | 49 |

Among 465 stocks with finite PF in both arms: **238 improved, 205 worsened, 22 were unchanged**. PF changes can also reflect different/smaller trade samples; improvement is not a significance test.

## Saved research candidate list

Frozen screen: individual stock PF > 1 and at least 20 closed trades under CENTRAL/STOP_FIRST. Twenty is a practical minimum, not proof of adequate statistical power; it was frozen before filtered outcomes. Full-history screening is retrospective and cannot validate future stock selection.

| Stock | Matched PF | Filtered PF | Filtered trades | Source shock flags |
|---|---:|---:|---:|---:|
| JINDALSTEL | 1.60 | 2.29 | 25 | 1 |
| PNB | 1.52 | 2.19 | 25 | 1 |
| ASIANPAINT | 1.58 | 1.68 | 33 | 2 |
| COFORGE | 1.86 | 1.66 | 31 | 0 |
| BOSCHLTD | 1.52 | 1.64 | 25 | 1 |
| SHREECEM | 1.85 | 1.63 | 22 | 0 |
| UNITDSPR | 1.21 | 1.60 | 38 | 1 |
| OIL | 1.56 | 1.58 | 23 | 0 |
| TITAN | 1.55 | 1.53 | 27 | 0 |
| BAJAJFINSV | 1.48 | 1.49 | 25 | 0 |
| YESBANK | 1.06 | 1.49 | 23 | 7 |
| DIVISLAB | 1.03 | 1.46 | 33 | 0 |
| CUMMINSIND | 1.21 | 1.46 | 31 | 1 |
| HAVELLS | 1.06 | 1.46 | 36 | 3 |
| ZYDUSLIFE | 1.02 | 1.44 | 22 | 0 |

The complete list is `stock_pf_watchlist.csv` / `.json`; all 500 labels and all paths are in `individual_stock_comparison_with_original.csv`. Source-shock flags are review markers, not automatic errors or a post-hoc removal rule. Very high PF without losses is labeled INF; it is not ranked as validated certainty. No-trade and excluded labels remain visible rather than receiving invented zero PF.

## Does earlier PF selection persist later?

Selection uses only closed trades entered and exited during 2000–2015, PF > 1, and at least 20 trades. Selected identities are frozen before examining their later rows. Later tables use trades entered AND exited in each later bucket; cross-boundary trades are excluded from that bucket only. This is an historical selection diagnostic, not a fresh OOS claim; histories and the earlier baseline have already been inspected.

| Arm | Stocks selected using 2000–2015 | 2016–2019: PF > 1 / selected with trades | 2020–2026: PF > 1 / selected with trades |
|---|---:|---:|---:|
| BASELINE | 20 | 4/20 | 9/20 |
| REGIME | 7 | 3/7 | 1/7 |

Every selected stock’s later PF and trade count is saved in `selected_stocks_later_results.csv`. Stocks with no later trades are not called successes. Small later samples remain flagged. The stock filter is a research screen, not a permanent list of winners.

## Costs and ambiguity

| Cost scenario / STOP_FIRST | Matched stocks with PF > 1 and 20+ trades | Filtered stocks with PF > 1 and 20+ trades |
|---|---:|---:|
| LIGHT | 107 | 81 |
| CENTRAL | 64 | 49 |
| HEAVY | 16 | 15 |

All STOP_FIRST/TARGET_FIRST paths and the applicable Reliance alternative-LOW path are retained. Do not average or select the most favorable branch. Different costs can change fills, whole-share quantity, capacity and subsequent trade counts.

## Data and interpretation limits

- All 500 current labels are represented; 497 ordinary stocks are simulated across 755 independent episodes, with three RR trusts excluded. Current membership applied to older history is survivorship-biased.
- The index has 6,685 source closes from 2000-01-03 through **2026-11-20**. Its first known SMA200 observation is 2000-10-19. Stock prices extend to2026-11-30. No index value is forward-filled. Missing index coverage and initial warm-up block both arms equally; existing positions continue to use unchanged exits.
- BUY cross opportunities suppressed by matched control: {'UNKNOWN': 285}. Regime filter suppressions: {'NOT_BULLISH': 6158, 'UNKNOWN': 285}. These count signal opportunities, not necessarily otherwise filled entries.
- The regime is one broad-market trend proxy, not the site’s reconstructed multi-input risk-on score. Index close publication timing and full historical calendars remain uncertified. The gate uses the exact previous observed stock session; gaps in stock observations can make this information older than the latest market close.
- The same 1,991,253 observations and source-action treatments as the baseline are reused. Missing actions, blank ISINs, event timing, excluded dividends/noncash claims, 69 quarantined native bars and independent episode resets remain unresolved. PF joins a stock’s closed trades across episodes; it does not stitch equity curves.
- 11 filtered primary trades have absolute net returns above 20%; they remain in results with stock-level review flags. A 5% stop is not a guaranteed realized loss cap.
- Historical fees outside the bounded reference period are explicit cost assumptions, not reconstructed invoices. Slippage, capacity, sellability and cash-release conventions remain model hypotheses.
- No shared-capital portfolio, statistical significance or fresh unseen/prospective performance is established. PF > 1 on selected history alone is insufficient evidence of future edge.

## Reproduction and next milestones

```bash
cd /home/parikshith/Documents/Backtests
PYTHONPATH=src python3 scripts/run_regime_comparison.py --out outputs/regime-comparison-20261222 --workers 4
```

The manifest binds the original packets/results, code, benchmark and frozen screen. Both arms retain ledgers, primary daily marks, complete path accounting checks and per-stock cache hashes. Full project tests: **884 passed**. Independent review reconciled all 1,000 primary individual-stock PF rows and checked 3,710 causal buy fills plus 95,592 daily accounting marks across eight stocks.

Research milestone 3 (regime comparison) is complete. **Two research milestones remain:** (4) dependence-aware robustness, stock-selection stability and shared-capital portfolio evaluation; (5) preregistered prospective observation. Scoped collection 0/4 remaining (0% by milestone count), with historical uncertainties retained.
