# Nonpositive sector RS: annual walk-forward

## Nonpositive sector RS walk-forward and final session report — 29 December 2026

Completed actual annual expanding-window selection and execution for 500 stocks, 2016–2026, with underlying nonpositive-RS setup unchanged. Select using CENTRAL shadow trades entered and exited strictly before each January 1, PF > 1, and no boundary claim known before cutoff. Lists are identical under both execution cases; positions exit by normal rules after deselection. No Nifty SMA200 gate, no optimized top-N or threshold search.

The inherited minimum20-trade screen admits no stock and produces no trades. An explicitly exploratory minimum5-trade screen was declared before this run: 175 selected stock-years, 49 unique names, 31 with later closed trades. Matched 2016–2026 reference: CENTRAL 915 closed/+0.120507 mean netR; HEAVY 916/+0.080026. Selected: CENTRAL 55/+0.295927R/₹19,284.39 closed net; HEAVY 57/+0.225487R/₹15,298.83. One CENTRAL GLAXO open entry, no selected claims. These independent stock accounts are not shared-capital portfolio returns.

Fourteen stocks closed-profitable under both cases; max later sample only4 CENTRAL/3 HEAVY, all fewer than5. Only5 remain positive after separately omitting each stock's best winner in both cases. Fixed-ledger omission of2024 entry cohort leaves HEAVY43 closed/−0.050757R/−₹1,907.52. Annual losses2022/2023 retained. No stock-specific reliable edge is established. Prior outcomes and RS signs were inspected; this is not pristine OOS. HEAVY changes both slippage and cash-release delay, not pure slippage. Current-universe/sector backcast, publication, identity/action/calendar/distribution/source and constant-current-fee historical scenario limits remain.

Ten selection fixtures, four robustness fixtures and ten existing fee/kernel regressions PASS. Independent audit reconciles11000 selection decisions,113 selected buy clocks,14796 baseline financial paths,2446 trade accounts,4974 fills,33000 stock/year rows,3000 robustness rows;5184 source pins preserved and all cash audits PASS. No independent second execution engine claimed.

Full report covers all11 research/diagnostic stages recorded today, preserving failures and both RS signs: outputs/nonpositive-rs-walkforward-v1/FINAL_REPORT.md and output/pdf/Final_Research_Report_2026-12-29.pdf. All500 stock findings,49 selected names,31 later closed names, annual selection and omissions published. Code/config/tests/report builder captured in input_capsule. No UI changes, live orders, feature expansion, commit or push.

Remaining: one existing prospective-shadow research milestone INACTIVE. Product0; original collection0/4 remaining (0% by milestone count, not cleanliness).

See the frozen config `config/research/sector_nonpositive_rs_walkforward_v1.json`, runner `scripts/run_nonpositive_rs_walkforward.py`, analyser `scripts/analyse_nonpositive_wf.py` and independent verifier `scripts/verify_nonpositive_wf.py`. Runner refuses to overwrite a manifest. Preserve the source pins and output identity for replay; use a new directory for any new run.
