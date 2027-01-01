# Common-coverage evidence matrix

This is a read-only consolidation of existing research outcomes, authorized as Step 1 of the edge-research plan. No economic execution was rerun.

Source books are LEADER_REFERENCE and SECTOR200_LEADER from outputs/sector-index-sma200-v1, POSITIVE_RS from outputs/sector-positive-rs-backtest-v1, and NONPOSITIVE_RS from outputs/sector-nonpositive-rs-backtest-v1. All use the same stock dataset, episode windows and execution configuration. LEADER_REFERENCE retains stock leadership and known sector endpoints; it is not pure crossover.

The common domain is 9,947 known crossover opportunities, 4,195 stock-year slots and 329 names. The dense matrix retains all 500 names and all 27 years. Unknown coverage is blank rather than a zero result. Covered no-trade slots remain in the denominator. Saved financial paths and trades are preserved, not trimmed to imply a fresh execution. Opportunity-normalized closed net R is descriptive, not portfolio return or annual capital exposure. The all-stock matrix includes individual PF, counts, net P&L, samples, coverage, open entries and claims under both costs.

CENTRAL uses 0.10% slippage and 5-observation cash release; HEAVY uses 0.25% and 10 observations. This is joint execution stress. Current verified fees applied historically are a scenario. Full-known-claim-free historical stock groups are retrospective descriptions and cannot be used as old causal entry permissions.

Recommendation: further study NONPOSITIVE_RS without a historical-PF screen, retaining SECTOR200_LEADER as comparator. Full-history economics are stronger, but 2025–2026 HEAVY closed P&L is negative and individual samples are insufficient. No validated edge or fresh OOS is established. Preserve all failed comparisons.

Reproduce the analysis from the project root:

```bash
python3 scripts/consolidate_common_coverage.py
python3 scripts/verify_common_coverage_evidence.py
python3 scripts/report_common_coverage_evidence.py
PYTHONPATH=src python3 -m unittest discover -s tests -p test_common_coverage_evidence.py
```

Original run design, sources, code snapshot, tests, audit, failure logs and hashes are in outputs/common-coverage-evidence-v1. Review REPORT.md for detailed stock-wise and annual findings. Seven proposed research steps remain; do not execute Step 2 without the user's continuation. Product 0; collection 0/4 (0% by milestone count). Prospective observation remains inactive.
