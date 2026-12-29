# Historical NSE AE segment collection — 2 December 2026

Collected **2,162 historical quotes across 56 tracked stock links** from 240 already-preserved NSE archives for 15 January–31 December 1998. The dated exchange notice now explains the AE series: depository market-lot trading on rolling T+5 settlement. These observations are stored as **separate historical market-segment series**, with raw symbols and identity limitations preserved.

Warehouse total: **4,682,484 distinct series/date observations**, 4,786,117 source versions, 18,221 registered source payloads. There are 1,108 registered and 1,107 populated series. The ordinary NSE universe remains **500 priced stocks**; the additional 56 segment series do not become additional NIFTY 500 constituents.

## What was established

The official January 12, 1998 circular [NSE/CMTR/446](https://nsearchives.nseindia.in/content/circulars/cmtr0446.wri), original reference NSE/CMO/0002/98, defines AE market-lot trading under rolling T+5 settlement. It explicitly cancels the older October 21, 1997 account-period circular. Its native Microsoft Write original was hash-verified and rendered for inspection; SHA256 `05728c12089cb3822fd592c311a557d8a58956dd876badc882c36679806f0a2e`.

The source discusses facilities/effect from 14 January and a SEBI directive from 15 January. This collection starts 15 January, after both references, and is bounded to 31 December 1998. It makes no claim about the transition day or later AE regimes. The full historical amendment history is not certified.

Five native NSE notices were collected and preserved. They show why proposal and final-rule distinctions matter: a December 1997 feedback letter discussed future withdrawal of AE, while the final January circular retained the AE code with a changed settlement basis. The September/October 1997 commencement proposals and postponements were preserved as context, not converted into market holidays or extrapolated into 1998 prices.

## Collection scope

| Measure | Result |
|---|---:|
| Checksum-verified source archives scanned |240|
| Imported raw AE quotes |2,162|
| Distinct tracked parent links / new segment series |56|
| Exact current-symbol matches |1,634|
| Previously reviewed dated-alias matches |528|
| Ambiguous-parent / contradictory-current-ISIN rows admitted |0|
| Other AE rows held out without a supported parent mapping |1,422 across 64 raw symbols|
| Ordinary-stock gaps closed |0|

Series IDs use `NSE_SEGMENT:<parent>:AE`. Their asset class, scope, market segment, rolling settlement definition, source policy and identity-binding fingerprints are explicit. Raw archive OHLC, previous close, traded quantity and turnover were retained. No lot/share conversion or adjustment was applied, and no missing historical ISIN was filled with a current ISIN.

A current symbol match or a dated symbol-change link does not certify original-listing coverage or full economic/security continuity. That limitation remains in every row and series. The separate AE data was not spliced into the ordinary NSE price series, and no execution or backtest eligibility was changed.

## Previously excluded VSNL evidence

The batch contains 15 VSNL rows linked through the previously reviewed symbol register to TATACOMM. Seven coincide with the earlier other-series cases:

| Date | Raw series | Source close |
|---|---|---:|
|10 June 1998|AE|850|
|9 July 1998|AE|835|
|30 September 1998|AE|800|
|22 October 1998|AE|740|
|6 November 1998|AE|707|
|20 November 1998|AE|717|
|11 December 1998|AE|710|

The dated AE definition is now clarified for all seven; the quotes are retained in `NSE_SEGMENT:TATACOMM:AE`. They remain absent from the ordinary `NSE:TATACOMM` series. The three ELGIEQUIP W1/N2 cases remain unresolved; contemporary or unrelated warrant/bond examples were not used as proof of their 1997 meaning.

## Verification and limitations

All **302 project tests passed**, including raw-price preservation, alias date bounds, no invented ISIN, segment/date exclusion, parent ambiguity and ISIN-conflict quarantine, duplicate/date mismatch and native definition signature/hash checks.

The independent audit compared all 2,162 imported rows against raw archive locations, including 15,134 source numeric cells, dates, symbols, series and identity-match basis. All 56 CSV exports retain settlement/series qualifiers and source-policy fingerprints. Existing ordinary NSE coverage still has exactly 500 priced stocks. All 240 archive hashes and five native research-notice hashes passed.

One source anomaly remains explicit: `BANKINDIA`, 1 June 1998, has a published open of 0 with high 44, low 43.3 and close 43.75. The original values were preserved with `OHLC_RANGE_INCONSISTENCY`; the open was not repaired or substituted. The observation is collection evidence, not a certified executable bar.

All 4,783,955 prior observation versions retain fingerprint `de4c87b4811f233bc8b6ca673978a8c54de753aebe71cadf64982c97079f4511`. Full integrity checks passed 18,221 raw-source hashes, 4,786,117 observation-payload hashes, SQLite integrity and source references. Offline replay made zero HTTP requests and inserted zero duplicate records. Source reproduction and preservation do not certify historical market accuracy or economic continuity. No strategy or backtest ran; no live site/UI verification was performed.

## Remaining work and next batch

The ordinary-equity queue remains **34,746 stock/date gaps**, with 13 calendar evidence questions. The AE definition clarification does not silently close ordinary-market gaps. A new held-out queue preserves 1,422 raw quotes across 64 unmapped symbols, ordered by available rows. Some may be outside the current universe or require merger/security identity evidence; no successor was guessed. The leading cases include ICICI, L&T, IPCL and RELPETRO. L&T and GESHIPPING also appear in a dated exchange annexure and are candidates for a separate identity review, not automatically approved aliases.

Next: work through supported historical-symbol links in that queue, alongside the three remaining excluded-series cases. All seven tables in the previously completed 1962–1968 copper report remain processed; no copper table was reopened.

**One of four collection milestones remains open: 25% by milestone count.** Missing-data and remaining-effort percentages remain unquantified. Four research milestones remain deferred.

## Reproduction and artifacts

`src/backtests/historical_ae.py` provides the strictly bounded parser. Reproduce a frozen source batch with:

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_historical_ae.py --plan outputs/historical-series-review-20261202 --output outputs/historical-ae-new-replay
```

Use a fresh output directory; completed result/baseline artifacts must not be overwritten. The approved definition is `data/public_collection/series_evidence/nse_ae_1998.json`; identity bindings are frozen in the run directory. Existing ordinary-equity series eligibility was not widened globally.

`outputs/historical-series-review-20261202/` retains native notices, rendered inspection copies, notice decisions, raw archive/binding manifests, staged rows, held-out identity queue, raw anomaly evidence, all 56 exports, collection/source/preservation/storage/replay checks and the 302-test log. Updated VSNL evidence is saved separately at `data/public_collection/identity_evidence/vsnl_ae_1998_20261202.json`, preserving the earlier review.
