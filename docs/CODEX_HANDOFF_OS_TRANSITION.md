# Codex handoff — Backtests OS transition

## Scope and state

Dedicated project: `/home/parikshith/Documents/Backtests`. Remote: https://github.com/parikshithrg/backtest, branch main. Separate from Workspace 2.0 and Trading Mentorship. This run only packages an OS migration; no strategy, data or website behavior changed.

Read AGENTS.md and MEMORY.md before acting. The user wants a lean research engine with individual-stock profit factors, trade counts, net results, small-sample and unresolved-data flags; backend calculations, concise result displays, no feature expansion unless requested. Never tune results to look good or silently relax frozen gates.

## Where research stopped

The latest requested work was **additional RELIANCE daily price-only continuation/reversal patterns**, saved at `outputs/reliance-price-patterns-v2/REPORT.md`. The preceding scan is `outputs/reliance-price-patterns-v1/REPORT.md`. Both are descriptive exploration, not a validated tradable edge.

7,729 stored NSE daily closes, 29 Nov 1995 through 24 Dec 2026; six continuity segments after documented bonus normalization, unresolved action/source boundaries retained. This is stored NSE coverage, not complete listing-life BSE history. No indicators, costs or executable trading strategy in these scans.

- Strong bullish body at least 2% from open and upper-quarter close: 677 next-day observations; mean +0.3133%, 53.3% positive, versus ordinary mean +0.0857%; era effects vary.
- Gap down at least 2%, then close above open: 65 nonoverlapping 20-session observations; mean +4.8973%, 64.6% positive; only seven modern events.
- First five successive up closes: 110 20-session observations, mean −0.2462% versus ordinary +1.6884%; alternative source mean +0.063%, so underperformance is more defensible than a stable outright reversal.
- Gap-up same-day fading varies materially by era. Historical means are neither independent confirmation nor guaranteed execution profits.

The entire 14-condition family, horizons, eras and alternative bases remain published (896 summary rows, 31,688 event windows); no cherry-picked subset replaces the full report. Earlier study source conflicts and small samples remain flagged.

## Earlier delivery evidence

`outputs/zerodha-cash-availability-v1/REPORT.md`: corrected sale cash availability; no artificial 5/10-session delay. ₹1 lakh total, ₹25,000 maximum allocation including charges, maximum four stocks. Frozen setups use 20/50 crossover, sector-200/leadership conditions and the specified RS branch, 5% stop / 10% target, next-open execution, STOP_FIRST ambiguity treatment. Consult each frozen manifest for exact rules; do not merge variants.

`outputs/zerodha-allin-yearly-v1/REPORT.md`: individual-stock/yearly results under both cost cases and both symbol priorities. `outputs/zerodha-allin-multiyear-v1/REPORT.md`: GLAND and WHIRLPOOL satisfy a descriptive two-profitable-year screen across four cases, but only 2–3 closes per case and dependence on partial 2026. Neither demonstrates a validated stock-wise edge; none is profitable in both complete 2024 and 2025 under that screen. Preserve priority sensitivity and unresolved positions.

Published repository index: `docs/repository/research_update_index.json`; large derived exports are losslessly packaged under `docs/repository/research_exports/`. Full local data, execution shards, queue databases and many detailed results require the OS backup; Git clone alone is insufficient.

## Milestones and next action

Product milestones: zero remaining. Original collection milestones: zero of four remaining (0% by milestone count, **not** proof that data is clean). Four original research items are conditional/inactive; prospective trading remains INACTIVE. No live or paper execution authorization. No new research experiment is pending by default. After restoration, report state and await the user's next instruction.

## Operational recovery

Use `docs/OS_TRANSITION_PLAN.md`. Preserve the original absolute path. Credentials are not included; reconnect Kite only when required. Worker recorded stopped, with no active jobs at packaging; verify live state after restoration. Do not reuse old lock/PID/session files. Standard platform: Linux/Python3.14.4. Previous isolated suite: 1,270 passed, four optional skips; known monolithic Decimal context order issue is documented. Frozen source/economic hashes must remain unchanged.
