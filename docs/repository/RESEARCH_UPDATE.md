# Research publication update

This commit publishes accumulated research source, configurations, tests, documentation and the top-level reports/results of 24 releases since the initial GitHub snapshot. It includes the corrected broker-guided funding study, all stock/year/cost/priority results, multi-year stock comparisons, the RELIANCE raw-price explorations and the 44-slide presentation authoring materials.

The publication preserves all historical successes, failures, small-sample flags, ordinary open positions and unresolved economic/source limitations. It creates no new strategy run, market-data alteration, stock admission, website feature or live/paper order.

The index covers 561 research files (about 1.06 GB in their original representation). Direct exports plus 41 lossless compressed copies occupy about 369 MB before Git compression. Original local artifacts retain their bytes and hashes. Use the restore helper in docs/REPOSITORY_GUIDE.md to expand larger derived exports after cloning. Full market-data warehouses, raw broker/vendor responses, original execution shards, input archives, databases, caches and credentials remain outside Git.

## Validation

All 145 isolated test modules passed: 1,270 tests, four optional skips. Single-process discovery retains one known order-dependent Decimal string assertion. The repository guide records the precise cause and isolated command. Frozen historical fixtures and economic code remain unchanged.

Every compressed copy round-trips to its original SHA-256. A separate synthetic check verifies fresh extraction, idempotence and refusal to overwrite divergent evidence. No tests or result values were changed merely to make publication appear clean.

Publication inventory: research_update_index.json. Validation summary: research_update_checks.json. The source-data restoration and original research execution requirements remain separate from expanding result exports.
