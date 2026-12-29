# Himadri dated identifiers and split evidence — 3 December 2026

Collected three issuer annual reports and two NSE corporate-action replies. Verified an older equity ISIN, a later replacement ISIN and a split-date boundary. This is public-source collection evidence; no adjustment or backtest was run.

| Evidence | Verified facts | Limits |
|---|---|---|
| [2008–09 issuer report](https://www.himadri.com/pdf/annual_report31-03-2009-2009.pdf), PDF65/67, printed63/65 | Historical NSE symbol HCIL; BSE500184; equity ISIN INE019C01018 as of31March2009 | Does not establish continuous identity across2000–2007 |
| [2009–10 issuer report](https://www.himadri.com/pdf/annual_report31-03-2010-2010.pdf), PDF37, printed69 | Old equity ISIN INE019C01018 as of31March2010 | No backfilling absent ISIN fields in raw quotes |
| [2010–11 issuer report](https://www.himadri.com/pdf/annual_report31-03-2011-2011.pdf), PDF50/65/68, printed49/64/67 | Split from₹10 face value to₹1;10shares per old share; shareholder approval28September2010; record9November2010; new equity ISIN INE019C01026; NSEHCIL/BSE500184 | Issuer report's record/effective wording is kept separate from exchange trading ex-date; historical announcement time remains unverified |
| [NSE action response](https://www.nseindia.com/api/corporates-corporateActions?index=equities&symbol=HSCL&from_date=01-11-2010&to_date=10-11-2010) | Ex-date8November2010, record9November2010, EQ, new ISIN INE019C01026,₹10→₹1 | Retrieved in2026 under current symbolHSCL; this does not prove the current label or this API record was available to traders in2010 |

The HCIL lookup returned an empty list, whereas HSCL returned the action. Empty responses are preserved and are not proof no event occurred. Three bounded guessed older report paths (2003/2005/2007) returned404; no absence of an annual report is inferred from those paths.

Saved20stored quote/source versions across NSE/BSE for1–12November2010. Both exchanges' price scales change on8November, consistent with the separate NSE action record. Existing previous-close fields and all raw prices remain unchanged. No percentage-drop-based adjustment, continuous-security splice or execution admission was introduced. The 1,637active HSCL reference-date absences, predominantly2000–2007, remain open; this later evidence does not close them.

## Validation and artifact correction

372tests pass. Native content hashes and report signatures checked; six identifier/split pages visually inspected; all20boundary references matched native stored payload hashes; replay reproduces byte-identical evidence. Full raw quote fingerprint unchanged over4,829,468versions: `d8dfafd4b16b49d921cf6638b82d597174d4c063c6daf110478c05e2833a4d25`.

Active evidence is **evidence-v2.json** and **data/public_collection/identity_evidence/himadri_split_identity_2010_20261203_v2.json**, ID `5e0830815353914e66a82fbe5c6a04cb56862e4fbfcfcdb00cc19679d40c8da3`. Earlier evidence.json remains preserved and superseded: its boundary `payload_hash` field used a derived newline-terminated JSON hash instead of the warehouse's native hash. Revision2 corrects the evidence references; no quote was changed. The first version must not be used as a native payload-hash manifest.

Native captures and failed-request outcomes, rendered pages, raw action replies, tests, verification and replay are in outputs/himadri-identity-20261203. Source counts increase18,264→18,269. Archived distinct observations remain4,725,835; working observations4,333,761; active reference-date questions18,945across113stocks. New daily prices0; ordinary gaps closed0. The collector stores date/ratio evidence only; historical announcement time and full executable terms remain unverified.

Next: period-specific pre2007Himadri dealings and security identifiers, alongside FORCE/Neuland queues. One of four collection milestones remains (25%by milestone count; remaining missing-data/effort percentage unquantified). Four research milestones remain deferred.
