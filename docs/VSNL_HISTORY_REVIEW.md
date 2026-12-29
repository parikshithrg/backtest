# VSNL / Tata Communications historical-source review

30 November 2026. Public-source collection and provenance only.

## Result

| Check | Result |
|---|---:|
| Raw NSE archives checksum/date verified | 1,804 |
| Existing quotes reproduced, November 1994–January 2002 | 1,199 |
| Raw numeric fields reproduced | 7,194 |
| Existing gap dates reviewed | 605 |
| Gap dates with no reviewed symbol/ISIN row | 598 |
| Gap dates containing VSNL in another series | 7, all AE |
| Offer-document weekly fields corroborated | 78 |
| Six-month volume total corroborated | 54,952,878 shares |
| New daily prices recovered or equity gaps filled | 0 |

This is a stronger provenance check on the stored VSNL history, not an extension of daily coverage or certification of inception completeness.

## Raw stock-history checks

Every reviewed archive has an unchanged SHA256 and the expected actual row date. All 1,199 stored quotes reproduce open, high, low, close, volume and previous close, together with their raw symbol, ISIN where supplied and trading series. The reviewed quote span begins 3 November 1994 and ends 31 January 2002.

The official NSE symbol-change plan links VSNL to TATACOMM before 25 February 2008. The existing qualifications on economic continuity remain unchanged. The issuer's public corporate-history FAQ provides further context; an undated current webpage does not replace the dated exchange register or establish original listing coverage.

Of the 605 internal dates flagged in the coverage audit, 598 have no reviewed current/former symbol or current ISIN row in the checked archive. Seven dates contain VSNL rows in series AE:

| Date | Raw series | Raw close |
|---|---|---:|
| 10 June 1998 | AE | 850 |
| 9 July 1998 | AE | 835 |
| 30 September 1998 | AE | 800 |
| 22 October 1998 | AE | 740 |
| 6 November 1998 | AE | 707 |
| 20 November 1998 | AE | 717 |
| 11 December 1998 | AE | 710 |

These rows are retained as complete raw evidence. Their historical AE definition and comparability with ordinary equity quotes have not been certified. They are not silently admitted into the NSE equity series or counted as filled gaps. Later or unrelated documents using similar series codes do not establish the meaning of these exact 1998 rows. The existing separate-BSE coverage classifications remain unchanged.

## Issuer-hosted offer-document corroboration

The [VSNL offer document](https://www.tatacommunications.com/hubfs/TaCO-2024/Documents/Pdf/Open-offer-document-VSNL.pdf), pages 30–31, publishes 26 weekly closing-price ranges and dividend rules. Both pages were rendered and visually inspected. The [issuer FAQ](https://www.tatacommunications.com/about/faq) was preserved separately. Original files and capture metadata are stored unchanged in the identity-research store.

The comparison specification was saved before calculation. It uses maxima/minima of daily **closing** prices within each seven-day window ending on the published Thursday, rather than intraday high/low. The offer's three explicit date-level dividend additions are reproduced only inside this diagnostic. All 78 weekly high/low/average fields match, including printed rounding. The sum of raw volume for August 2001–January 2002 also exactly matches the document's published total.

The document's own adjustments were not fitted to the data. No adjusted daily series was created or written back, and no cash-payment timing, entitlement replay or strategy behaviour was inferred. The comparison uses another publication based on the same exchange; it is corroboration, not an independent certification of market-price accuracy. Full diagnostic inputs, comparisons and original source definitions are retained in the run artifacts.

## Preservation and remaining work

All 4,715,260 observation source versions remain unchanged, fingerprint `cfe06b71651556a21a9eb1e941ef541fb7f055f77ec853ee16fe3e1ab86a5012`. The warehouse remains at 4,672,970 distinct observations and 18,198 registered price-source payloads. Two research documents were collected in the separate research store, not counted as new prices.

Structured evidence is saved in `data/public_collection/identity_evidence/vsnl_history_1994_2002.json`. This sidecar cannot override import eligibility or promote historical identity automatically. Artifacts under `outputs/vsnl-history-review-20261130/` retain raw checks, document captures, rendered pages, diagnostic specification, comparisons and preservation fingerprints.

Direct source and preservation verification passed. No production code changed; the earlier 259-test result was not rerun or claimed as a new result. No Workspace 2.0, broker records, execution or strategy code was changed.

All 605 dates remain outside the ordinary equity price history: 598 unexplained absences and seven other-series cases. No absence is classified as a holiday, suspension or nontrading without dated evidence. Next: resolve historical trading-series definitions and continue the remaining stock identity/gap and commodity-definition reviews.

**One collection milestone remains open; four research milestones remain deferred.**
