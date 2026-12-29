# Public-data collection

Current priority, 25 November 2026: collect and store publicly available histories. Strategy design, engine development, optimisation and backtest studies are deferred. Existing engine code is unchanged by this work.

Latest follow-up: [separate BSE histories](BSE_HISTORY_COLLECTION.md) add 83,702 observations across 11 stocks. Current totals are 2,305,897 distinct series/date observations, 2,307,857 source versions and 8,515 warehouse source payloads. All 208 tests and independent raw/storage checks passed. BSE data is not substituted for NSE gaps; 270 BSE conflicting-date groups and 32 zero-byte windows remain review evidence.

Latest expansion: [another 25 BSE histories](BSE_EXPANSION_COLLECTION.md) added 184,534 observations. Current totals are **2,490,431 distinct observations**, **2,492,391 source versions** and **9,326 warehouse source payloads**. Separate BSE coverage now spans 36 stocks. Raw/storage verification, existing-data preservation and all 210 tests passed. Earlier figures describe their individual collection snapshots.

Latest batch: [25 further BSE histories](BSE_EXPANSION_BATCH3.md) add 194,195 observations. Current totals: **2,684,626 distinct observations**, **2,686,586 source versions**, **10,166 warehouse raw payloads**, with **61 separate BSE histories**. All prior observation versions are preserved; raw/source/storage checks and 213 tests passed. Earlier batch figures below remain historical snapshots.

26 November update: [BSE batch 4](BSE_EXPANSION_BATCH4.md) adds 187,384 observations across 25 stocks, bringing separate BSE coverage to **86 stocks / 649,815 observations**. Current warehouse totals are **2,872,010 distinct observations**, **2,873,970 source versions** and **10,968 raw source payloads**. All raw/source/storage and preservation checks passed; 216 tests pass. The queued historical cutoff remains 24 November 2026. Earlier batch figures remain historical snapshots.

Latest update — [BSE batch 5](BSE_EXPANSION_BATCH5.md): 25 more histories / 194,385 observations. Current warehouse totals: **3,066,395 distinct observations**, **3,068,355 source versions**, **11,784 raw payloads**. Separate BSE coverage spans **111 stocks / 844,200 observations**. All raw/source/storage and preservation checks passed; 222 tests pass. Earlier figures remain individual snapshots.

Latest batch 6: [BSE batch 6](BSE_EXPANSION_BATCH6.md) added 174,725 observations across 25 stocks. Separate BSE coverage now totals 1,018,925 observations across 136 stocks; the warehouse holds 3,241,120 distinct observations. Raw/source/storage and prior-data preservation checks passed; 410 conflicting-date groups and 153 empty windows remain review evidence. One historical-code sample was corroborated using a retained BSE-issued notice. No implementation changes or strategy work. 359 exact-mapped BSE histories remain pending. Earlier totals describe earlier snapshots.

Latest batch 7: [BSE batch 7](BSE_EXPANSION_BATCH7.md) added 165,348 observations across 25 stocks. Separate BSE coverage totals 1,184,273 observations across 161 stocks; the warehouse holds 3,406,468 distinct observations. Raw/source/storage and previous-data preservation audits passed. 285 conflicting-date groups and 195 empty windows remain review evidence. 334 mapped histories remain pending. No implementation or strategy changes.

Latest batch 8: [BSE batch 8](BSE_EXPANSION_BATCH8.md) added 149,037 observations across 25 stocks. Separate BSE coverage totals 1,333,310 observations across 186 stocks; the warehouse holds 3,555,505 distinct observations. Raw/source/storage and previous-data preservation audits passed. 328 conflicting-date groups and 260 empty windows remain review evidence. 310 mapped histories remain pending. AAVAS 2013 remains an unresolved source window after one recovery attempt. No implementation or strategy changes.

Latest batch 9: [BSE batch 9](BSE_EXPANSION_BATCH9.md) added 50,467 observations across 24 new stocks, alongside resumed AAVAS. BSE coverage totals 1,383,777 observations across 210 priced stocks; the warehouse holds 3,605,972 distinct observations. Current raw/source/storage and preservation checks passed. 285 mapped histories retain pending windows: 42.4% of mapped download histories are fully processed, with since-inception certification still open. Unresolved request windows in this batch: 0. No implementation or strategy work.

Latest batch 10: [BSE batch 10](BSE_EXPANSION_BATCH10.md) added 86,824 observations across 25 new stocks. BSE coverage totals 1,470,601 observations across 235 priced stocks; the warehouse holds 3,692,796 distinct observations. Current raw/source/storage and preservation checks passed. 260 mapped histories retain pending windows: 47.5% of mapped download histories are fully processed, with since-inception certification still open. Unresolved request windows in this batch: 0. No implementation or strategy work.

Latest batch 11: [BSE batch 11](BSE_EXPANSION_BATCH11.md) added 87,747 observations across 25 new stocks. BSE coverage totals 1,558,348 observations across 260 priced stocks; the warehouse holds 3,780,543 distinct observations. Current raw/source/storage and preservation checks passed. 236 mapped histories retain pending windows: 52.3% of mapped download histories are fully processed, with since-inception certification still open. Unresolved request windows in this batch: 1. No implementation or strategy work.

Latest batch 12: [BSE batch 12](BSE_EXPANSION_BATCH12.md) added 74,973 observations across 24 new stocks, alongside resumed DATAPATTNS. BSE coverage totals 1,633,321 observations across 284 priced stocks; the warehouse holds 3,855,516 distinct observations. Raw/storage and preservation checks passed. Available source comparisons passed; the Fortis annual/half-year comparison remains unresolved. 211 mapped histories retain pending windows: 57.4% of mapped download histories are fully processed, with since-inception certification still open. Unresolved request windows in this batch: 0. No implementation or strategy work.

Latest remaining211 expansion: [Remaining211 expansion](BSE_REMAINING_211.md) attempted all211 frozen stocks in9batches, adding 683,727 source versions. BSE has 495 priced stocks / 2,317,048 observations; warehouse 4,539,243 distinct observations. 495/495 request histories processed; 0 primary histories and 0 auxiliary audit reviews remain pending. Raw/storage/preservation checks and224tests passed; no strategy work.

Latest identity follow-up: [Dated unit mapping follow-up](BSE_UNMATCHED_REVIEW.md) added3,459 observations for BAGMANE,BIRET,EMBASSY using exact dated BSE archive ISINs. Separate BSE coverage now498instruments/2,320,507 observations; warehouse 4,542,702 distinct observations. All498mapped histories request-processed,0pending windows. Raw/source/storage/preservation audits and229tests passed. BSE/CDSL retain verified NSE histories without unsupported BSE mappings; DUMMYHEG is an evidenced index placeholder. Full historical coverage remains uncertified.

## Collected coverage

| Dataset | Frequency / definition | Observed coverage | Observations |
|---|---|---|---:|
| Current NIFTY 500 constituent instruments | NSE raw daily OHLCV | Earliest collected date 3 November 1994; latest 23 November 2026; individual starts vary | 500 instruments with prices |
| NIFTY 500 price index — NSE | Official daily price index | 7 June 1999–23 November 2026 | 6,833 |
| NIFTY 500 price index — Yahoo | Separate public provider | 26 September 2005–23 November 2026 | 5,203 |
| Gold futures | Daily, USD/troy ounce | 30 August 2000–24 November 2026 | 6,585 |
| Silver futures | Daily, USD/troy ounce | 30 August 2000–24 November 2026 | 6,586 |
| Copper futures | Daily, USD/pound | 30 August 2000–24 November 2026 | 6,589 |
| WTI crude futures | Daily, USD/barrel | 23 August 2000–24 November 2026 | 6,593 |
| Brent crude futures | Daily, USD/barrel | 30 July 2007–24 November 2026 | 4,811 |
| Gold, silver, copper, Brent and average crude — World Bank | Separate monthly benchmarks | January 1960–October 2026 | 802 each |
| WTI crude — World Bank | Monthly benchmark | January 1982–October 2026 | 538 |
| USD/INR — Fed H.10 / FRED | Daily NY noon reference | 2 January 1973–20 November 2026 | 13,506 |
| EUR/INR — Fed same-date cross | Daily reference cross | 4 January 1999–20 November 2026 | 6,992 |
| EUR/INR — ECB | Daily direct reference | 2 January 2009–24 November 2026 | 4,583 |
| USD/INR — ECB same-date cross | Daily reference cross | 2 January 2009–24 November 2026 | 4,583 |

The official current membership CSV contains **501 unique records**. Prices are collected for **500**; the remaining published record is `DUMMYHEG` / Dummy HEG Ltd. No traded-price history was found for that placeholder, and no prices were manufactured. REITs in the official list are included with their actual RR trading series. The membership file and security master are retained with fingerprints. Do not truncate the file arbitrarily or confuse current membership with historical index composition.

Before the BSE batch, after [dated symbol-history recovery](SYMBOL_HISTORY_COLLECTION.md), the warehouse holds **2,222,195 distinct series/date observations**, with **2,224,155 source versions**. Storage verification checked **8,148 unique raw payloads**, all observation payload hashes, SQLite integrity and source references, with no errors. Recovery added 248,133 raw observations across 95 instruments without replacing existing prices. Independent archive-cell and dated-link checks passed for every recovered observation. These are storage/source-reproduction checks, not certification of provider accuracy, adjusted economic continuity or complete inception coverage. Raw sources are retained separately.

The [archive-gap audit](GAP_EVIDENCE_COLLECTION.md) retained 2,830 additional previously quarantined raw quotes across 75 stocks, preserving their OHLC inconsistencies as visible quality flags. Independent raw verification passed. Coverage now flags 34,746 internal instrument/date absences across 182 instruments. These are not certified missing exchange sessions or archive files; no prices were filled or repaired.

## Sources and definitions

- [Official NSE constituent CSV](https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv) and [security master](https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv).
- Official NSE market-wide legacy/UdiFF bhavcopy archives. Existing verified downloads were reused, then 1,381 additional archive requests were attempted. Inaccessible dates and empty responses remain recorded; weekends/unavailable URLs are not automatically called missing trading sessions.
- NSE public `historicalOR/indicesHistory` for the NIFTY 500 index. Bounded 75-day windows avoid the incomplete coverage encountered with annual requests. The requested range begins in 1994; actual returned history begins in 1999. Earlier empty windows are retained as coverage limitations.
- Yahoo Finance public chart data: `GC=F`, `SI=F`, `HG=F`, `CL=F`, `BZ=F`, and `^CRSLDX`. Futures histories are provider-defined rolling series. Contract rolls were not reconstructed or back-adjusted, and the series are not spot quotes or a claim to contract inception coverage.
- [World Bank Pink Sheet historical workbook](https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/world-bank-commodities-price-data-the-pink-sheet). Monthly averages, native USD units and source blanks are preserved. Monthly data is never expanded into daily prices.
- [Fed USD/INR reference](https://fred.stlouisfed.org/series/DEXINUS) and [Fed USD per EUR reference](https://fred.stlouisfed.org/series/DEXUSEU). The earlier EUR/INR cross is `DEXINUS × DEXUSEU`, using matching dates only. Both raw inputs and a formula/parent-hash manifest are stored.
- [ECB reference history](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html). EUR/INR is direct INR per EUR. USD/INR is a separately labelled `INR per EUR ÷ USD per EUR` cross, with no nearest-date substitution.

Daily futures, monthly benchmark prices and central-bank reference rates remain separate series. Native currencies and units are retained. There is no silent conversion, splicing, forward filling, fabricated OHLC, adjustment for corporate actions, or trading calculation. Incomplete current-market-day Yahoo bars are excluded conservatively using the source exchange timezone.

## Storage and repeatability

All collection files belong to Backtests, without copying broker data or depending on Workspace 2.0.

| Location | Contents |
|---|---|
| `data/public_collection/market.sqlite3` | Normalised observations, instrument metadata, source references, parse receipts, membership snapshots, archive requests and issues |
| `data/public_collection/objects/` | Content-addressed downloaded public payloads |
| `data/public_collection/captures/` | Request/retrieval metadata and hashes |
| `data/raw/RELIANCE/` | Previously downloaded public market-wide archives, reused in place after checksum checks |
| `data/public_collection/coverage.json` | Per-series dates, frequencies, counts, current-member flags and limitations |
| `data/public_collection/collection_status.json` | Durable job phase/status |
| `outputs/public-collection-v1/storage_integrity.json` | Completed storage-integrity check |

Source values and alternate versions are retained. Conflicting or inconsistent OHLC is flagged rather than repaired. Negative futures prices are permitted; nonfinite/malformed numeric data is rejected or quarantined with its original source retained. Old ISINs/symbol-only histories are explicitly marked as requiring identity review. The collection is not an adjusted, economically continuous instrument history.

The collector has a process lock, cached downloads, per-source parse receipts, bounded archive concurrency and resumable jobs. HTTP 403/429 stops the affected archive run instead of evading a refusal. Old unavailable archive requests can be retried explicitly; recent unavailable responses are retried on subsequent runs to allow for publication delays. Source revisions produce additional versions, not silent overwrites. Old constituent histories remain stored after a future membership change, while the active current-member list is reported separately.

## Commands

Collect/update all requested groups:

```bash
python3 /home/parikshith/Documents/Backtests/scripts/collect_public_data.py --scope all
```

Other scopes: `nifty500`, `macro`, `index`. Use `--cached-archives-only` to skip missing archive downloads; `--refresh` refreshes feed/membership captures and relevant recent archive requests. `--retry-unavailable` explicitly rechecks older unavailable archive requests. The default cutoff is yesterday in Asia/Kolkata; observation dates remain whatever each source actually publishes.

Inspect coverage, export all source versions or verify storage:

```bash
python3 /home/parikshith/Documents/Backtests/scripts/collection_report.py
python3 /home/parikshith/Documents/Backtests/scripts/collection_report.py \
  --export NSE:RELIANCE --output /home/parikshith/Documents/Backtests/outputs/reliance-public.csv
python3 /home/parikshith/Documents/Backtests/scripts/collection_report.py \
  --export FX:EURINR:FED_CROSS --output /home/parikshith/Documents/Backtests/outputs/eurinr-public.csv
python3 /home/parikshith/Documents/Backtests/scripts/collection_report.py --verify
```

CSV exports retain all stored source versions, units, frequencies, price definitions, identity/quality flags and source hashes. Same-date alternate observations are not silently reduced to a favourable value. Export paths are immutable; choose a new path for a changed export.

The [Data collection view](http://127.0.0.1:8521/?view=collection) shows actual coverage and CSV downloads. It is the site's default view. Read-only APIs are `/api/collection`, `/api/collection/series?series_id=...`, and `/api/collection/export?series_id=...`. The older study-input store remains separate and does not represent this new warehouse's counts.

## Remaining collection work

**Since inception is not fully certified.** NSE history is not pre-NSE BSE/IPO history. Old ISIN changes, renamed/reorganised securities, source observation gaps and incomplete older index history still require additional public-source collection/mapping. The 6 September 1995 archive endpoint returned HTTP 200 with a zero-byte ZIP; its missing prices were not filled. Other unavailable archive URLs may be non-trading days and require calendar evidence before classifying gaps. Source anomalies and earlier failed attempts are preserved as audit history even after successful re-imports.

Collection milestones: warehouse/provenance complete; initial NIFTY 500 collection complete with coverage limitations; initial commodity/FX collection complete; **deep historical coverage and identity-gap completion remains in progress**. One collection milestone remains open. The four original research milestones are deferred, not being advanced by this work.

All **168 tests** pass, including collection parser/identity/cross-rate/anomaly/revision/export checks. No trading strategy, backtest performance, engine development or optimisation was performed.


27 November — [daily oil spot-history expansion](OIL_SPOT_HISTORY_COLLECTION.md): WTI9552dailyassessments from2January1986 and Brent9137 from20May1987, both through24November2026. Added18,689 observations; currentwarehouse4,561,391distinctdates/series and4,563,351sourceversions/18,177rawpayloads. These separate USD/barrel spot series do not extend futures. All242tests and raw/storage/preservation/replay/API/exportchecks passed. Onecollectionmilestoneopen/fourresearchdeferred.

27 November — [precious metals quote collection](PRECIOUS_METALS_HISTORY_COLLECTION.md) added87,906daily-average bid/ask cells, gold/silverAUDfrom1975/USDfrom1991 through2021. Nativeunits/side separate; twoanomalouscells andunstatedmassunit/time remainreview. All249tests/source/storage/preservation/replay/APIexports passed. Currentwarehouse4,649,297distinctobservations/4,651,257versions/18,181registeredrawsources. Onecollectionmilestoneopen;fourresearchdeferred.

27 November — [current Perth chart history](PERTH_CHART_HISTORY_COLLECTION.md) adds21,912gold/silverUSD/AUDBid/Mid/Offer cells2021-11-27..2026-11-26. Separatefromolderdailyaverages dueoverlapdifferences; units/time remainreview. All254tests/raw/storage/priorpreservation/replay/12liveexports passed. Currentwarehouse4,671,209distinct/4,673,169versions/18,185registeredrawsources. Onecollectionmilestoneopen/fourresearchdeferred.

27 November — [annual USGS copper](USGS_COPPER_ANNUAL_COLLECTION.md): 242nominal/constant1998USDunitvalues1900–2020 added,121yearsperseparateseries. Annualperiodsretainedasyears; dailycoppercoverageunchanged. All257tests/sourcecell/storage/preservation/replay/APIexportchecks passed. Warehouse4,671,451distinctseries/periods,4,673,411versions,18,186registeredrawsources. Onecollectionmilestoneopen/fourresearchdeferred.


Latest30November refresh: [Bounded macro refresh](MARKET_REFRESH_20261130.md) added16distinctseries/dateobservations through27Nov acrossfivefutures/twoECBseries. Five24Novvolume-onlysourcechangespreserved,pricesunchanged. FedFX/EIAspotcutoffsremain20/24Nov. Source/preservation/fullstorage/export/replaypassed;warehouse4,671,467distinct/4,713,757versions/18,194sources. The1,040-seriescoverageCSVrecordsindividualdatesandfrequencies. Onecollectionmilestoneopen/fourresearchdeferred.


Latest NSE tail: [30 November stock/index collection](NSE_TAIL_REFRESH_20261130.md) added1,503sourceobservations through27Nov;all500pricedNSEconstituentsupdated. Fixedexact-ISINRReligibilitywhenrecordedmembershiplacksseries;9REITrowsrecoveredfromcachedsources. 259tests/raw1503rows/9012cells/fullstorage/preservation/export/replaypassed. 24Novarchive404/indexabsenceuncertified. Warehouse4,672,970distinct/4,715,260versions/18,198sources. Onecollectionmilestoneopen/fourresearchdeferred.


Latest provenance collection: [Minda historical review](MINDACORP_HISTORY_REVIEW.md) checked 808 raw archives,341 quotes/2,046 numeric fields,60 issuer monthly fields and3 primary documents. Earlier permission/later formal admission and January2015 ISIN/action context retained separately. Zero prices recovered;412 dates remain unexplained. All4,715,260previous versions unchanged. One collection milestone open;four research milestones deferred.


Latest source review: [VSNL / Tata Communications](VSNL_HISTORY_REVIEW.md) checked1,804rawarchives,1,199quotes/7,194numericcells,78weeklysourcefields andsix-monthvolume. 605ordinaryequitygaps remain:598noidentifierrow,7AEseriesnotadmitted. No added/adjustedprices;all4,715,260priorversionsunchanged. Onecollectionmilestoneopen,fourresearchdeferred.


Latest collection-planning evidence: [NSE CM calendar](NSE_CALENDAR_COLLECTION.md) retains4officialnotices and21dated2026records,including2specialSundayopens. 224observedNSEdates through27Nov equalreviewedrequestcandidates;all265tests andsource/preservationcheckspass. Nov24confirmedholiday,original404retained. Zero newquotes; older calendars and AEclassification remainunresolved. Onecollectionmilestoneopen/fourresearchdeferred.


Latest calendar extension: [2024–2025 notices and progress](NSE_CALENDAR_2024_2025_COLLECTION.md) added44datedrecords;722observedmarketdates across2024–2026matchreviewedcalendar,265tests/preservationchecksPASSED.No pricesadded. QualifiedpublicmirrorofoneNSEnotice retainedalongsideoriginal404andofficialNCLreference. Progress:25%of4collectionmilestonesremainingbycount;fullhistorydata/effort%unknown. Onecollectionmilestoneopen/fourresearchdeferred.


1 December latest collection: [30 November NSE tail and 2006 sessions](COLLECTION_BATCH_20261201.md) added501observations;warehouse4,673,471distinct/4,715,761versions/18,200sources. Raw/storage/preservation/replaychecksand267tests pass. Sixcalendarquestionsremain;historicalstockgapsunchanged.
