# Actual nonpositive sector-RS entry-filter backtest

The user authorized the opposite RS condition as an actual engine rerun,keeping all other sector-study rules fixed. Policy:`config/research/sector_nonpositive_rs_v1.json`;release:`outputs/sector-nonpositive-rs-backtest-v1/REPORT.md`.

At the saved pre-entry close,require `(sector_end/sector_start)/(Nifty_end/Nifty_start) <= 1`. The endpoints are the same existing20sector observations used for stock-versus-sector leadership. Exact equality is admitted;unknown/conflicted/missing endpoints are rejected,not treated as nonpositive. No NiftySMA200gate or year-end information is introduced.

The fresh stock SMA20/50cross,sector close>SMA200,stock20return>sector20return,exact same-episode endpoints,next observed open,₹25,000entry,₹100,000independent episode cash,5%stop,10%target,bearish-cross exit,STOP_FIRST,capacity/open-gap constraints,current verified fees and original cash-release assumptions are unchanged. REFERENCEactually replays the old sector200setup without either RS sign filter. SETUPactually simulates the nonpositive condition.

## Results

Filtered CENTRAL:1158closed,mean net+0.1056585R,10open positions and30known boundary claims. HEAVY:1160closed,+0.0681461R,10open and31claims. Baseline replay remains3154/+0.0314165R and3134/−0.0009694R. The previously run positive filter remains1996/−0.0116558R and1974/−0.0415844R. All three already-viewed alternatives are published in comparison_across_filters.csv;the favorable latest sign is not presented as a newly discovered untouched-holdout result.

All2318actual filtered native closed records and accepted entries match the earlier nonpositive diagnostic subset economically. Equality is checked after resimulation,not assumed as a replacement for it. Source configurations and baseline financial paths match exactly.

Auto,Financial Services,IT,Oil&Gas,Media andChemicals have positive closed rupee P&L under both cases. Chemicals has only10sector trades andMedia7HEAVYtrades;correlated stocks/entry dates further limit interpretation. FMCG,Healthcare,Metal andConsumerDurables lose their small CENTRALrupee profits under HEAVY. Realty is negative in both. These are independent-account closed sums,not shared-capital returns or pooledPF.

2022and2025remain negative overall. Partial2026is positive but retains10open positions in each scenario. Stock evidence is particularly sparse:276stocks have CENTRALfiltered closed trades;121are closed-profitable in both cases without known filtered claims,but4of those retain open positions. Only2have at least10closed trades in both cases;none has20. Across all stocks,the maximum is13closed trades per case. The records are descriptive research findings,not a validated watchlist.

## Coverage and verification

All500stocks,27entryyears,54000stock/year rows and1944sector/year rows are retained,with compact13500stock/year and486sector/year paired tables. Original135short-index-history,20unmapped and3asset-scope exclusions remain visible. Current-industry mapping,backcast/publication availability,stock provider adjustment/identity/action/calendar,omitted distributions and independent episode cash assumptions remain.

Nine focused sign/equality/unknown/source-clock tests and ten verified-fee/kernel regressions pass. Independent checks cover16555gates,6324baseline trade records,14796exact baseline financial paths,8658all-path trade accounts,17637fills,2415filtered buy clocks and exact entry-year allocation of closed/open/claim outcomes. All4626manifest pins remain unchanged;all per-path cash audits pass. No independent second execution engine is claimed.

The research adapter is src/backtests/sector_nonpositive_rs_study.py;CLI:scripts/run_sector_nonpositive_rs.py;report:scripts/report_sector_nonpositive_rs.py;verifier:scripts/verify_sector_nonpositive_rs.py. The runner refuses to overwrite a manifest. A replay needs a new output directory with the frozen analysis_plan.json and preservation_pins.json,then call backtests.sector_nonpositive_rs_study.run with original source paths. Code/config/test hashes are retained in input_capsule.

HEAVYstill combines0.25%slippage/10-observation cash release versus CENTRAL0.1%/5. Current published fees applied historically are not actual historical fee reconstruction. This was tested after inspecting the same historical RS partitions;there is no pristineOOS,calibrated probability,multiplicity-certified edge or automatically activated live/paper policy. One prospective-shadow milestone remains inactive;product0remaining;originalcollection0/4remaining by milestone count,not data cleanliness.
