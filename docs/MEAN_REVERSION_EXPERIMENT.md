# Frozen RSI(2) mean-reversion experiment

This is one historical research hypothesis, not a parameter search or validated trading edge. [Open the read-only results](http://127.0.0.1:8521/research/mean-reversion).

## Reproduce

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/run_mean_reversion.py --workers 4
python3 scripts/verify_mean_reversion.py --workers 4
python3 scripts/report_mean_reversion.py
```

The default run directory is outputs/mean-reversion-20261228. Verified completed stock tasks are reused only when their manifest and result hashes match. Changed code, inputs or policy require a separate output directory/attempt; never overwrite an old experiment to manufacture a better result. Existing source data and published SMA jobs remain untouched. This research wrapper is separate from the ordinary durable SMA queue; the website displays its verified publication rather than mislabeling it as an SMA job.

## Fixed rule

Config: config/research/mean_reversion_rsi2_v1.json. Daily long-only, Wilder RSI2 seeded with the first two gain/loss changes, stock close>SMA200, downcross from RSI>=10to<10,201completed-closes warmup. Next observed open entry; close>SMA5 triggers next-open exit with priority over entry. Existing5%stop/10%target,25kentry,100kper independent episode,CENTRALmodeled charges/slippage/cash/capacity and STOP_FIRSTambiguity remain. No added time stop, broad-market or sector gate. Exact retained source windows reset indicator history, with no interpolation. Existing alternativeLOW is retained separately. The new strategy's legacy adapter SMA exit label is preserved as provenance and translated to MEAN_REVERSION_STICKY_EXIT in its own ledgers; no old engine or old ledger is edited.

EveryJan1from2016through2026 selects stocks only from earlier shadow trades entered and closed before that cutoff: PF>1/min20closed/no already-known unresolved boundary position. This screen is practical, not statistical validation. The selected book is actually resimulated, preserving exits of carried holdings through deselection. Accounts reset independently at retained episode boundaries and are not one shared-capital portfolio. Unsupported boundary positions remain unresolved; ordinary terminal holdings are not forcibly sold.

## Results and interpretation

The500-stock scorecard retains shadow PF/trades, actual selected-policy PF/trades, modeled P&L/costs, net expectancy R, original data flags, unresolved claims, earlier training evidence and2026follow-through. Net R uses each entry's original quantity×(price−stop) before charges as the denominator and net P&L after modeled charges as the numerator. Gaps/slippage can exceed1Rloss. Zero-trade/no-loss samples are not invented finite PFs. No pooled universe PF is a stock-selection metric.

The descriptive selected-policy candidates are AEGISLOG1.05PF/24trades, MUTHOOTFIN1.26/44, NEULANDLAB1.15/32. Their2026PF/counts are0.87/7,3.92/6and0.38/8. These are not current trade recommendations or a stable edge conclusion. The results still need chance/multiple-testing/cost/stability and shared-capital confirmation, followed by prospective shadow observation if a frozen hypothesis merits it. Already-viewed history is not fresh OOS. No adjusted p-value or confidence-bound claim is made here.

Independent verification uses a separate source-indicator/signal/selection/ledger checker, not the strategy implementation. It checks all500stocks and source clocks but does not separately simulate every rejected fill. The tests and result report record the precise checked counts. Original source/calendar/action/identity/provider adjustment/survivorship/dividend and execution-model assumptions remain flags. New boundary-claim counts are strategy-specific; they do not close old data issues. Prospective observation and live orders remain inactive.
