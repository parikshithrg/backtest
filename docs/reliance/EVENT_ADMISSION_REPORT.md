# Reliance event evidence and admission work

23 November 2026. Milestone 3 remains in progress. No historical strategy has been run.

Subsequent update: [older dividend reconciliation](OLDER_DIVIDEND_RECONCILIATION.md) adds five issuer schedules and three dated notice observations. The current registry has29 missing knowledge dates, five unresolved primary ex-dates and32 missing release dates. All54 project tests now pass. The counts below describe the original registry run; none of the33 records yet has all minimum replay metadata.

## This run's deliverables

- Retained five primary PDFs with download timestamps, URLs and SHA256 fingerprints in `data/raw/RELIANCE/event-evidence-2026-11-23`.
- Built `data/processed/RELIANCE/event_evidence_registry.json`: 33 candidate event records, with field-level primary evidence, separate secondary observations and explicit missing values.
- Added `src/backtests/event_evidence.py` to check required metadata, dates, ratios, amounts and distinct resulting securities. It does **not** grant historical execution admission.
- Extracted the JIOFIN listing-day **BE** row from an already retained NSE bhavcopy, including its ISIN; no EQ-only filter silently drops the child security.
- Eight additional tests pass; all 48 project test methods pass. Original Reliance prices retain their previous SHA256 fingerprint.

## Newly resolved documentary facts

| Item | Primary evidence | Interpretation for the future simulator |
|---|---|---|
| JFSL allotment | 10 August 2023, issuer letter dated 11 August | Allotment is separate from ex-date and trading permission |
| JFSL demat credit | Issuer reports credit on 10 August, with shares frozen until listing/trading permission | Economic ownership does not imply sellable inventory on credit date |
| JIOFIN exchange trading | NSE admission from 21 August 2023, initial series BE, ISIN INE758E01017 | Include BE observations; do not assume a universally sellable holder balance |
| Listing-day market record | NSE BE open262, high262.05, low248.90, close248.90; volume74,715,306 | Observed prices/volume, not a guarantee that an individual order filled |
| Reliance demerger session | NSE circular dated12 July specifies a09:00–10:00 special pre-open on20 July2023 | An ordinary09:15 next-open assumption is insufficient for this event session |
| 2024 bonus advance notice | Issuer exchange intimation dated16 October specifies1:1 and28 October record date | A pre-ex date-only knowledge observation is now catalogued; delivery/tradability is still separate |

Sources: [issuer JFSL allotment and credit letter, PDF pages2–3](https://www.ril.com/sites/default/files/2023-08/JFSLnew.pdf), [NSE listing notice](https://nsearchives.nseindia.com/web/sites/default/files/2023-08/PR_list_18082023.pdf), [NSE special-session circular CMTR57524](https://nsearchives.nseindia.com/content/circulars/CMTR57524.pdf), [issuer 2024 bonus notice](https://www.ril.com/sites/default/files/2024-10/SE_16102024.pdf).

The [NSE-hosted information memorandum](https://nsearchives.nseindia.com/corporates/offerdocument/scheme/IM_JIOFIN.pdf), PDF pages136–137, distinguishes ordinary fully-paid demat holdings from physical-holder trusts, partly-paid-holder trusts and GDR/depositary arrangements. These cohorts cannot share a universal delivery assumption. Suspense and IEPF balances also require their own eligibility review. The registry intentionally leaves actual investor release unresolved.

The 2024 notice's document date is the recorded date-only knowledge convention, not a reconstructed exchange dissemination timestamp. The JFSL11 August credit notice is subsequent evidence; it is not moved back to the20 July ex-session as advance knowledge.

## Inventory and remaining evidence

| Inventory | Records |
|---|---:|
| Dividends |27|
| Bonus issues |3|
| Demergers |2|
| Rights issue |1|
| Total |33|
| Complete minimum replay metadata |0|

This inventory covers identified post-2000 candidate events, not proof that the lifetime action archive is exhaustive. It excludes the AGM-only row and pre-2000 bonuses. Five issuer fiscal-year dividend amounts are retained with **unverified** secondary date candidates, never promoted to verified ex-dates. Partly-paid dividend amounts are not merged into fully-paid Reliance cash flows.

Of these records,32 still lack a catalogued pre-ex knowledge date,32 require a payment/tradability release date, and5 lack primary ex-date confirmation. This means evidence is **not yet catalogued sufficiently**; it does not mean the events were never announced or paid. Rights trading/expiry, dated calls and conversion are also incomplete. The 2006 demerger needs complete child identification and delivery evidence.

Further admission work includes child price marks, investor eligibility/settlement conventions, special-session handling, effective-dated fees/cash-release schedules and corporate-action integration with the execution engine. The10 July2017 low conflict persists. Original listing-to-present history remains incomplete before the NSE series starts in1995.

## Reproduce

From the Backtests root:

```bash
PYTHONPATH=/usr/lib/python3/dist-packages python3 scripts/collect_reliance_event_evidence.py
python3 scripts/build_reliance_event_registry.py
python3 -m unittest discover -s tests -v
```

The builder checks the five retained PDF fingerprints and the original price snapshot before writing the registry. Machine-readable counts, missing-field reasons and overall admission gaps are in `outputs/reliance-event-admission-2026-11-23/admission_summary.json`. Primary-fact verification is a documented human/source review; a source URL or metadata-check pass is not an independent guarantee of truth.

Next: recover the older dividend event dates and dated payment/knowledge evidence; establish explicit holder and execution policies before integrating replay. **Four milestones remain**, with milestone3 in progress. Strategy admission stays NOT_ADMITTED.
