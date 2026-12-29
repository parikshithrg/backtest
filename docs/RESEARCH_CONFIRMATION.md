# Fixed-rule research confirmation

This campaign compares all five frozen daily strategies across all500stocks, not only previously profitable names. Main report: outputs/research-confirmation-20261228/REPORT.md. Source study manifests remain immutable; old economic modules and historical reports are preserved.

## What ran

- Chance diagnostic: 500stocks × five strategies × SHADOW/SELECTED =5000 hypotheses. Fixed199999seeded, centered calendar-year net-R block resamples. Untested rows remain p=1 in the denominator. Holm family-wise adjustment and exploratory BH; no selection refit or new price-path simulation.
- Execution-cost stress: actual CENTRAL and HEAVY resimulation of every arm/book/path. Original CENTRAL annual admissions remain locked in both scenarios. HEAVY jointly changes slippage/reserve/costs/cash-release delay; it is not fee-only sensitivity. Every CENTRAL result reproduces the prior record.
- Shared account:20actual runs,fivearms×CENTRAL/HEAVY×symbolascending/reversepriority. INR100000totalcash,INR25000entry,4economicpositions,no borrowing,5%stop/10%target. Same annual earlier-only admission; no episode cash resets. Unsupported held boundaries lock the capital and slot. NATIVE LOW shared path only; independent cost paths retain alternate LOW.

## Reproduce

Outputs preserve manifests before outcomes and first operational startup/dependency failures. The accepted outputs must not be overwritten. Runner paths are fixed to this release; use new output folders for new attempts, never replace old results. Frozen data/code hashes must match for replay.

System Python3.14 runs the default implementation suite. The optional chance calculation uses the bundled numerical interpreter with NumPy; the product/queue does not gain a mandatory dependency. Numeric version and exact executed code are recorded in chance/scope_and_code.json. The four numerical tests skipped by systemPython are executed separately on that interpreter.

Commands from project root:

```
PYTHONPATH=src python3 scripts/run_research_costs.py
PYTHONPATH=src python3 scripts/run_research_shared.py
PYTHONPATH=src python3 scripts/verify_research_shared.py
PYTHONPATH=src /home/parikshith/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python scripts/run_research_chance.py
PYTHONPATH=src python3 scripts/verify_research_confirmation.py
PYTHONPATH=src:tests python3 -m unittest discover -s tests
PYTHONPATH=src:tests /home/parikshith/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python -m unittest test_research_chance
python3 scripts/report_research_confirmation.py
/home/parikshith/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python scripts/create_research_onepager.py
python3 scripts/publish_research_confirmation.py
```

The run scripts refuse existing manifests or use their recorded frozen task policies; do not interpret the illustrative commands as an instruction to rerun/overwrite completed releases.

## Interpretation

No calibrated post-selection statistical edge is established. Centered annual-block tests condition on saved closed trades; they do not reselect each bootstrap, simulate the full price/signal/execution process, certify calendar continuity or account for every older explored project hypothesis. Current-campaign multiplicity adjustment is not project-wide correction. Thirty chance rows include wholly unsupported calendar years; partial/intrayear gaps remain uncertain.

Stock-wise closed PF is shown with sample counts and claims; no pooledPF is used for stock selection. Current-universe survivorship, retrospective industry/provider adjustments, raw NSE execution, source identity/action/calendar uncertainty, dividends excluded and historical execution/cash clocks remain flagged. Independent resets differ from genuine shared cash. Locked marks are accounting references, not realizable values or loss bounds. No final winner is retrospectively deployed.

One research milestone remains: prospective shadow observation, inactive. Freeze the paper-observation protocol, untouched future data and failure rules before activation; an unprofitable historical rule is not promoted by finishing this milestone. Product0remaining;collection0/4remaining(0%bycount),not data-cleanliness. No live orders.
