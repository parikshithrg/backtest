# A lean research plan for finding an edge with the existing engine

Status: PROPOSED PLAN ONLY. Created 29 December 2026. No strategy or engine change, new run, paper activation, live order or feature development is authorized by this document.

## The decision we are trying to make

Can one precisely defined delivery trend-following setup identify economically favorable opportunities, after realistic costs and capital constraints, more reliably than a simple matched reference?

We will keep individual-stock PF, sample counts and results visible throughout. We will not require a stock to have a high historical PF before it can participate in this research. The previous minimum-five/PF screen remains archived as an unsuccessful selection hypothesis; the inherited strict 20 reference remains empty. Removing the screen from the proposed research population is not a new entry strategy: the unselected full-universe setup already exists in frozen results.

A favorable average across stocks is not proof of an edge for a particular stock. Conversely, insufficient per-stock samples are not a reason to stop studying a common setup across many opportunities. These are different estimands and will be labeled separately.

## What we already have, and will not rebuild

- Daily stock histories, sector/index histories, source flags and known economic boundaries.
- A reproducible SMA20/50 delivery engine with next-observed-open entries, 5% stops, 10% targets, bearish-cross exits and STOP_FIRST handling.
- Verified current fee logic; CENTRAL 0.10% slippage/5-observation cash release and HEAVY 0.25%/10 observations. HEAVY is a joint execution stress, not a pure slippage change. Current tariffs applied historically are a scenario, not reconstructed historical broker bills.
- Actual sector-agnostic reference, sector-trend/stock-leadership setup, positive-sector-RS and nonpositive-sector-RS runs.
- Stock/year/sector diagnostics, annual earlier-only selection and matched random comparisons.
- An existing shared-capital execution engine and ASC/DESC symbol-priority sensitivity. No dynamic historical-PF priority is needed.
- Existing CSVs and a results site. The plan needs research runs and reports, not additional screens, indicators, strategies, data feeds or infrastructure.

Do not reopen release verification or an exhaustive collection audit. Investigate only a defect that could materially alter the proposed experiment. Preserve source exclusions and uncertainty; no favorable silent repair or hindsight clearance.

## Current evidence to carry forward

The latest earlier-PF selection study selected49 names, 31 with later closed trades; maximum later stock samples were 4 CENTRAL and 3 HEAVY.84/199 central-cost and77/199 higher-cost matched random groups matched or beat its primary score. Without 2024,145/199 and148/199 did so; the selected HEAVY fixed-ledger remainder lost ₹1,907.52. These conditional ranks are not calibrated significance p-values.

Those findings argue against promoting the historical-PF screen. They do not, by themselves, settle whether the underlying setup has positive net expectancy without that screen.

All historical outcomes through 24December 2026 have already influenced research. Neither a new chronological split of those same inspected outcomes nor another annual walk-forward run becomes pristine out-of-sample evidence. Historical analysis below is discovery and triage. Confirmation requires genuinely unseen observations.

## The sequence: eight steps in five research packages

### Package 1 - Decide what deserves another test

### Step 1. Consolidate the existing experiments into one evidence matrix

**Work:** reuse the frozen results, without rerunning unchanged cases, to compare:

1. Matched stock-leadership crossover reference without the sector > SMA200 gate.
2. Sector>SMA200 plus stock 20-return>sector 20-return, without an RS sign restriction.
3. That same setup with positive sector 20 RS versus same-endpoint Nifty.
4. That same setup with nonpositive sector 20 RS versus same-endpoint Nifty.

Show the later annual-PF selection screen separately as a selection overlay; it is not another independent discovery.

The first reference already requires known sector200/stock20 endpoints and stock leadership; it is not a pure crossover or an isolated test of the stock-leadership gate. State exactly which condition each comparison isolates.

Use common supported stock/date coverage for each incremental comparison. Keep an unknown-data rejection separate from rejection by the proposed signal. Do not compare the old Nifty/peer-proxy setup as if its different coverage were a matched control. Do not subtract results from separately funded accounts and call that an investable portfolio.

**Outputs:** one compact stock-wise/sector-wise/yearly evidence matrix and an explicit contribution note: what each existing filter added, what opportunities it removed, and what costs erased. Preserve losing years, no-trade slots, open positions and claims.

**Decision:** identify whether any existing candidate merits continued observation. Do not automatically promote the nonpositive sign because it ranked best after inspecting this history. If every candidate is economically weak, stop this setup family rather than manufacture a winner.

**Completion condition:** a single candidate decision or an explicit rejection; not another broad audit.

### Step 2. Freeze one candidate and one primary question

**Starting candidate for consideration, not an automatic winner:** the existing nonpositive-sector-RS setup without the annual PF screen. It has a defined saved execution history, so it can be evaluated without inventing a new strategy.

If it survives Step 1, freeze these existing rules:

- Fresh stock 20/50 SMA bullish crossover.
- Actual mapped sector close above its200 SMA.
- Stock 20 return above sector 20 return on the same established endpoints.
- Sector 20/Nifty same-endpoint growth ratio <= 1; equality included, unknown rejected.
- Next observed open; ₹25,000 entry budget; existing 5% stop, 10% target and bearish-cross exit; STOP_FIRST.
- Existing source, volume/capacity, cash-release and fee assumptions.
- No Nifty SMA200 gate, discretionary catalyst override, sector whitelist, new time exit or PF threshold.

The primary question is whether this setup improves later net outcomes compared with the otherwise matched sector/stock-leadership setup without the RS sign gate. Absolute profitability and incremental value are separate: beating a losing reference while still losing is not enough.

Freeze the candidate, comparator, universe handling, information timestamps, metrics, historical scope and review decisions in one research contract. Both RS signs and all previous variants stay in the trial register. Do not run a parameter grid.

**Output:** one-page experiment contract. A rejection in Step 1 means this contract is not activated by default.

### Package 2 - Understand the observed economics and fragility

### Step 3. Separate predictive behavior from implementation effects

Use existing actual ledgers and the corresponding saved signals to answer:

- Does the candidate have favorable gross behavior after its modeled fills?
- How much do fees consume?
- What changes under HEAVY execution, including cash-release effects?
- How often do stops, targets and bearish-cross exits occur, and how long is capital occupied?
- Do unknown source information, unavailable fills or economic boundaries prevent a complete account conclusion?

Use netR and payoff distributions together with stock PF/counts; avoid pooled PF as a headline selection measure. Primary historical comparison: paired stock/year closed netR contribution on common eligible slots, including valid zero-trade slots. Keep the same denominator between books. Report per-trade expectancy and equal-active-stock statistics as secondary diagnostics, since conditioning on trades changes the population. No-trade does not mean known zero expectancy for an individual stock.

Label gross results as after modeled slippage unless an actual pre-slippage control was executed. Do not infer a pure-slippage effect by subtracting CENTRAL from HEAVY. Do not describe fee arithmetic as an actual new execution if changed funding could affect entries.

**Output:** a short economic attribution report, all 500 stock rows and the full opportunity/claim denominator.

**Decision:** weak raw behavior is a signal problem; favorable raw behavior erased by realistic costs is an implementation-economics problem. These lead to different future hypotheses, not automatic psychological blame.

### Step 4. Examine calendar and stock stability once, without tuning

Reuse published annual and omission results wherever available. Fill only a missing candidate-versus-reference comparison; do not repeat the prior PF-screen random study under a new title.

Publish all years, earlier/later cohorts and all leave-one-entry-year-out diagnostics. Retain2024, then show what its omission changes. For stocks, show earlier/later PF, counts, netR, best-trade contribution, open/claim status and exposure years. Separate sector summaries from stock-specific inference.

Use the existing matched-control design only for the question it actually tests. The 199 random annual stock lists tested the PF selection layer; they did not establish that the entry setup beats random timing. Random group replicas are not additional market histories. A different placebo design requires its own declared null and a separate trial, not reinterpretation of the saved ranks.

Assess concentration without requiring every trend strategy to survive deletion of its best trade. A trend payoff may legitimately depend on a right tail. The problem is an unmeasured dependence or a rule selected because it captured an already-known episode.

**Output:** stability/concentration table and an explicit label: economically weak, promising but fragile, or sufficiently stable to justify unseen observation. “Promising” is not a validated stock list.

**Decision:** do not invent a 2024-like regime classifier merely to preserve its winners. Do not promote a named stock from1-4later trades. If evidence is sparse, label it inconclusive; do not lower the standard until names pass.

### Package 3 - Determine whether the opportunity is deployable

### Step 5. Use the existing shared-capital engine for one fixed comparison

For a candidate that remains worth studying, run candidate and comparator with the same account constraints:

- ₹1 lakh total model cash.
- ₹25,000 entry budget, no borrowing.
- At most four positions at that notional; costs and available cash can reduce actual occupancy.
- Existing5% stop / 10% target/normal exit handling.
- Both existing cost cases.
- Existing ASC and DESC symbol priority as declared sensitivity, not a contest from which to choose the better historical winner.

Confirm the shared adapter can express the exact frozen admission decisions and cost terms. Use a thin offline run only if already supported; do not substitute different economics. If an exact scenario cannot be represented, report that specific limitation rather than expanding product scope or pretending the run is equivalent.

Show actual account equity/return, drawdown, capital utilization, rejected signals, locked claims, open exposure, realized versus marked P&L and per-stock contributions. A visible marked price does not settle an unresolved economic claim. Compare candidate and reference under identical starting cash and funding constraints. State that shared execution currently has its own supported-path limitations.

**Output:** one deployability scorecard with stock-wise detail and both priority orders.

**Decision:** independently profitable stock accounts are not sufficient if cash competition or realistic execution removes the advantage. Do not solve a disappointing shared result by adding dynamic PF ranking or choosing a favorable priority retrospectively.

### Package 4 - Obtain genuinely new information

### Step 6. Prepare, but do not silently activate, a prospective protocol

If Steps 1-5 leave a plausible candidate, prepare a frozen future observation protocol using the existing engine and ordinary CSV records. No new website, alert service or broker connection is needed for the research design.

- Set the first observation session after the protocol and available-data snapshot are frozen. Bars already available or inspected at that time are not unseen just because a prior report ended earlier.
- Choose a fixed 12-calendar-month first assessment window. This is a review schedule, not a promise of adequate evidence or profitability.
- Log every qualifying opportunity, taken, skipped, risk-blocked or unavailable, with source timestamps before entry.
- Run candidate and comparator on the same newly arriving information. Keep sizing, exits and costs fixed; use the existing refresh process.
- Record the universe and sector mapping actually used at each decision. Do not replace it later with the current final membership.
- Track open and unresolved outcomes. Do not score pending trades as wins, losses or zero-return closed trades.
- Allow scheduled data/implementation checks during the window. Do not stop on a winning streak or retune because an early quarter lost.
- A material defect gets a dated correction and separately labeled version; no retroactive rewriting of the observation record.

The existing prospective-shadow reservation remains INACTIVE until execution is separately authorized. This planning request is not authorization to start it or trade live.

**Output:** a timestamped, immutable research contract and opportunity-log template. No software feature is required.

### Step 7. Evaluate the frozen future sample with adequate uncertainty

Separate three conclusions:

1. Does the setup have positive net economics?
2. Does the extra RS condition improve on the simpler reference?
3. Is there enough evidence to differentiate particular stocks?

Predeclare the primary future comparison and inferential method before observation starts. Use account-level daily equity changes for a complete shared-account comparison where valuation is economically supported, and stock-wise PF/counts/contributions as diagnostic outputs. Preserve gross/net separation and the comparison denominator.

A reasonable planned uncertainty approach is calendar-block analysis using the same contiguous date blocks for all stocks/books, with block construction and the one primary test fixed using only pre-observation information. It must account for overlapping positions and common market shocks. Where there are too few independent episodes or unsupported valuations, report an interval or result as unreliable/inconclusive rather than presenting a precise p-value. Do not use independent-trade resampling as if correlated stocks were separate market histories.

For a formal confirmatory claim, the protocol must specify its actual test, block rule, significance/interval criterion, handling of missing/open claims and any multiple-comparison adjustment before it starts. This document deliberately does not claim those choices have already been implemented or validated. If the current analysis tools cannot support the predeclared inference, retain descriptive status; do not invent statistical certainty to declare success.

The 12-month checkpoint may remain underpowered, especially for individual stocks. No fixed20-,50- or100-trade count guarantees an edge. More random resamples improve numerical precision conditional on observed data; they do not create new real opportunities or regimes.

**Output:** a frozen-window research report with a supported, rejected or inconclusive conclusion, never a forced winner.

### Package 5 - Decide and change only through a new experiment

### Step 8. Keep, observe, revise once, or retire

| Evidence | Research decision |
|---|---|
| Negative economics after credible costs, or benefit disappears under actual capital competition | Do not promote; retire this candidate or register one different hypothesis |
| Positive but dominated by one episode, unstable costs, small samples or unresolved valuation | Remain inconclusive; no confident stock-specific admission |
| Favorable unseen net behavior and comparator advantage, with interpretable uncertainty and operational fit | Candidate for a separately agreed bounded pilot; not automatic live deployment |
| Setup profitable but RS gate adds no reliable value | Do not attribute the profit to the extra gate; a simpler policy is a new explicitly registered decision, not a retroactive relabeling |
| One implementation error explains a mismatch | Correct/version the implementation and preserve both records; do not optimize unrelated strategy rules |

If revising, choose one identifiable problem and one hypothesis before another result is viewed. For example, an exit truncating a trend tail might motivate one separately declared exit comparison. This is an example for later consideration, not authorization to remove today's target. Do not simultaneously change entries, regimes, target, stop and stock selection.

Do not add an indicator, a machine-learning classifier, an options strategy, intraday work, a new data feed or another feature to compensate for an inconclusive delivery experiment.

**Output:** a dated decision memo and a retained trial register. Live capital and pilot limits require a separate decision based on verified available capital; this plan does not alter personal exposure.

## A stock-wise report that remains useful without inventing a stock-wise edge

Each row should contain symbol, setup/version, source coverage, opportunity count, closed count, exposure years, earlier/later PF, mean netR, net contribution, costs, open trades, claims, concentration and a plain evidence label.

Suggested labels describe evidence, not buy/sell advice:

- NO_OBSERVED_OPPORTUNITY / NO_CLOSED_EVIDENCE.
- SPARSE_STOCK_SAMPLE.
- HISTORICAL_PROFIT_ONLY.
- UNRESOLVED_ACCOUNT_OR_SOURCE_LIMIT.
- PROSPECTIVE_EVIDENCE_ACCUMULATING.
- SUPPORTED_OR_REJECTED_ONLY_IF_PREDECLARED_STOCK_TEST_IS_JUSTIFIED.

These are proposed report labels, not a request to build interface fields. Keep the existing results views and use offline tables where necessary. Do not display “high probability” from a favorable PF alone.

## What we should do immediately next

**Execute Step 1 only:** create the common-coverage evidence matrix from the existing four frozen setup books, showing incremental value, costs, year dependence, all-stock sample counts and unresolved limits. Then make one candidate decision. Do not rerun unchanged engines, start a parameter search, build a classifier or begin another general validation queue.

If the nonpositive-RS candidate survives, freeze its contract and continue Steps 3-5. If it does not, report that directly before proposing one alternative research hypothesis. The objective is an honest decision, not another succession of positive-looking backtests.

## Status and milestone accounting

This document creates a proposed eight-step sequence grouped into five research packages. None is claimed completed by creating the plan. It does not reopen any product or collection milestone.

The existing single prospective-shadow reservation is represented by Package 4, not counted as an additional independent project. It remains inactive. Product milestones remaining 0. Original collection milestones remaining 0/4 (0% by milestone count, not a statement that all historical data are clean). Research limitations and material source exceptions remain visible.

## References and provenance

- Practitioner synthesis: [Public-trader research report](</home/parikshith/Documents/Trading Mentorship/Public trader research 2026-12-29/Consistently profitable trading - research report.md>), especially sections 12-21. Public methods supply hypotheses, not audited proof that they cause profits.
- [Actual sector 200 setup and matched reference](../outputs/sector-index-sma200-v1/REPORT.md).
- [Actual positive RS filter](../outputs/sector-positive-rs-backtest-v1/REPORT.md).
- [Actual nonpositive RS filter](../outputs/sector-nonpositive-rs-backtest-v1/REPORT.md).
- [Earlier-only annual stock selection and full session report](../outputs/nonpositive-rs-walkforward-v1/FINAL_REPORT.md).
- [Stock-selection repeatability and matched random comparisons](../outputs/stock-selection-repeatability-v1/REPORT.md).
- [Existing shared-capital confirmation, including its limits](../outputs/research-confirmation-20261228/REPORT.md).

This plan preserves all frozen outputs and negative results. No code/config/engine changes or experimental runs were made to create it.
