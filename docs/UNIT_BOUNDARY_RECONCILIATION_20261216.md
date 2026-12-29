# Parallel ISIN/unit boundary reconciliation — 16 December 2026

Reviewed all **99 previously unmatched boundaries across 90 stocks** using parallel direct-event, dated-alias and independent source/timeline workstreams. Consolidation used four local workers. Evidence gathering began 15 December; original capture timestamps and source bytes are retained. The review completes the 99-case investigation, with evidence and remaining timing/accounting limits recorded separately.

| Outcome | Cases |
|---|---:|
| Explicit unit-event evidence on the exact last-old-native-label date | 94 |
| Primary non-split reconstruction/new-identifier notice | 1 |
| Earlier unit-event candidates requiring timing reconciliation | 4 |
| Total original cases retained | 99 |
| Cases with located source event/identifier evidence | 95 |
| Compound-event sequences still requiring order checks | 10 of the 94 |
| Tests | 465 passed |
| Cached replay | 99/99 identical results |

## Main finding: two different timelines

The original comparison searched for an ex-date strictly after the last old-ISIN row and on/before the first new-ISIN row. For 87 cases, an existing recognized unit event was exactly on the excluded left date. Seven more cases use the native abbreviation `Fv Splt Frm Rs ... To ...`; a narrow explicit-face-value parser recognizes these without treating 'Spl Dividend' as a split. All 94 cases have explicit declared split/bonus terms. The parser preserves rational quantities such as 5/2 and never applies a factor.

The source event ex-date and first appearance of a new ISIN label are different facts. For example, archived AEGISLOG prices change scale on 16 September 2015 while the old ISIN remains on that row; the first new label appears 18 September. AFFLE and both reviewed AJANTPHARM examples show the same distinction. Four representative timelines/16 native quote rows/112 cells were checked independently. New exact-symbol API control responses confirm the cached ex-dates.

No ex-date was shifted, no raw identifier was backfilled, and market price ratios were used only as diagnostics. Market moves mean that a close-price ratio need not equal the declared split ratio. The term fragment in the final results is explicitly named normalized_term_fragment; the exact original subject remains in each raw API row.

## Four timing cases remain

| Stock | Published candidate ex-date | Last old native label | First new native label |
|---|---|---|---|
| BBOX | 13 May 2022 | 16 May 2022 | 17 May 2022 |
| CRISIL | 28 Sep 2011 | 29 Sep 2011 | 30 Sep 2011 |
| IRCON | 3 Apr 2020 | 7 Apr 2020 | 8 Apr 2020 |
| PIIND | 17 Aug 2011 | 18 Aug 2011 | 19 Aug 2011 |

Each has a primary API unit-event candidate before the last-old-label date. Nearby context is retained but is not automatically promoted into the original native boundary interval. These four require explicit timing/unit reconciliation; the table does not assert that the prices or published ex-dates are wrong. They do not block analysis of every unrelated stock or date range.

## Non-split reconstruction boundary

The primary [NSE circular](https://archives.nseindia.com/content/circulars/INSP43833.pdf), issued 15 March 2020, permits YESBANK dealings under new ISIN INE528G01035 from 16 March 2020 under its reconstruction scheme. This matches the observed new identifier date. The notice also describes holder lock-in constraints; those cohort/accounting semantics are not implemented here. The old ISIN is verified from the native quote but is not explicitly named in the notice. This is source evidence explaining the new identifier, **not a normal stock split**; its split factor is null. PDF page 1 was visually reviewed by the source worker and coordinator.

Native PDF SHA-256: `c8d17de1f2d3e805d0776fc3cfd5d748cabb8a258d57e5eb27abd8138cf808e9`.

## Alias and term checks

The shared alias pass checked 43,054 API rows and 1,085 official dated ticker-change records for all 99 cases. It found no additional qualified old-ticker unit events and no native boundary-context mismatches, ambiguous paths or ISIN reversions. Two existing frozen evidence files mention both ISINs; they remain contextual references and were not promoted into unit certificates. Reused ticker validity and intervening replacements are tested.

The direct pass retains 97 source candidates for the 94 last-old-date cases. Terms are checked per event kind; orthogonal split and bonus records are not falsely labelled conflicting revisions. No within-kind term conflict was found. Ten cases combine separate or same-row unit terms and retain a sequence-review requirement. No multiplication of share factors, exercise assumption or favourable event selection was performed.

These 95 located explanations are event/native-label timeline evidence only. Full historical economic continuity, complete event coverage and execution accounting are not automatically certified. The 37 previously matched boundaries outside this 99-case queue still retain their terms/accounting gates. No adjusted-return or execution-ready study windows were released in this pass.

## Validation and preserved inputs

All 465 project tests pass, including left-date matching without date movement, abbreviation guards, rational declared ratios, per-kind conflicts, compound sequences, recycled aliases, non-split notices and cache invalidation. Independent checks verified the exact 99-case keyset, all 198 old/new quote rows against 187 frozen exchange archives, all 198 native ISIN labels and 990 OHLCV cells. The 101 direct/nearby API references were matched to their exact preserved native rows. Source capture metadata and hashes were checked; the new primary evidence consists of three exact-symbol controls and one NSE notice.

All 99 results replay identically from the evidence cache. The original 99-case queue, the price warehouse, all archived prices and the older collection ledgers remain intact. Final evidence inputs, code and native source copies are frozen under `outputs/unit-boundaries-20261216/`. The direct worker's v2 packet corrects conflict/compound counters while preserving source dates and original v1 artifacts.

Reconciliation ID:

`d52a86c2bdf8f837c635eecdad5c495404a119f375010f8d2720598fba0952ab`

Key artifacts: combined/boundaries.csv, combined/results.json, combined/next_review_queue.json, manifest.json, native_proof.json, independent_verification.json, native_quote_verification.json, tests.log and cached_replay/. Parent evidence packets remain in outputs/unit-boundaries-20261215/{direct,alias,source_review}/. Historical inputs are never overwritten by the new classifications.

## Next and remaining milestones

Next: the four timing cases, ten compound-event sequences and reconstruction-specific holding constraints, together with the original 37 candidate-boundary term checks. Continue shared capability/accounting checks and release only study-specific windows meeting their requirements. Small archival searches remain outside the critical path.

**Collection: 0 of 4 milestones remaining, 0% by milestone count within the accepted scope.** This is not 0% missing history. **Research: four milestones remain:**

1. Historical data readiness and study-window release — active.
2. Fixed baseline strategy — pending.
3. Walk-forward validation and leakage audit — pending.
4. Robustness and research reporting — pending.
