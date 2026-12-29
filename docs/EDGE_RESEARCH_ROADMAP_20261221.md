# Finding an edge without optimizing the answer

## What to do next

Test **one fixed trend-following hypothesis across a broad, qualified stock panel**, rather than tune the Reliance parameters. First compare the unchanged crossover with the same rule admitted only when the **previous completed Nifty50 close is above its previous 200-session SMA**. This is a proposed next experiment, not an executed or proven improvement. Retain the existing stops, targets, sizing and cost scenarios for that comparison so the incremental question is identifiable. A market filter may reduce exposure and trading costs without improving prediction: compare it with fixed exposure/cash benchmarks and report missed winners as well as avoided losses.

Market → sector → leading stock remains a useful research sequence. Introduce dated sector strength and lagged stock leadership as separately registered comparisons only after the broad-market question is answered; never search a table of regime/sector/stock cells and advertise its best cell as validation. Mean reversion should be a separate hypothesis family with its own declared holding/exit logic, not an extra collection of knobs attached to the trend rule.

We cannot guarantee that an edge will be found. A reproducible null or negative result is useful: it eliminates a hypothesis without consuming an untouched evaluation sample through repeated tuning.

## Five milestones in the new research phase

| # | Work | Completion criterion | Current state |
|---|---|---|---|
| 1 | Reusable, deterministic universe batch infrastructure | Exact Reliance parity; bounded parallel/restart/cache checks; all500 slots visible; synthetic scale check | Implemented; see system verification |
| 2 | Shared qualified inputs and research split | Normalize/evidence-bind usable windows once; qualify market/dated sector inputs and membership; register already-seen data and protected evaluation scope | NEXT |
| 3 | One frozen hypothesis comparison | Record exact rule, eligible universe, dates, costs, benchmarks, primary metric and stopping criteria before results | Pending |
| 4 | Unseen shared-capital portfolio validation | Causal allocation/cash/position limits, net benchmark comparison, dependence-aware uncertainty and multiple-testing control; all variants retained | Pending |
| 5 | Prospective frozen observation and final decision | Record signals before subsequent prices, reconcile fills/costs against the frozen model, assess predeclared evidence requirement | Pending |

**Four milestones remain after infrastructure implementation.** These are work packages, not guaranteed profitable strategies or an estimate of four turns. The earlier fixed Reliance pilot remains complete with no scoped milestones left.

## Lean input work

Reuse the frozen warehouse, shared source proofs, corporate-action/identity ledgers and capability masks. Audit common rules once; normalize each admitted window once; send only exceptions to an investigation queue. Do not repeat completed collection or build a separate engine for each ticker. Keep raw source variants and explicit exclusions. Structural OHLC validity, input-profile readiness and actual research execution admission are separate fields.

The new runner supports the whole manifest, but only the existing **Reliance2007–2019** packet is currently imported as conditionally admitted. The other499 stocks are REVIEW for this execution recipe, not missing or zero-return stocks. Existing raw histories are retained. Integer split/bonus multipliers are supported; fractional unit claims, rights/demergers, price conflicts and other unsupported event accounting must receive appropriate handling or an explicit bounded-window exclusion before execution.

The current500 snapshot can be used for a clearly labeled current-constituent retrospective diagnostic. It cannot establish performance on the historical investable universe. Historical membership/delistings and dated sector classifications are necessary before making that broader claim. Use only past observations for date-level eligibility, liquidity, regime and leadership; never require that a stock survives to the sample end or was later profitable.

## Freeze the evaluation protocol

- Record the hypothesis and every attempted variant, including failures. No large parameter grid or per-stock “best strategy” selection in the first comparison.
- Declare one primary outcome: **net portfolio performance relative to a fixed benchmark**, including idle cash and transaction costs. Keep secondary metrics such as PF, win rate, turnover, drawdown, capacity and trade count separate.
- Include cash, a fixed-capital stock buy-and-hold comparison and a broad-market allocation benchmark. Match declared capital/exposure conventions; do not retrospectively rescale the benchmark to improve the apparent result.
- Record prior exposure to strategy results. Do not automatically call2020–2026 an untouched holdout: the separate Workspace project already conducted historical experiments. Define a genuinely protected strategy-specific evaluation window, or use prospective observations.
- Split by time. Purge training/selection labels or trades whose outcome windows overlap evaluation; any embargo must follow the declared horizon, not a convenient universal number. Warm-up prices from before evaluation are permissible; fitting on evaluation outcomes is not.
- Keep portfolio dependence: stocks moving on the same day are not independent trials. Resample common date blocks for panel/portfolio inference rather than pretending thousands of stock trades are iid. Specify the inference and multiplicity method before looking at the comparison's results.
- If multiple candidates are compared, assess the whole recorded family, not just the winner. A familiar p-value threshold on the selected winner does not account for the search. A trial log is necessary but not a statistical correction by itself.
- Use fixed seeded null controls where helpful: block-resampled returns and timing controls that preserve relevant volatility/dependence constraints. These are controls, not alternate real prices, and never replace an honest unseen test.
- Define a minimum economically useful effect and evidence requirement before running; insufficient observations mean INCONCLUSIVE. Do not choose a minimum trade count or significance test after inspecting the result.
- Stress costs, opening gaps, liquidity/capacity and ambiguous bars. Profit concentration is a diagnostic, not an automatic rejection: trend systems can legitimately rely on relatively few large winners. Judge that concentration alongside uncertainty, costs, other periods and unseen evidence.

No diagnostic can make an already viewed sample unseen. If a rule changes after a test, version it and treat the previous test as development information for that new rule.

## What the infrastructure does now

The batch system screens isolated stock accounts with the frozen SMA baseline. It does **not** sum their P&Ls into a hypothetical INR1lakh portfolio. Shared-capital allocation, simultaneous signals and position-limit effects belong to milestone4. Adding a new strategy requires a versioned implementation/recipe and new trial registration; arbitrary runtime callbacks and optimization grids are not supported.

## Primary research references

The risk of selecting a favorable strategy after many trials is examined by [Bailey et al., The Probability of Backtest Overfitting](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf). Dependence-aware comparison of multiple strategies is treated by [Romano and Wolf, Stepwise Multiple Testing as Formalized Data Snooping](https://www.econ.uzh.ch/dam/jcr%3Affffffff-935a-b0d6-ffff-ffffa286d4d1/etca.pdf). These motivate bounded hypotheses, a complete trial record and a predeclared inference protocol; the current runner does not claim to implement CSCV/PBO or Romano–Wolf testing.
