# BEL, FORCEMOT and FACT historical-gap investigation

27 November 2026. Data collection and provenance work only.

## Outcome

The three prioritised intervals remain unresolved. Reinspection confirms that the preserved public archives lack rows under the reviewed identifiers. New notices clarify historical trading arrangements, but do not establish why a price is absent on an individual date. No prices were added, removed, filled or spliced.

| Instrument | Interval checked | NSE reference dates | Raw archive outcome |
|---|---|---:|---|
| BEL | 19 May 1995–11 October 1996 | 351 | No BEL identifier row |
| FORCEMOT | 22 September 2000–6 December 2001 | 302 | No BAJAJTEMPO or FORCEMOT identifier row |
| FACT | 5 June 1996–28 May 1997 | 242 | No FACT identifier row |

These are dates observed elsewhere in collected NSE quotes, not a separately certified exchange calendar. Across the three intervals, **804 distinct NSE ZIP archives** were checksum-verified and their actual row dates checked for **895 instrument/date requests**. No raw-archive failures or matching identifier rows were found. Older files have no ISIN column, so an unknown former identifier cannot be ruled out. Partial-name discovery candidates were retained for review and were not imported as matches.

## What the dated records establish

**BEL.** The [NSE archived release dated 3 August 2000](https://nsearchives.nseindia.com/content/press/03082000.pdf), PDF page 1, identifies Bharat Electronics among securities formally listed in July 2000 after trading in the permitted-to-trade category. Earlier source quotes therefore must not be discarded simply because they precede the present master listing date. This notice does not explain the 1995–1996 quote absence, give its reason or certify the identity of every old quote. Status: historical trading-category context verified; missing-price reason unresolved.

**FORCEMOT.** The [NSE archived release dated 14 September 2001](https://nsearchives.nseindia.com/content/press/14092001.pdf), PDF page 1, records availability of Bajaj Tempo in the depository segment from 17 September 2001, with ISIN INE451A01017. That date falls inside the investigated absence. A permission or admission statement is not proof that a trade occurred on each subsequent date. The 17 September raw bhavcopy was checked and has no reviewed identifier row. Existing later admission evidence from February 2024 is retained separately; neither notice explains every earlier segment. Status: dated depository availability verified; individual missing quotes unresolved.

**FACT.** The [2006–2007 annual report hosted by BSE](https://www.bseindia.com/HIS_ANN_RPT/HISTANNR/2007/FERTILISERS_%26_CHEMICALS_TRAVANCORE_LTD-590024-MARCH-2007.PDF), PDF page 20 / printed page 19, identifies the NSE listing and describes shares as scarcely traded. This supports a liquidity caution for that report's period. It does not establish nontrading in 1996–1997, the original listing date or the reason BSE price CSV history starts in 2004. No backward extrapolation of the report's description was accepted. Status: later issuer liquidity context retained; earlier absence unresolved.

All three PDFs were preserved with retrieval metadata and content hashes; the cited pages were rendered and visually inspected. The issuer report's monthly price table was not converted into invented daily prices.

## New BSE request checks

Three month-sized requests and six additional calendar-year-bounded requests returned HTTP 200 with zero bytes. Codes: BEL 500049, FORCEMOT 500033 and FACT 590024. No new priced rows were exposed. The six bounded requests cover each investigated interval split at the year boundary; the additional months are June 1995, September 2001 and July 1996 respectively.

The initial attempt to submit three cross-year intervals was rejected locally by the existing helper before HTTP requests were made. Those attempts are preserved as local validation failures, not counted as source outages. Corrected bounded requests and their separate results are retained. A zero-byte response remains unexplained; it is not evidence of suspension, a holiday or nontrading.

## Evidence and checks

Artifacts are in `outputs/gap-investigation-20261127/`:

- `target_archive_audit.json`: every requested date, checked archive/hash, reviewed identifiers and discovery-only candidates.
- `document_captures.json`: original URLs, retrieval timestamps, immutable capture IDs and PDF hashes; extracted text and copies of the PDFs are alongside it.
- `initial_probe_results.json` and `bounded_probe_results.json`: original local rejections and all nine valid empty BSE responses, without erasing failed attempts.
- `evidence_verification.json`: capture/body integrity, archive hashes, request codes, response classifications and comparison with the previous observation fingerprint.
- The audit, probe and verification scripts are retained for reproducibility.

No production calculation or importer changed, so the prior 236-test implementation baseline is unchanged; this pass used direct evidence checks rather than claiming a new test run. The observation fingerprint matched all **4,544,662** prior source versions: `c4cb35efb80915f4b1905641a9f9ad31586794379c3fb7e5e14f6d88845dd3b1`. All direct evidence checks passed. The accepted contextual claims and unresolved intervals are retained in `data/public_collection/gap_investigations.json`.

## Next collection work

Seek dated exchange trading-status/security-list circulars or a separately published market-wide price record for these exact periods. Any newly discovered code or alias needs a dated identity link before import. If public material remains unavailable, retain these as unresolved source/identity gaps rather than repeatedly treating the same empty API response as a failed download.

The overall coverage totals remain **34,746 NSE absences**, including **11,872 with no collected BSE row**. This investigation narrows the evidence but resolves no price gap. **One collection milestone remains open; four original research milestones remain deferred.**
