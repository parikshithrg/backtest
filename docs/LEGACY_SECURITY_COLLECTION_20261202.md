# Legacy L&T and Great Eastern Shipping collection — 2 December 2026

Added **5,596 unadjusted legacy-security quotes** from **2,987 cached, checksum-verified NSE archives**. These are four separate historical series for L&T and Great Eastern Shipping, including **5,324 EQ observations** and **272 AE depository observations**.

| Literal legacy security / series | Observations | First observed date | Last observed date |
|---|---:|---|---|
| NSE_LEGACY:GESHIPPING:AE | 77 | 1998-01-23 | 1998-12-31 |
| NSE_LEGACY:GESHIPPING:EQ | 2,958 | 1994-11-07 | 2006-11-07 |
| NSE_LEGACY:L&T:AE | 195 | 1998-01-27 | 1998-12-29 |
| NSE_LEGACY:L&T:EQ | 2,366 | 1994-11-07 | 2004-05-21 |

The first dates describe available source observations, not the original listing or IPO dates. Historical symbol/security continuity before the dated issuer anchor remains qualified, and the old archives provide no ISIN for these imported rows. Current ISINs were not backfilled.

## The important identity finding

These transitions are **scheme-of-arrangement security changes**, not ordinary ticker renames that justify joining raw price series.

- **L&T:** [NSE/CML/5096](https://nsearchives.nseindia.in/content/circulars/cmls5096.htm), dated 19 May 2004, revises the old security's suspension to 24 May, after trading on 21 May. It supersedes the earlier 20 May suspension in CML5084. [NSE/CML/5175](https://nsearchives.nseindia.in/content/circulars/cmls5175.htm), dated 22 June, admits the new LT shares from 23 June 2004 under ISIN `INE018A01030`, with face/paid-up value of ₹2, issued pursuant to the scheme.
- **Great Eastern Shipping:** [NSE/CML/8034](https://nsearchives.nseindia.in/content/circulars/cmls8034.htm) suspends GESHIPPING from 8 November 2006 after trading on 7 November, for the scheme involving demerger of its offshore business into Great Offshore. [NSE/CML/8128](https://nsearchives.nseindia.in/content/circulars/cmls8128.htm), dated 24 November, admits GESHIP shares issued under the scheme from 27 November 2006, under ISIN `INE017A01032`.

The current warehouse's LT and GESHIP histories begin on those respective new-listing dates and carry the matching new ISINs. They remain separate from the newly collected legacy securities. No conversion ratio, demerger bundle, adjusted close or synthetic price continuity was calculated.

The 21 October 1997 exchange annexure names the literal old symbols `L&T` and `GESHIPPING` and their issuers. Its original Microsoft Write file and rendered annexure pages were reviewed. The 2004 suspension notices print `L&T.` with a trailing period; that spelling is retained in the evidence. Import uses the literal `L&T` archive/1997-annexure symbol, with no automatic punctuation-alias generation. Old security/ISIN continuity is not certified by that punctuation comparison.

The two generic 1999 symbol-change circulars discovered during the search concern other issuers; they were retained as research evidence and were not applied to these stocks. The final accepted policy cites six relevant exchange sources. Eight new research documents and the dated 2006 metadata response were preserved.

## Scope and safeguards

Series IDs begin `NSE_LEGACY:` and have the asset class `equity_historical_security`. Their current-issuer relationships describe restructured securities, not continuous raw-price histories. Existing ordinary-equity import eligibility and the 500 priced NSE-stock universe were not widened.

EQ rows stop at the documented last old-security trading date. The revised L&T cutoff retains 20–21 May 2004 rather than incorrectly dropping them under the superseded notice. AE rows are limited to the previously reviewed 15 January–31 December 1998 depository/T+5 definition. Other historical series and AE dates outside that window remain held out. No issuer-specific suspension was treated as a market-wide holiday.

Raw OHLC, previous close, traded quantity and turnover remain as published. Units remain native quoted-security units; no lot/share conversion was inferred. Missing historical ISINs stay blank. The 1998 held-out queue now identifies two symbols as separate legacy securities: 272 rows retained, with **62 raw symbols / 1,150 AE rows still unresolved**. This is not approval of merger-predecessor price stitching.

## Verification and real data limitations

**All 309 project tests passed.** Added checks cover literal symbol handling, revised suspension boundaries, later-date rejection, AE scope, duplicate/archive-date rejection, new-ISIN contradictions and native source hash/signature verification.

The independent collection audit checked **all 5,596 stored rows and 39,172 raw numeric cells**, all four all-version exports, 2,987 archive hashes/receipt counts, six policy-source hashes and eight new research-document captures. Both post-scheme current security start dates/ISINs match the official listing notices. Offline replay made zero HTTP requests and inserted zero duplicate observations.

**94 source rows have inconsistent OHLC ranges.** They were retained unchanged and explicitly flagged; no favourable or guessed repair was made. The full anomaly list is saved. These are faithfully collected raw observations, not a claim that every candle is clean or admitted for execution/backtesting.

Full storage integrity passed **18,227 registered source hashes** and **4,791,713 stored observation-payload hashes**, together with SQLite and source-reference checks. All **4,786,117 prior observation versions** retain fingerprint `afb4b9c2154596a5385416763437790e32e3871cf129f473f5035d64c8c85430`.

The receipt audit corrected initial zero placeholder counts to exact per-archive stored-row counts. Original receipt metadata is preserved in `initial_receipts.json`; the correction and all final receipt checks are recorded. No observation was changed by that accounting correction.

No strategy, execution admission or historical backtest ran. No live site/UI verification was performed. Same-exchange publications corroborate collection and issuer/security boundaries; they do not establish independent historical price accuracy or complete economic continuity.

## Current inventory and remaining milestones

Warehouse: **4,688,080 distinct series/date observations**, **4,791,713 source versions**, **18,227 registered sources**, 1,112 registered series and 1,111 populated series. The ordinary current NSE universe still has 500 priced stocks.

Ordinary-stock gaps remain **34,746**, alongside three ELGIEQUIP W1/N2 series cases and 13 calendar evidence questions. These legacy observations add earlier-security coverage, rather than silently filling current-security gaps across restructurings. The previously completed copper tables remain closed.

**One of four collection milestones remains open: 25% by milestone count.** Missing-data and remaining-effort percentages remain unquantified. Four research milestones remain deferred. Next: continue dated security/symbol identification in the remaining 62-symbol queue, prioritising explicit exchange/company evidence rather than guessed merger successors, and work through the remaining three excluded-series cases.

## Reproduction and saved evidence

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_legacy_securities.py --plan outputs/legacy-symbol-review-20261202 --output outputs/legacy-securities-new-replay
```

Use a fresh output folder. The approved policy is `data/public_collection/identity_evidence/legacy_lt_geshipping_boundaries_20261202.json`; `src/backtests/legacy_securities.py` enforces its source/period/symbol boundaries. The old and new security datasets remain separately accessible in the warehouse.

`outputs/legacy-symbol-review-20261202/` retains native notices, publisher metadata, rendered annexure pages, profiles, raw-row/archive staging, collection result, all four exports, source/boundary checks, anomaly list, preservation, receipt accounting, storage integrity, offline replay, tests, and the remaining symbol queue. Frozen scripts/results must not overwrite their original baseline or evidence.
