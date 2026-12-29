"""Build a reproducible evidence registry; never fills missing event dates."""
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.event_evidence import event_blockers
from backtests.dividend_evidence import attach_schedule

PROCESSED = ROOT / 'data/processed/RELIANCE'
RAW = ROOT / 'data/raw/RELIANCE/event-evidence-2026-11-23'
OUT = ROOT / 'outputs/reliance-event-admission-2026-11-23'


def rows(name):
    with (PROCESSED / name).open(newline='') as handle:
        return list(csv.DictReader(handle))


def fact(value=None, source='', *, status='primary_verified', locator=None):
    return dict(value=value if value != '' else None,
                status=status if value not in (None, '') else 'not_obtained',
                source_url=source, locator=locator)


def build():
    events = []
    for row in rows('nse_corporate_actions.csv'):
        if row['event_type'] == 'meeting_other':
            continue
        kind = 'dividend' if row['event_type'] == 'cash_dividend' else row['event_type']
        if kind == 'rights_issue':
            kind = 'rights'
        # Keep an unexpected upstream event type visible rather than discard it.
        fields = dict(ex_on=fact(row['ex_date'], row['source_url']),
                      record_on=fact(row['record_date'], row['source_url']),
                      known_on=fact(), release_on=fact())
        if kind == 'dividend':
            fields['cash_per_unit'] = fact(row['nominal_cash_amount_inr'], row['source_url'])
        else:
            fields['ratio'] = fact(row['entitlement_ratio'], row['source_url'])
        events.append(dict(id=kind+'-'+row['ex_date'], kind=kind, parent_symbol='RELIANCE',
                           holder_cohort='fully_paid_demat', fields=fields, observations=[]))

    # Issuer financial-year amounts and secondary candidate dates are separate
    # observations. Matching a calendar year is NOT primary ex-date evidence.
    fiscal_years = ['1999-2000', '2000-01', '2001-02', '2002-03', '2003-04']
    dividends = rows('company_dividends_by_financial_year.csv')
    candidates = {r['reported_event_date'][:4]: r for r in rows('yahoo_action_observations.csv')
                  if r['event_family'] == 'dividends' and '2000' <= r['reported_event_date'][:4] <= '2004'}
    for year, fiscal in zip(range(2000, 2005), fiscal_years):
        issuer = next(r for r in dividends if r['financial_year'] == fiscal)
        candidate = candidates[str(year)]
        event = dict(id='dividend-fy-'+fiscal, kind='dividend', parent_symbol='RELIANCE',
                     holder_cohort='fully_paid_demat', financial_year=fiscal,
                     fields=dict(ex_on=fact(), known_on=fact(), release_on=fact(),
                                 cash_per_unit=fact(issuer['nominal_dividend_inr'], issuer['source_url'])),
                     observations=[dict(type='unverified_candidate_ex_date',
                                        value=candidate['reported_event_date'],
                                        source_url=candidate['source_url'],
                                        note='Calendar-year candidate linkage is unverified; vendor amount is not nominal cash.')])
        if year == 2001:
            event['observations'].append(dict(type='issuer_payment_start_not_receipt',
                value='2001-06-16', source_url='https://www.bseindia.com/HIS_ANN_RPT/HISTANNR/2001/RELIANCE_INDS_LTD-500325-MARCH-2001.PDF',
                locator='PDF page 37 section 9.4', note='Payment onwards / warrant dispatch is not each investor receipt.'))
        events.append(event)

    bonuses = {r['confirmed_nse_ex_date']: r for r in rows('bonus_history.csv') if r['confirmed_nse_ex_date']}
    for event in events:
        if event['kind'] == 'bonus':
            b = bonuses[event['fields']['ex_on']['value']]
            event['fields']['allotment_on'] = fact(b['allotment_date'], b['source_url'])
            if event['id'] == 'bonus-2024-10-28':
                notice = 'https://www.ril.com/sites/default/files/2024-10/SE_16102024.pdf'
                event['fields']['known_on'] = fact('2024-10-16', notice,
                    locator='Dated issuer intimation to exchanges, PDF page 1; date-only knowledge convention')
                event['fields']['ratio'] = fact('1:1', notice, locator='PDF page 1')

    reorganisations = rows('major_reorganisations_and_rights.csv')
    old = next(r for r in reorganisations if r['event_type'] == 'demerger' and r['effective_date'] == '2005-12-21')
    events.append(dict(id='demerger-2006-01-18', kind='demerger', parent_symbol='RELIANCE',
                       holder_cohort='fully_paid_demat', fields=dict(
                           ex_on=fact(old['ex_or_price_discovery_date'], old['source_url']),
                           record_on=fact(old['record_date'], old['source_url']),
                           effective_on=fact(old['effective_date'], old['source_url']),
                           known_on=fact(), release_on=fact(), ratio=fact(), resulting_symbols=fact()),
                       observations=[dict(type='scheme_entitlement_description', value=old['entitlement'],
                                          source_url=old['source_url'])]))

    jio = next(e for e in events if e['id'] == 'demerger-2023-07-20')
    credit = 'https://www.ril.com/sites/default/files/2023-08/JFSLnew.pdf'
    listing = 'https://nsearchives.nseindia.com/web/sites/default/files/2023-08/PR_list_18082023.pdf'
    memo = 'https://nsearchives.nseindia.com/corporates/offerdocument/scheme/IM_JIOFIN.pdf'
    scheme = next(r for r in reorganisations if r['event_type'] == 'demerger' and r['effective_date'] == '2023-07-01')
    jio['fields'].update(ratio=fact('1:1', memo, locator='PDF page 136'),
                        resulting_symbols=fact(['JIOFIN'], listing, locator='PDF page 1'),
                        effective_on=fact('2023-07-01', scheme['source_url']),
                        allotment_on=fact('2023-08-10', credit, locator='PDF page 2'),
                        issuer_credit_on=fact('2023-08-10', credit, locator='PDF page 3'),
                        exchange_trading_on=fact('2023-08-21', listing, locator='PDF page 1'),
                        listing_series=fact('BE', listing, locator='PDF page 1'))
    jio['observations'].extend([
        dict(type='credit_notice_publication', value='2023-08-11', source_url=credit,
             note='Later evidence of credit cannot be used as advance knowledge on the ex-session.'),
        dict(type='credit_frozen_pending_listing_permission', value=True, source_url=credit,
             locator='PDF page 3'),
        dict(type='holder_cohort_exclusions', value=['physical/trust', 'partly_paid/trust', 'GDR/depositary', 'IEPF/suspense'],
             source_url=memo, locator='PDF pages 136–137 and shareholding notes'),
        dict(type='special_parent_auction', value=dict(session='2023-07-20', announced_on='2023-07-12',
                                                      start_ist='09:00', end_ist='10:00'),
             source_url='https://nsearchives.nseindia.com/content/circulars/CMTR57524.pdf',
             note='Do not treat daily OPEN as an ordinary 09:15 market fill.')])
    rights = next(e for e in events if e['kind'] == 'rights')
    rights['fields']['subscription_price'] = fact('1257', next(r['source_url'] for r in reorganisations if r['event_type']=='rights_issue'))
    rights['observations'].append(dict(type='staged_subscription_amounts', value=['314.25','314.25','628.50'],
                                       source_url='https://www.ril.com/sites/default/files/2023-01/REG8418052020.pdf',
                                       note='Amounts alone are not a dated executable call schedule.'))
    schedules = json.loads((ROOT/'data/reference/reliance_older_dividend_schedules.json').read_text())['records']
    schedule_map = {row['event_id']: row for row in schedules}
    events = [attach_schedule(e, schedule_map[e['id']]) if e['id'] in schedule_map else e for e in events]
    older_2003 = next(e for e in events if e['id']=='dividend-fy-2002-03')
    older_2003['observations'].append(dict(type='exchange_hosted_research_not_primary_event_record',
        value=dict(ex_on='2003-05-23', receipt_on='2003-06-17'),
        source_url='https://nsearchives.nseindia.com/content/research/revfinalpaper115.pdf',
        locator='PDF page 14 table 2',
        note='Research corroboration only; not a primary exchange action notice or universal investor receipt.'))
    for event in events:
        event['metadata_blockers'] = list(event_blockers(event))
        event['metadata_status'] = 'INCOMPLETE' if event['metadata_blockers'] else 'FIELDS_COMPLETE_NOT_ADMITTED'
    return sorted(events, key=lambda e: e['id'])


def main():
    # Newly asserted document facts must have retained, fingerprinted sources.
    manifest = json.loads((RAW / 'manifest.json').read_text())
    if len(manifest) != 5 or not all(r.get('success') for r in manifest):
        raise RuntimeError('primary event documents not all retained')
    for item in manifest:
        if hashlib.sha256((RAW / item['file']).read_bytes()).hexdigest() != item['sha256']:
            raise RuntimeError('raw source fingerprint mismatch')
    schedule_reference = ROOT/'data/reference/reliance_older_dividend_schedules.json'
    schedule_check = json.loads((ROOT/'outputs/reliance-older-dividends-2026-11-23/schedule_verification.json').read_text())
    if hashlib.sha256(schedule_reference.read_bytes()).hexdigest() != schedule_check['reference_sha256']:
        raise RuntimeError('reviewed schedule reference changed; rerun source verification')
    for item in schedule_check['sources']:
        path = ROOT/'data/raw/RELIANCE/older-dividends-2026-11-23'/item['file']
        if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            raise RuntimeError('older dividend source fingerprint changed')
    events = build()
    OUT.mkdir(parents=True, exist_ok=True)
    archive = ROOT / 'data/raw/RELIANCE/followup-2026-11-23/recheck_bhavcopy_20230821.zip'
    with zipfile.ZipFile(archive) as handle:
        matches = [r for name in handle.namelist()
                   for r in csv.DictReader(io.StringIO(handle.read(name).decode('utf-8-sig')))
                   if r.get('SYMBOL') == 'JIOFIN' and r.get('SERIES') == 'BE']
    if len(matches) != 1 or matches[0]['ISIN'] != 'INE758E01017':
        raise RuntimeError('JIOFIN listing-day identity/series mismatch')
    market_observation = dict(session='2023-08-21', source_file=str(archive.relative_to(ROOT)),
                              source_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(), row=matches[0],
                              interpretation='Exchange OHLC observation, not evidence of an individual order fill.')
    source_paths = [PROCESSED / name for name in ['nse_corporate_actions.csv', 'bonus_history.csv',
                    'company_dividends_by_financial_year.csv', 'major_reorganisations_and_rights.csv',
                    'yahoo_action_observations.csv', 'daily_prices_nse.csv']]
    source_paths += [Path(__file__).resolve(), ROOT / 'src/backtests/event_evidence.py',
                     ROOT/'src/backtests/dividend_evidence.py', schedule_reference,
                     ROOT/'scripts/verify_reliance_dividend_schedules.py']
    payload = dict(schema='reliance-event-evidence-v1', scope='post-2000 candidate event inventory, not exhaustive lifetime proof',
                   strategy_admission='NOT_ADMITTED', historical_strategy_runs=0,
                   counts=dict(Counter(e['kind'] for e in events)), events=events,
                   listing_day_observation=market_observation, primary_documents=manifest,
                   older_dividend_schedule_evidence=schedule_check,
                   input_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths})
    expected_prices = '91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98'
    if payload['input_sha256']['data/processed/RELIANCE/daily_prices_nse.csv'] != expected_prices:
        raise RuntimeError('original Reliance price snapshot changed; re-audit before updating provenance')
    (PROCESSED / 'event_evidence_registry.json').write_text(json.dumps(payload, indent=2)+'\n')
    counts = Counter(b for e in events for b in e['metadata_blockers'])
    summary = dict(events=len(events), types=payload['counts'],
                   metadata_complete=sum(not e['metadata_blockers'] for e in events),
                   blockers=dict(counts), strategy_admission='NOT_ADMITTED', historical_strategy_runs=0,
                   global_admission_gaps=['2017-07-10 low source conflict',
                       'historical event replay not admitted; retained-child disposal/cost attribution and mixed-action rights replay incomplete',
                       'dated historical charges and cash-release schedules not implemented',
                       'child-security marks and special-auction execution policy incomplete',
                       'event eligibility and holder-cohort policies incomplete'],
                   lifetime_history_limitation='NSE starts 1995-11-29; BSE 1978–1995 daily history not obtained')
    (OUT / 'admission_summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
