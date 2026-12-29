# BSE collection expansion — batch 6

26 November 2026. Public-data collection only; saved requested cutoff 24 November 2026. No engine, strategy or frontend changes.

## Results

| Measure | Result |
|---|---:|
| Additional priced BSE histories | 25 |
| Annual windows reviewed | 900 |
| Additional distinct observations / source versions | 174,725 |
| Conflicting-date groups quarantined | 410 |
| Zero-byte windows retained for review | 153 |
| Request/parser failures | 0 |
| Total priced BSE histories | 136 |
| Total BSE observations | 1,018,925 |
| Warehouse distinct series/date observations | 3,241,120 |
| Warehouse source versions | 3,243,080 |
| Warehouse raw source payloads | 12,531 |
| Primary NSE priced instruments / official records | 500 / 501 |
| Exact-mapped BSE histories still pending | 359 |

Separate BSE quotes do not replace NSE observations. Current-ISIN matching is not historical economic-continuity certification. Conflicts retain every variant without selecting a price; empty responses do not prove nontrading. Returned latest quotes are 23 November; the requested horizon is not a guarantee of quotes on every date.

## New histories

| Symbol | First returned BSE date | Latest returned date | Observations |
|---|---|---|---:|
| APLAPOLLO | 2006-09-25 | 2026-11-23 | 4,991 |
| APOLLOTYRE | 1991-01-03 | 2026-11-23 | 8,709 |
| ARE&M | 1992-03-02 | 2026-11-23 | 7,617 |
| BSOFT | 2001-01-08 | 2026-11-23 | 6,400 |
| CHENNPETRO | 1995-05-05 | 2026-11-23 | 7,814 |
| CIEINDIA | 2006-08-29 | 2026-11-23 | 5,010 |
| CIPLA | 1992-03-02 | 2026-11-23 | 7,609 |
| CUB | 1998-09-07 | 2026-11-23 | 6,652 |
| DABUR | 1995-05-02 | 2026-11-23 | 7,615 |
| DRREDDY | 1992-03-02 | 2026-11-23 | 7,621 |
| EICHERMOT | 1991-10-26 | 2026-11-23 | 8,291 |
| GLAXO | 1991-01-03 | 2026-11-23 | 8,701 |
| HINDALCO | 1991-01-03 | 2026-11-23 | 8,680 |
| HINDUNILVR | 1991-01-03 | 2026-11-23 | 8,672 |
| ITC | 1991-01-02 | 2026-11-23 | 8,686 |
| KARURVYSYA | 2002-04-22 | 2026-11-23 | 6,111 |
| OLECTRA | 2001-11-12 | 2026-11-23 | 6,123 |
| ONGC | 1996-03-18 | 2026-11-23 | 7,594 |
| PAGEIND | 2007-03-16 | 2026-11-23 | 4,851 |
| PIIND | 1993-02-05 | 2026-11-23 | 4,722 |
| SUNPHARMA | 1994-12-19 | 2026-11-23 | 7,856 |
| TATACHEM | 1991-01-07 | 2026-11-23 | 8,712 |
| TDPOWERSYS | 2011-09-08 | 2026-11-23 | 3,702 |
| THANGAMAYL | 2010-02-19 | 2026-11-23 | 3,987 |
| ZEEL | 1993-11-25 | 2026-11-23 | 7,999 |

## Verification

- Independent raw verification passed all 900 windows and 174,725 observations, including quarantine/empty classifications; no new OHLC-range flags.
- Annual-2000 versus half-year requests matched for 17 nonempty histories. Eight empty partition cases remain review: KARURVYSYA, PAGEIND, TDPOWERSYS, OLECTRA, APLAPOLLO, BSOFT, THANGAMAYL and CIEINDIA.
- Baseline source comparison: 45 direct-current-code bhavcopy OHLCV matches; five unavailable comparisons on 2 January 2007. PAGEIND, TDPOWERSYS, THANGAMAYL and PIIND were absent from both sides. APLAPOLLO required the separately documented historical-code review below. Baseline file remains unchanged.
- Full storage integrity passed 12,531 raw hashes and 3,243,080 observation payload hashes, SQLite integrity and source references.
- All 3,068,355 previously stored observation versions are unchanged, including prior BSE, NSE and macro. Ordered fingerprint: `13d4569b3700d5eabaa2660d3d61bc5e71e32a355106a88a49c24092d6a1fc42`.
- Full cached replay inserted zero observations and reported zero failures. No recovery was required.
- Live API HTTP 200 showed 136 BSE histories and unchanged primary NSE 500/501; ITC export returned 8,686 rows with BSE provenance.
- Implementation unchanged; the previous 222-test suite was not rerun for this data-only batch. The audits above were run for this batch.

These are reproduction, preservation and sampled publication checks, not independent-provider certification of every price.

## APL Apollo historical code evidence

The API quote on 2 January 2007 under requested code 533758 matches the archive row labelled BIHAR TUBES under code 590059 on open, high, low, close, volume, trade count and turnover. A numeric match alone was not accepted as an identity link.

The [BSE-issued notice hosted by APL Apollo](https://strapi.aplapollo.com/uploads/BSE_notice_1_0d81949e6a_babb59ca16.pdf), notice 20111201-15 dated 1 December 2011, explicitly discontinues permitted-category code 590059 and starts code 533758 on 5 December 2011. Both pages were rendered and visually verified. Immutable PDF SHA: `5dd8e718f88b1890318372ee4acf871469c6c2723f22adc55375f8139e47d547`. The company FY2011–12 annual report was also retained as supporting source material; notice verification is the basis of this relation.

`apl_code_transition.json` records the dated relationship; `apl_code_change_verification.json` records the independently recalculated seven-field comparison. This resolves one of the five baseline unavailable samples, bringing corroborated samples to 45 direct plus one historical-code match. It does not certify the full earlier history. Notice ISIN INE702C01019 differs from current INE702C01027: no adjustment factor, economic-continuity assumption or quote merge was introduced. Existing observation identity qualifiers and all prices remain unchanged.

## Evidence and next work

Artifacts: `outputs/bse-expansion-v5/` contains original collection manifest, plans, coverage CSV/JSON, raw/source/storage checks, preservation fingerprints, cached replay, live-site verification and the historical-code evidence. PDFs remain in `data/public_collection/identity_evidence/objects/`; the 2007 bhavcopy is retained in `bse_research/objects/`.

Continue the next 25 pending histories using `python3 scripts/collect_bse_history.py --next-uncollected 25` and the saved cutoff. There are 359 mapped histories pending, six unmatched membership records and unresolved historical-code/original-listing/pre-1991 gaps. One collection milestone remains open; four original research milestones remain deferred.
