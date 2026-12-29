# Unified backtest backend: product milestone1 complete

The common Python service/CLI supports one explicit SMA experiment per request, independent/shared capital, configurable dates/MA periods/cash/budget/brackets/regime/costs/branches and stock-wise results. Inputs/code/configuration are version-bound; complete-result caching verifies saved artifacts. Existing research evidence remains intact.

Actual validation:500labels processed,497COMPLETE/3UNSUPPORTED_ASSET_SCOPE;2991stockresultrows. Independent review matchedall2988comparable stock/path rows and14940arithmeticchecks against earlierresearch. CustomTCS andsharedreplays match187987.90and73138.75respectively. Sameuniverse requestwithworkers1afterworkers4usedtheexistingrunID/cache.926tests passed.

The current dataset is frozen through2026-11-30; index ends2026-11-20. No automatic refresh, new strategy, profitable-edge finding, site-results integration or durable background queue is claimed. Sharedscenarioevaluationcurrentlyserial; independentstockbatchessupport1–4workers.

Usage: docs/UNIFIED_BACKTEST_BACKEND.md. Actual run records and independent audit JSON are saved alongside this report. Complete detailed results live under outputs/product-backtests/<run_id>/.

Fourproductmilestonesremain: data-refreshintegration; durablebackgroundjobs; resultswebsite; releaseverification. Oneprospectiveresearchmilestoneremainsseparately, inactive. Scopedcollection0/4remaining(0%bycount), not historicalcompleteness.
