# Four-arm trend following and earlier-only selection — 28 December 2026

Completed all **500 stocks**, four fixed entry-filter arms and four actually simulated annual-selection books. Outputs contain **4,000 primary stock/book/arm rows**, 4,008 rows including the retained alternative-LOW path, and **22,000 annual selection rows**. CENTRAL costs, STOP_FIRST,20/50SMA,₹25,000entry,₹1lakh per independent episode,5%stop/10%target are unchanged. This is daily delivery research; no intraday results are mixed in.

**No validated edge was established.** None of the earlier-selected policy books has a stock with PF>1 and at least20closed trades. Some stock-wise PFs are positive, but samples are too small or accounts unresolved. This minimum is only a descriptive screen, not a statistical confidence threshold. No pooled universe PF or pooled profit is used to identify stocks.

## Actual stock-wise arm summary

| Arm | Shadow stocks with trades | Shadow complete PF>1 /20+ | Selected before2026 | Policy stocks with trades | Policy complete PF>1 /20+ | Policy stocks with boundary claims |
| --- | --- | --- | --- | --- | --- | --- |
| BASELINE | 490 | 18 | 18 | 24 | 0 | 2 |
| MARKET | 477 | 15 | 12 | 13 | 0 | 1 |
| SECTOR | 484 | 13 | 16 | 17 | 0 | 0 |
| BOTH | 465 | 3 | 3 | 2 | 0 | 0 |

Shadow columns cover available2000–24Dec2026and are descriptive; selection-policy columns cover entries from2016onward using each earlier Jan1list. All paths retain current-data flags. Counts of candidates across arms are not a paired significance test or proof that one filter is superior.

## Earlier-selected examples, including later losses

These examples are ordered by **pre2026 training PF**, three per arm; later results never determine the displayed list. No-loss results are labeled rather than ranked as a proven infinite edge. The2026numbers are closed-trade exit-year policy results through24December; carried-in trades are separately counted in the files. Stocks with no trades are not treated as winners.

| Stock | Arm | Training PF / trades before2026 | Actual2026 PF / trades |
| --- | --- | --- | --- |
| ABREL | BASELINE | 2.41 / 24 | 0.70 / 3 |
| WHIRLPOOL | BASELINE | 1.96 / 25 | 0.46 / 5 |
| BAJAJFINSV | BASELINE | 1.86 / 31 | 0.49 / 4 |
| BAJAJFINSV | MARKET | 2.08 / 22 | 0.00 / 2 |
| UNITDSPR | MARKET | 1.47 / 27 | 0.00 / 2 |
| RAMCOCEM | MARKET | 1.45 / 21 | 1.37 / 2 |
| ESCORTS | SECTOR | 1.64 / 20 | 0.00 / 2 |
| TITAN | SECTOR | 1.60 / 20 | 1.36 / 2 |
| ABB | SECTOR | 1.42 / 25 | No losses / 2 |
| ABB | BOTH | 2.12 / 21 | No losses / 1 |
| LT | BOTH | 1.32 / 21 | 0.00 / 1 |
| HINDUNILVR | BOTH | 1.31 / 20 | — / 0 |

## Reproducible rules

1. Four arms: matched baseline; bullish-market gate; sector-leadership gate; both gates. Every arm requires the same known market and sector inputs. The old unfiltered baseline is a separately retained coverage reference, not another optimized arm.
2. Market: previous completed Nifty50close strictly above its200-observed-close SMA. Sector: equal-weight peer mean20benchmark-session return positive and above Nifty50's matching return, excluding the target stock. Exact endpoints must be in the same peer episode; no filling. Require at least3peers and25%ofcurrentmappedpeers. These are peer proxies using **current industry labels**, not verified dated historical sector indices/memberships.
3. Entry gates use only the previous completed stock-session inputs; exits, stop/target mechanics, fees, cash-release and sizing are unchanged. A suppressed cross is not retried without a new cross. Missing input is UNKNOWN, not bearish. Of16555raw buy crosses,294lack common market/sector coverage and are blocked in all arms.
4. Every Jan1from2016through2026, select a stock within each arm only if its earlier shadow book has PF>1 and at least20trades both entered and closed before that date, with no already-known unresolved boundary position. No ranking cap or later-outcome selection. Open trades do not enter training PF. Then **resimulate** the selected entry policy; do not merely filter previously saved trades. Existing positions retain their exits when selection changes.
5. Unsupported episode boundaries retain independently reset accounts, as in the existing model. Held positions at a known boundary are flagged as unresolved, not silently liquidated or assigned a complete economic return. Boundary knowledge is dated to the next observed episode or retained barrier; it cannot disqualify an earlier selection before that date. Terminal open positions without a known later boundary are reported separately, not automatically classified as failed exits.

## Validation and retained limitations

Independent four-worker checks passed for all500stocks: **1,733,528peer-return endpoints**,6,708benchmark states,16,555raw cross clocks,28,051accepted entries,27,026closed-trade P&Ls and14,986,088primary daily marks. They verify sources, peer sums/leave-one-out gates, exact prior signal dates, every annual selection and ledger arithmetic. They do not constitute a second implementation of every rejected fill. All **1,030 tests passed**, including10 new causal/gate/selection/engine-parity fixtures and two read-only publication-route tests.

852primary shadow/policy boundary-claim rows affect139distinctstocks across arms/episodes. These are a separate daily economic-continuity diagnostic, not the188previously recorded intraday paths. The three trusts remain excluded. All original source/identity/calendar/action/dividend/provider-adjustment/publication flags remain. Fees and execution are model assumptions; current industry membership is retrospective. Data already viewed cannot be relabeled fresh OOS. No p-values adjusted for4arms×500stocks, robust edge conclusion, shared-capital strategy performance or prospective trading are claimed in this run.

The first attempt stopped on JSON metric serialization and is retained at `../four-arm-trend-20261228-attempt1`; no rules were tuned. Accepted attempt manifest: `50d429de60991581b8af9933b55af64e5a9f268a2aaad0dcdc68edf58d260379`. Fixed old inputs and economic modules remain unchanged.

## Stock-wise files

- [500-stock scorecard](stock_scorecard.csv): original reference plus all four shadow/policy/2026selection columns.
- [2,000 stock/arm comparisons](all_stock_comparison.csv).
- [4,000 primary results](primary_stock_results.csv); [all4,008pathrows](stock_wise_results.csv).
- [22,000annualselectionrows](annual_earlier_selection.csv); [2026selectionfollow-through](selection_2026_followthrough.csv).
- [Unresolvedboundaryclaims](unresolved_boundary_claims.csv); [independentverification](independent_verification.json).

**Three research campaign milestones remain:** a simple mean-reversion experiment; chance/multiple-testing/robustness and shared-capital confirmation; prospective shadow observation (inactive). The four-arm comparison and earlier-only selection phases are complete. Product milestones remain0; collection0/4remaining(0%by milestone count), not a cleanliness estimate.
