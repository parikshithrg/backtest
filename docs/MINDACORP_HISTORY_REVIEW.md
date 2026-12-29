# Minda Corporation historical-source review

30 November 2026. Public collection and provenance only; no price adjustment or strategy work.

## Results

| Check | Result |
|---|---:|
| Raw NSE archives checked | 808 |
| Previously stored daily quotes reproduced | 341 |
| Daily numeric fields reproduced | 2,046 |
| Monthly issuer-table fields reconciled | 60 across 12 months |
| Existing unexplained dates rechecked | 412 |
| Additional earlier archive dates checked | 55 |
| New daily prices recovered | 0 |

The 412 dates run from 20 March 2012 to 23 October 2014. Every underlying archive was checksum-verified and its actual row dates checked. None contains the reviewed MINDACORP symbol or either old/current ISIN for those dates. This confirms raw absence under those identifiers; it does not certify nontrading, suspension, an unknown alias or the reason for each absence.

The 341 priced rows from 19 March 2012 through 31 March 2015 match their source open/high/low/close, volume, previous close, symbol, ISIN and trading series. They include 254 BE and 87 EQ rows. Earlier quotes remain retained rather than discarded because they precede a later formal listing notice.

## Dated primary evidence

| Source | Verified finding | Limit |
|---|---|---|
| Issuer 2011–2012 annual report, PDF page 47 / printed 45 | NSE dealings allowed from 30 December 2011 under an exchange agreement; issuer describes limited trading | Permission is not evidence of transactions on every date |
| NSE release dated 13 October 2014 | Formal admission from 16 October 2014, MINDACORP/BE, ISIN INE842C01013 | Not the first possible quote date |
| Issuer 2014–2015 report, PDF page 37 / printed 35 | NSE formal listing 16 October 2014 and BSE listing 23 February 2015 | Not certification of full historical coverage |
| Same report, PDF page 75 / printed 73 | NSE symbol MINDACORP, BSE code 538962 and current ISIN INE842C01021 | Does not retrospectively validate every identifier segment |
| Same report, PDF page 56 / printed 54 | Shareholding movements dated 6 January 2015 for face-value subdivision and 7 January for a 1:1 bonus | Shareholding movement dates are not certified exchange ex-dates |

Original public sources: [NSE admission notice](https://nsearchives.nseindia.com/content/press/13102014.htm), [2012 issuer report hosted by BSE](https://www.bseindia.com/HIS_ANN_RPT/HISTANNR/2012/MINDA_CORPN_LTD-538962-MARCH-2012.PDF), and [2015 issuer report](https://sparkminda.com/Uploads/prospectus/661pdctfile_Minda-Corporation_Annual-Report_2014-15.pdf).

Both PDFs were preserved unchanged, extracted and their relevant pages rendered and visually inspected. The HTML notice was preserved and its company/date/ISIN fields checked. Full URLs, capture timestamps and SHA256 hashes are in `source_captures.json`. Documents are stored in the separate content-addressed `identity_research` store, not counted as new price observations.

## Monthly corroboration

The issuer's NSE table for April 2014–March 2015, PDF page 75, matches independently aggregated daily raw highs, lows, last closes and total volumes for all 12 months. Turnover in lakh rupees agrees within half the source's displayed 0.01 unit, a tolerance declared from its printed precision. All 60 field comparisons pass.

This corroborates the collected monthly aggregates and supports a liquidity caution. It does not prove that every absent daily row represents nontrading. No monthly average, monthly extreme or month-end value was expanded into fabricated daily prices. The mixed January face-value context in the report is retained; no corporate-action adjustment was performed.

## Earlier coverage boundary

The 2012 report identifies an earlier permission date than the collected first quote. A separate scan checked all 55 already collected archive dates from 30 December 2011 through the day before 19 March 2012. No reviewed symbol/ISIN row was found. Those are source-observed dates, not a certified complete exchange calendar. Therefore the first stored quote remains 19 March 2012; permission on an earlier date does not create an earlier price.

Within the inspected raw quotes, the last old-ISIN row is 5 January 2015 and the first new-ISIN row is 6 January 2015. The raw identity boundary and issuer shareholding dates are recorded separately from unverified exchange ex-dates and cash/entitlement timing. Old payloads keep their original historical-identity qualifications.

## Preservation and remaining work

All 4,715,260 prior observation versions remain unchanged, fingerprint `cfe06b71651556a21a9eb1e941ef541fb7f055f77ec853ee16fe3e1ab86a5012`. The warehouse remains at 4,672,970 distinct series/period observations and 18,198 registered price-source payloads. Direct source and preservation checks passed; no production code changed, so the earlier 259-test baseline was not rerun or represented as a new result.

Structured evidence is saved in `data/public_collection/identity_evidence/mindacorp_history_2011_2015.json`. This is an evidence sidecar, not an importer override or an automatic historical-identity promotion. Run artifacts are under `outputs/mindacorp-history-review-20261130/`, including immutable source captures, raw/date checks, monthly comparisons, earlier boundary scan, page renders and before/after fingerprints.

The 412 unexplained MINDACORP dates and the broader historical gaps remain open. No BSE/NSE quotes were merged, no values were filled, and no inception/economic-continuity certification is claimed. Next: continue other dated security/identifier investigations and unresolved commodity definitions.

**One collection milestone remains open; four research milestones remain deferred.**
