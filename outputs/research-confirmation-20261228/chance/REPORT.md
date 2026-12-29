# Conditional chance diagnostics

500stocks ×5strategies ×2books =5,000 hypotheses;199,999 resamples each.2210nonempty rows have5+calendar years; other rows retainp=1.37rawp<=.05;0Holm family-wise passes and0BH exploratory passes. All adjusted values=1. No edge established, and no claim that an edge is impossible.

|Strategy|Book|Rows|Rawp<=.05|Eligible min20 / complete|Holm passes|
|---|---|---:|---:|---:|---:|
|BASELINE|SHADOW|500|10|89|0|
|BASELINE|SELECTED|500|0|1|0|
|MARKET|SHADOW|500|10|46|0|
|MARKET|SELECTED|500|0|0|0|
|SECTOR|SHADOW|500|8|39|0|
|SECTOR|SELECTED|500|0|0|0|
|BOTH|SHADOW|500|9|7|0|
|BOTH|SELECTED|500|0|0|0|
|RSI2|SHADOW|500|0|295|0|
|RSI2|SELECTED|500|0|7|0|

|RSI2 selected candidate|PF|Trades|Raw conditionalp|Holmp|
|---|---:|---:|---:|---:|
|AEGISLOG|1.047|24|0.388255|1.0|
|MUTHOOTFIN|1.263|44|0.1672|1.0|
|NEULANDLAB|1.153|32|0.461265|1.0|

Read METHOD.md for inference limitations. Current campaign only; not project-wide correction of all prior explored strategy work. Not freshOOS. Selection not re-estimated in bootstrap; source discontinuities, missing/partial years and multi-year dependence unresolved. Shared-capital results are a separate economic experiment.

Reproduce with the existing bundled numerical interpreter and PYTHONPATH=src scripts/run_research_chance.py --out NEW_OUTPUT; default systemPython deliberately remains unaffected.
