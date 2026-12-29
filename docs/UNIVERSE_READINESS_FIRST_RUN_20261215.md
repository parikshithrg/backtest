# Scoped freeze and first parallel universe audit — 15 December 2026

The user approved ending open-ended archival collection as the critical path. The available-source collection is now **complete within an explicitly accepted scope**, with unresolved issues preserved. This is not a claim of complete inception history. The data-readiness milestone is active; strategies and execution remain gated.

| Actual result | Count |
|---|---:|
| Ordinary NSE stocks audited in one run | 500 |
| Stock/date/source records checked, working scope | 1,995,203 |
| Records passing the numerical structural checks | 1,995,170 |
| Invalid OHLCV dates excluded from candidates | 33 across 9 stocks |
| Source/version integrity checks | 500 PASS; no price-version conflicts |
| Overall audit state | 491 REVIEW; 9 BLOCKED |
| Execution-verified study windows released | 0 |
| Shared native files verified | 6,823 |
| Native evidence references flagged in this snapshot | 2 |
| Cached replay | 500/500 hits; identical stock results |
| Tests | 410 passed |

The four local process workers completed stock checks in **19.222 seconds**, excluding snapshot creation and shared verification. Replay processing took 7.156 seconds, also excluding the repeated frozen-input verification. No network requests, price repairs, adjustments, cross-exchange splices or strategies ran.

## Frozen scope

The immutable SQLite backup preserves all source versions and metadata. This audit selects the 500 populated ordinary NSE equities from 1 January 2000 onward, or their later first observed row, through actual observed cutoff **2026-11-30**. Current-constituent selection does not imply historical index membership or remove survivorship limitations. Alternate BSE marker rows, legacy securities and macro series remain preserved but are outside this ordinary-equity audit.

SQLite's backup API ran under the collector lock, including committed WAL data. Native source bytes and 68 evidence/registry files were copied independently, hash-checked and pinned. Every worker reads the frozen database; no moving live input is used. Snapshot ID:

`962475cdd2ebcbb1a2ff9c914783f0677dd921d1478f60e103d77b7fcdf277e7`

The evidence inventory's builder `inventory_id` identifies its original inventory before coordinator dependency augmentation. The snapshot manifest's `evidence_inventory_hash` binds the exact augmented bytes actually audited. The two native references flagged in this initial snapshot were subsequently located by the expanded resolver; they were not silently promoted into this frozen proof. A later snapshot can add those bytes. They are evidence-dependency limitations, not corrupted quote archives.

All 4,780 active stock/date cases, 14,165 qualified availability explanations, 113 marker-publication groups, two ordinary cross-exchange conflicts, the active 27 November 2008 calendar question and older identity/macro limitations remain documented. They were not resolved merely to finish collection. The full 18,945-case ledger and older raw archives remain intact.

## What the audit establishes

Every selected quote was checked for exact stored-payload integrity, native-source dependency status, conflicting versions, finite positive OHLC, valid price ranges, integer nonnegative volume and stored close consistency. Equivalent versions have a deterministic declared selection rule; conflicting dates cannot be selected favourably. No source/version conflicts were found in this universe snapshot.

Observed candidate segments break at invalid dates, known unresolved/explained availability dates, unresolved calendar dates, raw identity/series/basis transitions and large-return review boundaries. These are **structural observed-row candidates**, not certified complete trading calendars, adjusted returns or execution inputs. There is no automatic 252-session cap.

| Candidate length, measured in observed rows | Stocks with at least one such segment |
|---|---:|
| At least 252 | 488 |
| At least 756 | 430 |
| At least 1,260 | 373 |
| At least 2,520 | 168 |

These thresholds summarize coverage only; they are not study admission, certified years or strategy-selected parameters. Raw identity evidence is incomplete for many early rows. Evidence presence is not proof of complete corporate-action coverage. All 500 stocks therefore remain REVIEW for dated identity, calendar completeness and corporate-action/adjustment capability. Verified-window release is not yet implemented; every result explicitly retains that blocker. A stock with a blocked date can still have other useful candidate segments.

## Priorities produced by the audit

The 33 invalid dates occur in ADANIENT, HEROMOTOCO, HINDUNILVR, INFY, JINDALSAW, TATACOMM, TATASTEEL, TMPV and ZEEL. They remain in the raw store and are excluded from candidate segments. No entire stock is erased. Independent verification matched all 33 anomalous dates to native archives; they are published source values, not invented repairs.

The next critical work is bulk **corporate-action and quoted-unit coverage**, followed by shared dated identity and expected-session rules. Apply these across the universe and intersect their evidence to release specific windows. Small archival cases remain a separate backlog; they no longer prevent all other stocks from being assessed. The machine-readable queue is `priority_repairs.json`.

## Verification and caching

All 410 tests passed, including adverse-case payload/source corruption, native-byte freezing, conflict exclusion, unknown evidence, boundaries and relevant-only cache invalidation. A separate three-stock end-to-end fixture verified real parallel dispatch, exact replay and invalidation after a frozen source was corrupted; it is implementation evidence only.

Independent result accounting checked the 500-stock bijection, all 1,995,203 records, state totals, 33 anomalous native rows and eleven outcome-independent first-row samples: 220 native numerical fields in total. Full cached replay reproduced all 500 stock results exactly. Sources, evidence, progress, membership and database hashes are rechecked outside the per-stock workers. Cache keys bind actual payload bytes, metadata, relevant quote/evidence dependencies, policy, contexts and audit code. Source failures invalidate dependent cached results; unknown evidence cannot become PASS by default.

The first launch encountered Python3.14's sandbox-restricted forkserver socket. Explicit Linux fork workers resolved it; the completed run and fixture used the actual parallel executor. No data or audit result was accepted from the failed launch.

## Outputs and next milestone

- `outputs/universe-readiness-20261215/stock_readiness.csv`: compact 500-stock results and longest candidate segment.
- `audit/results.json`, `audit/findings.json`, `audit/summary.json`: complete first-run results.
- `snapshot/`: frozen database, source copies, metadata, evidence and manifests.
- `cached_replay/`, `result_verification.json`, `tests.log`, `independent_review/fixture_validation.json`: reproducibility and verification.
- `collection_scope_acceptance.json`: user-authorized scoped completion and retained exceptions.

Replay without collection or download:

```sh
python3 scripts/run_universe_readiness.py --output outputs/universe-readiness-20261215 --reuse-snapshot --workers 4
```

The saved first run and replay are immutable. Use a new result name or output directory for additional retained runs; the API `audit_existing(...,result_name=...)` supports this. Rebuild only affected stock results when their actual dependencies change.

**Collection milestones remaining: 0 of 4 (0% by milestone count, not missing-data percentage). Research milestones remaining: 4 — data readiness/admission active, followed by fixed baseline, walk-forward/leakage validation and robustness/reporting.** This first universe pass does not complete verified-window release or authorize a backtest.
