# Historical source availability and BEL identity follow-up

27 November 2026. Collection and evidence review only; no strategy or price adjustment.

## New dated identity evidence

The [NSE face-value split circular NSE/CML/34338](https://nsearchives.nseindia.com/content/circulars/CML34338.pdf), dated 8 March 2017, specifies BEL's face value changing from ₹10 to ₹1 effective **16 March 2017**. The original PDF, retrieval/capture metadata and checksum are retained. Page 1 was rendered and visually inspected.

The separately preserved daily NSE archives contain the following rows:

| Session | Raw ISIN | Raw close | Raw previous close |
|---|---|---:|---:|
| 15 March 2017 | INE263A01016 | 1,569.65 | 1,571.90 |
| 16 March 2017 | INE263A01016 | 165.15 | 1,569.65 |
| 17 March 2017 | INE263A01024 | 161.60 | 165.15 |

The split's declared effective date and the first current-ISIN row in this reviewed three-date sample differ by one session. The circular does not declare an ISIN publication timetable, so this is an observed source boundary, not a finding that the exchange's split-day ISIN is erroneous. The previous close on 16 March remains in the older price unit. It must not be treated as an ordinary unchanged-share-basis daily comparison. Neither raw values nor identity flags were rewritten, and no adjusted series was produced.

This adds a dated corporate-action/identity checkpoint for BEL. It does not certify every historical row, establish economic continuity for the entire old history or explain the 1995–1996 absence. The collected point evidence is saved separately under `data/public_collection/identity_evidence/bel_split_boundary_2017.json`; no broad historical alias or ISIN validity interval was inferred.

## Independent older archive attempts

Three traditional BSE bhavcopy ZIP URLs were checked once: BEL on 1 June 1995, FORCEMOT on 17 September 2001 and FACT on 1 July 1996. Each returned HTTP 200 with the same 16,912-byte HTML body, not a ZIP publication. The responses and capture metadata were preserved under `bse_research`, and the parser rejected them. No price was inferred from the HTTP success code. The lookup outcomes are recorded in `outputs/gap-independent-archives-20261127/bhavcopy_probes.json`.

BSE's BEL annual-report URLs for 1997 and 2002 returned HTTP 403 through web retrieval. The candidate Force Motors 2001 and FACT 1997 report URLs could not be fetched through that tool. These are access/availability outcomes, not proof that the reports do not exist. Denied files were not retried through another route. A separately accessed public report catalogue lists BEL's 1996–1997 report, but its download URL returned the catalogue HTML, not the issuer PDF. No login, subscription or paywall action was taken. Search-index excerpts were not promoted to verified issuer-document evidence.

The candidate NSE URL `CML34384.pdf` could not be fetched during discovery. It was not accepted as an event source. The subsequently discovered and acquired circular is **CML34338**, verified from its own printed reference/date/company table.

## Validation and result

The three raw NSE files were checksum-verified, and each contained exactly one BEL/EQ row on the selected date. Raw ISIN and close values reconcile with the existing warehouse payloads. The original ISINs, previous closes and raw prices remain intact. Captures for the accepted notice, the unsuccessful catalogue retrieval and the three invalid BSE archive responses have checksum-verified metadata and bodies.

Final verification passed and is recorded in `outputs/gap-investigation-followup-20261127/verification.json`. All 4,544,662 existing observation source versions retain their prior fingerprint, `c4cb35efb80915f4b1905641a9f9ad31586794379c3fb7e5e14f6d88845dd3b1`. The evidence-only checkpoint is stored in `data/public_collection/identity_evidence/bel_split_boundary_2017.json`; it is not an importer override. No production importer, calculation or site code changed; this pass uses direct source checks rather than reporting a new implementation test run. The previous baseline remains 236 passing tests.

**No missing price was recovered.** The 895 dates investigated previously remain unresolved, as do the broader 11,872 NSE absences without a collected BSE row. Source availability has been tested more directly, but public archival access and historical identity are still incomplete. Do not repeatedly retry the same invalid URLs or manufacture pre-listing/nontrading explanations.

Next collection work: seek a dated security/code register or accessible issuer report for the unresolved periods, and extend dated corporate-action/ISIN checkpoints where primary records are available. **One collection milestone remains open; four original research milestones remain deferred.**
