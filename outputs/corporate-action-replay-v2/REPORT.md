# Corporate action replay v2

Open /?view=actions in the dashboard. This snapshot supersedes the conditional estimates in docs/CORPORATE_ACTION_REPLAY_V1.md. Strategy parameters and original controls are unchanged.

The candidate shared portfolio from January 2024 through 24 December 2026 returned 8.10% → 18.85% under Central ASC, 24.66% → 26.12% under Central DESC, 5.46% → 16.30% under Heavy ASC and 24.57% → 26.41% under Heavy DESC. See portfolio.csv for both strategies and stocks.csv for all 500 stocks. summary.csv and stock_cases.csv are baseline inputs.

Evidence in evidence.csv resolves 29 dividend exposures and 14 blocked bonus cases. Exchange admission dates approximate availability. Gross ex-date receivables contribute to marked value and cannot fund purchases. Special dividend bracket adjustments are modeled. Broker credits, tax, order handling and historical coverage remain unverified.

The dashboard reads the frozen publication directly. To rerun, use a separate working copy of this directory with the restored local research archive at ~/Documents/Backtests and the inputs identified in inputs.csv. Start without control and conditional directories. Run python3 replay.py control, python3 replay.py conditional, python3 reconcile.py and python3 publish.py in order. Local compressed simulation intermediates and source market data are excluded from this publication.
