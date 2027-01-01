# Sector-index SMA200 delivery experiment

The user replaced the Nifty 50 SMA200 market gate with the stock's mapped sector index above its own SMA200. The experiment has actually run on all 500 stored stock packets. It is not a post-filter of earlier trades.

Policy: `config/research/sector_index_sma200_v1.json`. Results: `outputs/sector-index-sma200-v1/REPORT.md` and `stock_findings.csv`.

At the prior completed stock close, require a fresh stock SMA20/50 bullish crossover, the exact-date sector-index close above its 200 observed-close average, and the stock's 20-sector-observation endpoint return above that sector's return. Both stock endpoints must be within the same source episode. No Nifty gate, return comparison or calendar is used in admission. Sector SMA200 slope is reported, not required. No missing date or unsupported industry falls back to a peer proxy or Nifty.

The matched control has the same stock leadership and known sector/stock endpoint coverage but omits the sector-above-SMA200 condition. Both books run CENTRAL and HEAVY through the unchanged verified fee kernel, retaining alternate-low cases, cash audits, pending claims and terminal positions. ₹25,000 per entry, ₹100,000 independent episode cash, 5% stop, 10% target and bearish-cross exit are unchanged. No new sector-change exit, time exit or PF shortlist.

## Sources and coverage

Canonical sector prices come from NSE's public historical index archive and recent all-index daily close archives. The [official sector-index catalogue](https://www.niftyindices.com/indices/equity/sectoral-indices) identifies the current indices. Raw responses and manifests are under `data/sector_index_sma200_v1`. Source-consistent legacy CNX names are normalized explicitly. Different closes for the same index/date would block affected SMA windows; none remain in this NSE snapshot.

The initial public-only Workspace index snapshot is retained as rejected comparison evidence. Its 3,111 conflicting overlaps are not spliced into the calculation. There is no runtime dependency on Workspace or PG Terminal, and no credentials, private trades or portfolio rows were copied.

Seventeen sector indices have 55,765 retained dates. Twelve have at least 200 observations, mapping to 345 stocks. Five have only 28 locally obtained official observations and map to 135 stocks. Twenty stocks in Services, Textiles and Diversified remain unmapped. All 500 rows remain, including three original asset-scope exclusions. Different starts, recent launches, backcast histories, current broad-industry mapping and actual historical publication availability remain explicit limitations; mapping is not historical constituent membership. Cement is a broad Construction Materials exposure benchmark, and Financial Services is the broad industry benchmark, not a stock-specific banking/insurance reconstruction.

## Verification and replay

Nine sector-gate fixtures and ten verified-fee/kernel regression tests pass. Independent Fraction arithmetic checks all 55,765 sector dates and 16,555 fresh crossovers/admission decisions; 16,017 all-path trade accounts, 32,580 fills, 16,563 buy clocks and all 54,000 stock/year rows reconcile. Every per-path cash audit passes. The 3,509 manifest pins remain unchanged.

The engine runner is `scripts/run_sector_index_study.py`, report builder `scripts/report_sector_index_study.py`, and independent verifier `scripts/verify_sector_index_study.py`. The runner deliberately refuses to overwrite an existing manifest. A replay needs a fresh output directory with copied frozen `sector_inputs.json` and `preservation_pins.json`, then `backtests.sector_index_study.run(project_root, fresh_output_path)`. Frozen inputs, code and hashes are in the release's `input_capsule`; original absolute source paths are retained in the manifest.

There is no parameter search or fresh holdout. Historical current-fee scenarios, independent episode cash, uncertain stock adjustment/action/identity/calendar coverage and omitted distributions remain. Closed PF is not a complete result for an account with claims or open positions. No live orders or prospective observation are active.
