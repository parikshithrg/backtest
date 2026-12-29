"""Attach issuer schedules without inventing cash availability or ex-dates."""
from copy import deepcopy
from datetime import date


def attach_schedule(event, record):
    if event.get('kind') != 'dividend' or event.get('id') != record.get('event_id'):
        raise ValueError('dividend evidence identity mismatch')
    if not record.get('source_url'):
        raise ValueError('issuer source required')
    parsed = {name: date.fromisoformat(record[name]) for name in
              ('notice_on', 'book_closure_start', 'book_closure_end', 'payment_schedule_on')}
    if parsed['book_closure_start'] > parsed['book_closure_end']:
        raise ValueError('invalid book closure interval')
    if record['payment_qualifier'] not in ('from', 'onwards', 'on_or_after'):
        raise ValueError('unsupported payment schedule qualifier')
    result = deepcopy(event)
    fields = result['fields']
    source = record['source_url']
    for name in ('notice_on', 'book_closure_start', 'book_closure_end', 'payment_schedule_on', 'payment_qualifier'):
        page = record['notice_page'] if name == 'notice_on' else record['schedule_page']
        fields[name] = dict(value=record[name], status='primary_verified', source_url=source,
                            locator=f'PDF page {page}; qualifier reconciled with notice')
    observations = result.setdefault('observations', [])
    candidates = [o['value'] for o in observations if o.get('type') == 'unverified_candidate_ex_date']
    before_candidate = bool(candidates) and all(parsed['notice_on'] < date.fromisoformat(c) for c in candidates)
    if before_candidate != record['notice_proves_pre_candidate_knowledge']:
        raise ValueError('notice/candidate knowledge classification inconsistent')
    if before_candidate and fields.get('known_on', {}).get('value') is None:
        # Same date-only issuer-notice convention as the 2024 bonus; the
        # unverified ex-date still independently blocks historical replay.
        fields['known_on'] = dict(value=record['notice_on'], status='primary_verified', source_url=source,
                                  locator=f"PDF page {record['notice_page']}; date-only notice convention")
    observations.append(dict(type='issuer_payment_schedule_not_receipt',
        value=dict(start=record['payment_schedule_on'], qualifier=record['payment_qualifier']),
        source_url=source, note='Do not populate release_on or infer an ex-date from book closure.'))
    observations.append(dict(type='notice_precedes_candidate_ex_date', value=before_candidate,
                              source_url=source))
    for note in record.get('notes', []):
        observations.append(dict(type='review_note', value=note, source_url=source))
    # Deliberately never assign ex_on, record_on or release_on here.
    return result
