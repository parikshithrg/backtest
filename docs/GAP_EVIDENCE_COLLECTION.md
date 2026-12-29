# Archive-gap evidence and raw anomaly retention

25 November 2026. Public-data collection only; no strategies or engine changes.

## Completed pass

| Check | Result |
|---|---:|
| Initial internal instrument/date absences | 37,576 across 186 stocks |
| Checksum-verified archives inspected | 6,236 |
| Eligible raw rows found but previously quarantined | 2,830 across 75 stocks |
| Rows found only under excluded trading series | 10 |
| Dates with no matching current/dates-valid former symbol or current ISIN row | 34,736 |
| Source checksum/schema/date failures | 0 |
| Remaining absences after flagged-row retention | 34,746 across 182 stocks |
| Current distinct series/date observations | 2,222,195 |
| Current observation source versions | 2,224,155 |
| Warehouse source payloads | 8,148 |

Every one of the 2,830 eligible absent rows had an existing `ROW_QUARANTINED` record with reason `Invalid OHLC range`. The original raw values match that quarantine record exactly. These are chiefly 1995–1996 observations where the reported open falls outside the reported low–high range. This pass did not fix those prices: it retained the original OHLCV and previous close with `OHLC_RANGE_INCONSISTENCY`, under the warehouse's existing raw-collection policy. Original quarantine issues remain. The added rows are not certified clean daily bars or admitted execution inputs. Existing observations were not overwritten.

Ten excluded-series observations include W1/N2/AE rows. They remain evidence only; this pass does not assume their instrument or trading definitions are ordinary equity quotes.

## Meaning of the remaining gaps

A gap is an absent stock observation on a date observed elsewhere in the collected NSE quotes, between that stock's first and last collected quote. It is not automatically a failed download, a suspended session or a missing archive file. The remaining 34,736 no-match dates have a verified archive but no matching row under the reviewed identifiers. Unrecorded identifiers, nontrading periods and different admission regimes remain possible. No prices were generated.

Of the 34,746 remaining absences, 25,808 precede the current security-master listing date. That is context, not an explanation: earlier permitted trading, delisting/relisting and security identity need separate dated records. The current master date must not erase older source quotes or be called the original company IPO.

Primary NSE notices independently document admission to dealings for [Balkrishna Industries on 27 January 2006](https://nsearchives.nseindia.com/content/press/24012006.pdf) and [Neuland Laboratories on 13 October 2008](https://nsearchives.nseindia.com/content/press/08102008.htm). Both dates follow major observed gaps. These notices do not establish why earlier quotes exist or explain the whole interval. Notice bytes and retrieval/checksum metadata are preserved separately in `data/public_collection/listing_evidence/`; the [notice manifest](../outputs/gap-evidence-v1/listing_notices.json) records the specific claims.

## Verification and evidence

- Independent CSV verification passed for all 2,830 retained rows across 172 raw archives, including unchanged numeric cells and presence of the quality flag.
- A second real retention run added zero rows and reported no failures. Candidate ISIN checks against all current members produced zero classification differences.
- Full warehouse storage verification passed for 8,148 sources and 2,224,155 observation payloads.
- All 195 tests passed. New checks cover actual archive dates, unsupported schemas, alias boundaries, contradictory ISINs, excluded series, exact quarantine proof, preservation of existing prices and idempotent retention.
- The site collection API returned HTTP 200 and the updated observation count. CSV exports already carry quality flags.

Evidence: [pre-retention gap analysis](../outputs/gap-evidence-v1/gap_evidence.json), [stock summary](../outputs/gap-evidence-v1/gap_summary.csv), [retained-row manifest](../outputs/gap-evidence-v1/quarantine_retention.json), [independent raw verification](../outputs/gap-evidence-v1/raw_retention_verification.json), [post-retention coverage](../outputs/gap-evidence-v1/after-retention/coverage_audit.json), [storage verification](../outputs/gap-evidence-v1/storage_integrity.json).

The initial evidence remains a snapshot and its input hashes are retained. Use a fresh output directory for subsequent investigations so those snapshots and the retained-row manifest remain available.

## Tools

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/investigate_collection_gaps.py --output outputs/gap-evidence-next
# Retention requires exact pre-existing quarantine evidence; it does not import arbitrary candidates.
python3 scripts/retain_quarantined_quotes.py --evidence outputs/gap-evidence-next/gap_evidence.json --output outputs/gap-evidence-next/quarantine_retention.json
python3 scripts/verify_quarantine_retention.py --manifest outputs/gap-evidence-next/quarantine_retention.json --output outputs/gap-evidence-next/raw_retention_verification.json
python3 scripts/audit_collection_coverage.py --output outputs/gap-evidence-next/after-retention
```

Next collection work: dated listing/permitted-trading/delisting evidence for the largest no-row intervals and earlier BSE/IPO sources. One collection milestone remains open. Four original research milestones remain deferred.
