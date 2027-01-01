# Actual positive sector-RS entry-filter backtest

User authorized adding positive sector-relative-strength versus Nifty as an actual entry condition, keeping all other rules fixed. This is an execution rerun, not a post-filtered ledger.

Policy: `config/research/sector_positive_rs_v1.json`. Release: `outputs/sector-positive-rs-backtest-v1/REPORT.md`.

## Fixed condition and comparator

At the saved source session strictly before entry:

`(sector_end / sector_start) / (Nifty_end / Nifty_start) > 1`.

The endpoints are the existing20sector observations used for stock-versus-sector leadership. Equality is rejected. Missing/conflicted exact endpoints block only the RS-filtered book; the comparator remains unchanged. No as-of fill, annual return or entry-day close is used. This is not a Nifty SMA200 gate.

REFERENCE reproduces the frozen sector-index SMA200 setup without RS. SETUP adds the positive RS gate. Fresh stock SMA20/50 crossover, sector close>SMA200, stock20return>sector20return, next observed open, ₹25,000entry, ₹100,000independent episode cash,5%stop,10%target,bearish-cross exit,STOP_FIRST,capacity/gap constraints and fees are unchanged. Sector-SMA200slope remains descriptive only. The code asserts that the complete runtime config equals the prior study.

Both books actually run CENTRAL0.1%slippage/5-observation cash release and HEAVY0.25%/10with verified current fees. Current fees applied historically are not actual historical contract-note reconstruction.

## Outcomes

The unfiltered baseline reproduces exactly:3154CENTRALclosed/+0.0314165mean netR and3134HEAVY/−0.0009694R. Actual RS-filtered executions have1996CENTRALclosed/−0.0116558R and1974HEAVY/−0.0415844R,with7open positions in each and72/73known boundary claims. The filtered result does not establish a benefit.

All3970filtered native closed records and accepted-entry identities match the prior positive-RS diagnostic subset economically. This was independently checked after a true resimulation; the result was not assumed or forced. A known-answer execution fixture separately shows that skipping an earlier position can expose a later entry that a post-filter would miss.

All500stocks remain in output;296have CENTRALfiltered closed trades. Ninety-nine have positive closed P&L in both filtered cases without known filtered-account boundary claims;none of those99has an open filtered position. Only12have at least10closed trades in both cases;none has20in both. Across all stocks,maximum filtered counts are20in each case. No count threshold is a significance test or an admission policy.

The annual and sector tables retain losses and zero-trade groups. Original135short-index-history,20unmapped and3asset-scope exclusions remain. Current-sector exposure/backcasts,publication availability,stock adjustment/identity/action/calendar uncertainty,omitted distributions,correlated entries and independent episode cash remain flagged.

## Verification and replay

Eight filter/source-clock/execution fixtures and ten existing fee/kernel tests pass. Independent checks cover16555admissions,6324all-path baseline trade records,14796exact baseline episode financial paths,10314all-path trade accounts,21027fills,4149filtered buy clocks,54000stock/year rows and1944sector/year rows. All4087manifest pins and original economic code remain unchanged;all per-path cash audits pass. No second independent execution engine is claimed.

`src/backtests/sector_positive_rs_study.py` is a research adapter over the preserved verified kernel. CLI:`scripts/run_sector_positive_rs.py`; report:`scripts/report_sector_positive_rs.py`; verifier:`scripts/verify_sector_positive_rs.py`. The runner refuses to overwrite an existing manifest. A replay needs a new output directory containing the frozen analysis_plan.json and preservation_pins.json,then call `backtests.sector_positive_rs_study.run(project_root,fresh_output_path)` with original source paths intact. Code/config/test snapshots and hashes are in input_capsule.

This hypothesis was chosen after inspecting the same history. There is no pristine holdout,calibrated probability,multiplicity-certified edge,automatic opposite-RS policy or live/paper deployment. One prospective-shadow research milestone remains inactive;product0remaining;originalcollection0/4remaining by milestone count,not historical-data cleanliness.
