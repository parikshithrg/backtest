# Lean reproducible universe backtests

Offline, standard-library-only research infrastructure. No source fetching, broker connection or live orders. The calculation core uses the unchanged SMA20/50,5%stop,10%target,INR25000entrycap/INR100000cash model. All execution stress cases and source alternatives are reported.

## Run from the project directory

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/universe_backtest.py freeze \
  --output outputs/my-universe-trial \
  --trial-id MY_UNIVERSE_REPLAY_V1
python3 scripts/universe_backtest.py run \
  --plan outputs/my-universe-trial/plan.json \
  --output outputs/my-universe-trial/run \
  --workers 4
```

Run the identical second command again to reuse verified completed tasks. Interrupted runs recompute only missing tasks. Conflicting reuse of a trial ID, changed source/packet/code/evidence, and corrupt cached results fail visibly. Preserve previous trials; freeze a new plan and trial ID after a code or input version change. Errors are not cached as successful results. A previously complete immutable output remains a record of that run, not proof that later modified inputs are valid; check the latest command's exit status/attempt record.

The built-in manifest contains all500 frozen current constituents. Only the imported Reliance2007–2019 conditional admission executes currently;499 are listed with REVIEW reasons. Successful batch completion with exclusions does not mean500stocks were backtested.

## Pipeline

| Stage | Behavior |
|---|---|
| Freeze | Exact recipe, universe snapshot, input/evidence digests and transitive local code dependencies |
| Register | Immutable trial ID and plan under `data/research_trials/` before stock simulation |
| Qualify | Exact packet/symbol/window/admission binding; unsupported inputs refuse before signals |
| Compute once | Normalize raw units and derive exact forward features; O(n) SMA crossings |
| Fan out | At most4worker processes; isolated account per admitted stock |
| Reuse | Deterministic task identity, gzip shards and verified payload digests |
| Persist | Shared writes serialized under a lock; no overwritten final artifacts |
| Report | Compact results/metrics plus explicit excluded/error stock records |

A task key binds packet digest, admission, recipe, code and study scope. All branch/source paths remain inside that task. Shards are compressed with deterministic gzip timestamps. Cache-hit counters/worker counts are runtime diagnostics, separate from economic output identity. Pure simulation helpers are implementation primitives; the public CLI checks admission before reaching them.

## Outputs

- `plan.json`: frozen intent, recipe, complete universe and admission exclusions.
- `run/results.json`: compact per-symbol/path metrics and exclusion reasons.
- `run/metrics.csv`: deterministic data table, suitable for a front end.
- `run/tasks/<task-id>.json.gz`: detailed tradebooks, rejected orders and daily account paths.
- `run/attempts/`: immutable success/error attempt diagnostics. Failed attempts return nonzero CLI exit status; successful cached runs preserve economic results exactly.

Per-stock equity is **not a shared-capital portfolio**. Missing/admission-gated stocks have missing metrics, never zero P&L. Current constituents are a survivorship-biased historical sample, labeled in every result. No fresh OOS or statistically established edge is inferred by the runner.

## Normalize a stock once

Packet schema `NORMALIZED_RESEARCH_PACKET_V1` includes `kind`, `symbol`, exact `window`, `dataset_origin`, `price_basis: RAW_UNITS`, `cash_dividends: false`, literal `rows`, `events`, source-qualified `terms` and `low_variants`.

Each row has ISO `session`, native `source_sha256`, and `native_values` with open/high/low/close/wholepositivevolume. Events require kindBONUS/SPLIT, uniqueID, observed effective date and positive integer `multiplier`. Unsupported fractional claims/other economic events fail closed in v1. Native LOW must remain unmodified under `NATIVE: {}`; alternate LOW values are explicitly separate paths. Original helper cost/credit/sellability assumptions remain conditional. No date dropping or forward-filling is done.

## Add qualified stocks without changing the engine

Supply a reviewed catalog to `freeze --catalog config/research/reviewed_admissions.json`. Schema:

```json
{
  "schema": "REVIEWED_UNIVERSE_ADMISSIONS_V1",
  "entries": [
    {
      "symbol": "EXAMPLE",
      "packet_path": "path/to/normalized-packet.json",
      "packet_sha256": "64-character-sha256",
      "admission": {
        "kind": "AUDITED_PACKET_V1",
        "qualifications": ["Explicit bounded conditional research assumptions"],
        "reports": {
          "sources": {"path": "path/source-review.json", "sha256": "..."},
          "identity_actions": {"path": "path/unit-review.json", "sha256": "..."},
          "causal": {"path": "path/causal-review.json", "sha256": "..."},
          "execution": {"path": "path/execution-review.json", "sha256": "..."}
        }
      }
    }
  ]
}
```

Each of the four distinct review reports must contain `state: PASS`, its exact `role`, `decision: CONDITIONAL_RESEARCH_ONLY`, `packet_sha256`, `recipe_sha256`, exact `symbol/window`, and nonempty `input_pins` binding the supporting evidence files. The recipe digest is printed by `freeze`. The runtime checks exact bindings and file integrity; it does not independently prove the truth/completeness of supplied review attestations. Do not manufacture PASS reports to bypass missing evidence. Shared source verification can be reused through pinned inputs; stock-specific exceptions remain explicit.

Synthetic runs use `SYNTHETIC_IMPLEMENTATION_CHECK` admission, `kind: synthetic`, and TEST:symbol namespace; they cannot authorize historical symbols. There is no `--force` or skip-admission switch.

## Verification and limitations

See [deployment verification](../outputs/universe-system-20261221/system_verification.json), [test log](../outputs/universe-system-20261221/full_tests.log) and [the research roadmap](EDGE_RESEARCH_ROADMAP_20261221.md). The500job synthetic scale check uses70bar known-answer fixtures; it measures scheduler/cache correctness, not500actualfullhistories or statistical performance. Actual new-core Reliance paths must equal the sealed old12paths in their entirety.

Operational source qualification and a genuinely unseen multi-stock portfolio study are subsequent work packages. This release supplies one reusable engine and batch workflow; it does not claim those research results already exist.
