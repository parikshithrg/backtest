# Product milestone2: data-refresh integration complete

Actual refresh requested through25December2026; native sources supplied9000new price rows,65corporate-action records and23Nifty50closes.20source requests succeeded;25Decemberarchive returned404and remains unavailable. Latest observed stocks/index:24December2026. No holiday or completeness assertion was invented.

The new immutable snapshot is active bydefault. Existing frozen versions and prior backtests remain available; explicit--dataset-profile selects older inputs. Backenddates and regimebenchmark now bind the selected version. Saved raw captures are re-parsed and checksum-checked beforepublication. Samebundle replayreturns sameIDand0newsourceversions. Failed/no-content refreshes do not advance coverage.

Fresh full-universe regime smoke run:497COMPLETE/3UNSUPPORTED_ASSET_SCOPE;944testsPASS. Independent checks cover45000nativeOHLCVfields,500packet/ledgerhashes,507publicationdependencies,92newperiodbuys and oldartifactpreservation.

Latest usable dates differ from latest observed:495stocksDec24,BOSCHLTDDec22,OLAELECOct12,3unsupportedtrustsnone. These are visible in freshness.csv and dataset.symbols[*].freshness. Compounds/rights and the52bar preparation minimum explain the two lags; currentquotesarekept.

Usage andlimitations: docs/DATA_REFRESH_INTEGRATION.md. Productmilestones3remaining: durablebackgroundjobs(next),resultswebsite,releaseverification. Prospectiveresearch remainsseparate/inactive; scopedcollection0/4remaining(0%bycount), notcompletehistory.
