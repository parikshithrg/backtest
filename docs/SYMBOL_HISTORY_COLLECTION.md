# Dated symbol-history recovery — 25 November 2026

This pass collected and audited public data only. No strategy or backtest engine was developed.

Follow-up snapshot: [archive-gap evidence](GAP_EVIDENCE_COLLECTION.md) subsequently retained 2,830 flagged raw OHLC anomalies. Totals below describe this earlier symbol-recovery snapshot.

## Results

| Measure | Result |
|---|---:|
| Valid changes in official NSE register | 1,074 |
| Dated former-symbol links for current constituents | 133 across 111 instruments |
| Instruments whose stored history improved | 95 |
| Additional distinct instrument/date observations | 248,133 |
| Total warehouse distinct series/date observations | 2,219,365 |
| Total stored observation source versions | 2,221,325 |
| Preserved unique source payloads | 8,148 |
| Official current constituent records / priced | 501 / 500 |

The unpriced official placeholder remains DUMMYHEG. Existing observations were not overwritten. Dates are source observations, not certification of continuous economic history.

| Current symbol | Previous earliest stored quote | Earliest linked raw quote |
|---|---|---|
| INFY | 22 June 2011 | 3 November 1994 |
| SHRIRAMFIN | 20 December 2022 | 18 September 1996 |
| BBOX | 3 December 2021 | 18 January 1995 |
| NAVA | 29 July 2022 | 8 April 1996 |

## Source and safeguards

The [official NSE symbol-change register](https://nsearchives.nseindia.com/content/equities/symbolchange.csv) supplies dated links. Raw register SHA256: `6989d499b6a7900c8db9558b32e992a18a08907d6a30493c011a5c1c7de1483a`.

Recovery uses exact symbol links and effective-date intervals. Ambiguous/reused mappings and contradictory current-member ISINs are blocked. Eleven register rows requiring review are preserved in the plan. Every recovered quote retains its original raw symbol, ISIN when present, source file and change-chain identifiers. Existing non-recovery observations take precedence. Repeat imports are idempotent.

A rename link does not establish split/bonus adjustment, merger/demerger continuity or original IPO coverage. Recovered rows carry `official_symbol_link_economic_continuity_unverified`. These are raw quote segments, not an adjusted tradable return series. Retrospective current-member collection also does not establish historical NIFTY 500 membership.

## Verification

- Independent raw-cell verifier passed for all 248,133 recovered observations from 7,577 archives, checking OHLCV, previous close and dated change chains.
- Storage verifier passed for 8,148 source payloads and 2,221,325 observation payload hashes, SQLite integrity and source references.
- All 184 project tests passed, including date boundaries, conflicting identities, reused symbols, preserved prior observations and repeat imports.
- The audit found no differing same-date stored close/value versions. This does not certify other fields or economic continuity.

Machine evidence: [raw verification](../outputs/symbol-history-v1/raw_recovery_verification.json), [storage verification](../outputs/symbol-history-v1/storage_integrity.json), [coverage audit](../outputs/symbol-history-v1/coverage_audit.json), [identity segments](../outputs/symbol-history-v1/identity_segments.csv), [recovery plan and results](../outputs/symbol-history-v1/symbol_history.json).

## Remaining collection work

The coverage reference contains 7,970 dates observed somewhere in the collected NSE security archives, from 3 November 1994 to 23 November 2026. Against that reference, 186 instruments have a combined 37,576 internal instrument/date absences between their own first and last quote. These are unexplained observation gaps: they can reflect suspensions, identifiers, source availability or other causes. The reference is not a certified exchange calendar; the count is not a count of missing archive files. No values were filled.

Next: investigate the largest gaps against dated security identities and source availability; recover earlier BSE/IPO records where publicly available. One collection milestone remains open; four original research milestones remain deferred.

## Commands

```bash
cd /home/parikshith/Documents/Backtests
python3 scripts/collect_symbol_history.py
python3 scripts/audit_collection_coverage.py
python3 scripts/verify_symbol_recovery.py
python3 scripts/collection_report.py --verify --output outputs/symbol-history-v1/storage_integrity.json
```
