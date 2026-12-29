"""Retrospective observed CLOSE path inputs, with explicit eligible-unit basis.

No prices are adjusted or returns evaluated. A pair carries the exact mechanical
unit multiplier and raw numerator/denominator CLOSE inputs for later accounting.
Evidence is source-bounded; actual receipt, sellability, total return, causal
information and sample selection, and execution remain separate contracts.
"""
from datetime import date, datetime
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import zipfile

from .endpoint_input_readiness import (
    PROFILE as ENDPOINT_PROFILE, _day, _encoded, _hash, _number,
    _native_quote, _source_bodies, prepare_endpoint_inputs,
)

DAILY_PROFILE = 'retrospective_observed_daily_close_unit_aware_inputs_excluding_cash_distributions'
PROFILE = DAILY_PROFILE


def observation_digest(observations):
    """Content binding for the exact ordered raw observation vector."""
    return hashlib.sha256(_encoded(observations)).hexdigest()


def _ratio(value):
    return dict(numerator=value.numerator, denominator=value.denominator)


def _find_json_row(value, wanted):
    if isinstance(value, list):
        return any(_find_json_row(v, wanted) for v in value)
    if isinstance(value, dict):
        return value == wanted or any(_find_json_row(v, wanted) for v in value.values())
    return False


def _event_price_date(event, bodies, ticker):
    """Verify operative ex-date against a row in native exchange JSON bytes.

    Annual allotment dates are implementation facts, never substituted ex-dates.
    Absence of dated primary event rows stays REVIEW, not an inferred date.
    """
    found = False
    for ref in event.get('references', []):
        row = ref.get('raw_api_row')
        if row is None:
            continue
        body = bodies.get(ref['source_sha256'])
        if body is None:
            continue
        try:
            native = json.loads(body)
            if not _find_json_row(native, row):
                return 'NATIVE_EVENT_ROW_MISMATCH'
            if row.get('symbol') != ticker or row.get('series') != 'EQ':
                return 'NATIVE_EVENT_SECURITY_MISMATCH'
            ex_day = datetime.strptime(row['exDate'], '%d-%b-%Y').date().isoformat()
            if ex_day != event['effective_on']:
                return 'NATIVE_EVENT_EX_DATE_MISMATCH'
            found = True
        except (ValueError, KeyError, TypeError, UnicodeError):
            return 'NATIVE_EVENT_DATE_UNVERIFIED'
    return None if found else 'PRIMARY_OPERATIVE_EX_DATE_REQUIRED'


def prepare_daily_close_inputs(request, observations, identity_evidence,
                               action_evidence, source_proof, *, conflicts=(),
                               clock_evidence=None, observation_inventory=None, clock_date_rows=None):
    """Validate the complete submitted observed path; never invent absent rows.

    Rows use the existing endpoint CSV member/line schema. Inventory evidence
    independently binds all actual observations selected from the frozen store.
    Source integrity and native CLOSE equality are checked for *every* row.
    Unit convention is (left close, right close]. A missing event-day CLOSE is
    retained as REVIEW even if a later observed pair spans the ex-date.
    """
    if request.get('profile') != DAILY_PROFILE:
        raise ValueError('Explicit daily CLOSE input profile required')
    if request.get('observation_selection') != 'ALL_ACTUAL_FROZEN_CLOSE_OBSERVATIONS':
        raise ValueError('All actual frozen CLOSE observations must be declared')
    if request.get('required_fields') != ['close']:
        raise ValueError('Field-specific CLOSE scope required')
    if request.get('return_clock') != 'OBSERVED_CLOSE_PAIRS':
        raise ValueError('Observed-close-pair return clock must be explicit')
    rows = list(observations)
    if len(rows) < 2:
        raise ValueError('At least two actual CLOSE observations required')
    sessions = [_day(row['session']) for row in rows]
    if sessions != sorted(set(sessions)):
        raise ValueError('Observed sessions must be unique and strictly ordered')
    endpoints = request.get('expected_endpoint_sessions')
    if endpoints != [sessions[0], sessions[-1]]:
        raise ValueError('Original frozen endpoints must be explicitly preserved')
    ticker = request['series_id'].split(':', 1)[-1]
    for row in rows:
        if (row.get('series_id') != request['series_id'] or
                row.get('raw_symbol') != ticker or row.get('trading_series') != 'EQ'):
            raise ValueError('Observation identity outside exact ticker EQ scope')
        _number(row.get('close'))
        _hash(row.get('source_sha256'))
    ep_request = dict(request, profile=ENDPOINT_PROFILE,
                      endpoint_selection='EXPLICIT_FROZEN_OBSERVATIONS',
                      endpoint_sessions=endpoints)
    # Reuse bounded identity/action, unsupported-claim, source-proof and event
    # term validation. Daily required-field conflicts are applied below.
    base = prepare_endpoint_inputs(ep_request, [rows[0], rows[-1]],
                                   identity_evidence, action_evidence,
                                   source_proof, conflicts=())
    gates = list(base['missing_requirements'])
    blockers = list(base['blockers'])
    required = set(base['required_source_hashes']) | {r['source_sha256'] for r in rows}
    bodies, bad = _source_bodies(source_proof, required)
    blockers.extend('SOURCE_PROVENANCE_OR_INTEGRITY:' + h for h in bad)
    verified = []
    for row in rows:
        body = bodies.get(row['source_sha256'])
        if body is None:
            continue
        try:
            verified.append(_native_quote(row, body))
        except (ValueError, KeyError, IndexError, UnicodeError, zipfile.BadZipFile, TypeError, OSError):
            blockers.append('NATIVE_CLOSE_OBSERVATION_MISMATCH:' + row['session'])
    inventory = observation_inventory or {}
    expected_inventory = dict(series_id=request['series_id'],
                              requested_from=request['requested_from'],
                              requested_through=request['requested_through'],
                              observation_count=len(rows),
                              observation_digest_sha256=observation_digest(rows))
    if inventory.get('state') != 'VERIFIED' or any(inventory.get(k) != v for k, v in expected_inventory.items()):
        gates.append('ALL_ACTUAL_CLOSE_OBSERVATIONS_INVENTORY')
    # Inventory is an extraction assertion, not primary calendar certification.
    schedule = base['implemented_unit_events']
    for event in schedule:
        error = _event_price_date(event, bodies, ticker)
        if error:
            (blockers if 'MISMATCH' in error else gates).append(error + ':' + event['event_id'])
        if event['effective_on'] not in sessions:
            gates.append('EVENT_DAY_CLOSE_NOT_OBSERVED:' + event['effective_on'])
    retained, blocking = [], []
    for conflict in conflicts:
        if conflict.get('exchange', 'NSE') != 'NSE' or conflict.get('symbol', ticker) != ticker:
            continue
        if conflict.get('status', 'unresolved') != 'unresolved':
            continue
        day = conflict.get('session')
        if day is None:
            gates.append('UNDATED_RELEVANT_SOURCE_CONFLICT')
            retained.append(conflict)
            continue
        _day(day)
        fields = {str(f).lower() for f in conflict.get('fields', [])}
        if sessions[0] <= day <= sessions[-1] and (
                fields & {'economic_identity', 'unit_basis'} or
                day in sessions and (not fields or 'close' in fields)):
            blockers.append('REQUIRED_FIELD_SOURCE_CONFLICT:' + day)
            blocking.append(conflict)
        else:
            retained.append(dict(conflict, daily_scope_disposition='NOT_A_REQUIRED_CLOSE_FIELD_OR_OBSERVATION'))
    row_basis, pair_inputs = [], []
    basis = Fraction(1)
    for i, row in enumerate(rows):
        events = [e for e in schedule if i and sessions[i-1] < e['effective_on'] <= row['session']]
        multiplier = Fraction(1)
        for event in events:
            q = event['new_units_per_old_unit']
            multiplier *= Fraction(q['numerator'], q['denominator'])
        basis *= multiplier
        row_basis.append(dict(session=row['session'], eligible_units_per_initial_close_unit=_ratio(basis),
                              initial_close_basis_session=sessions[0]))
        if i:
            pair_inputs.append(dict(left_index=i-1, right_index=i,
                left_session=sessions[i-1], right_session=row['session'],
                elapsed_calendar_days=(date.fromisoformat(row['session']) - date.fromisoformat(sessions[i-1])).days,
                raw_left_close=rows[i-1]['close'], raw_right_close=row['close'],
                eligible_unit_multiplier=_ratio(multiplier),
                event_ids=[e['event_id'] for e in events],
                event_interval='(left_close_session,right_close_session]',
                economic_price_return_input_convention='(raw_right_close * eligible_unit_multiplier / raw_left_close) - 1',
                cash_distributions_included=False, economic_return_computed=False))
    # Clock agent supplies independent reference/full-session evidence. It never
    # changes actual elapsed days or creates an absent CLOSE observation.
    clock = clock_evidence or {}
    selection = clock.get('selection', {})
    expected_clock = dict(series_id=request['series_id'], start=sessions[0], end=sessions[-1],
                          observations=len(rows), pairs=len(rows)-1)
    readiness = clock.get('readiness', {})
    if (clock.get('schema') != 'daily-return-clock-summary-v1' or
            any(selection.get(k) != v for k, v in expected_clock.items()) or
            readiness.get('observed_close_ordinal') != 'READY' or
            readiness.get('elapsed_calendar_days') != 'READY' or
            clock.get('elapsed_calendar_days') != sum(p['elapsed_calendar_days'] for p in pair_inputs)):
        gates.append('INDEPENDENT_OBSERVED_PAIR_AND_ELAPSED_CLOCK')
    # The clock summary hashes its complete independent date rows, including
    # reference annotations. Check that hash and the exact date/source projection
    # against these CLOSE observations: count/endpoints/elapsed sum alone cannot
    # detect an altered interior date because elapsed days telescope.
    date_rows = list(clock_date_rows or [])
    expected_projection = [dict(session=r['session'], source_sha256=[r['source_sha256']]) for r in rows]
    def source_hashes(value):
        values = [value] if isinstance(value, str) else value
        if not isinstance(values, list):
            return []
        return sorted(set(_hash(h) for h in values))
    clock_projection = [dict(session=r.get('session'), source_sha256=source_hashes(r.get('source_sha256'))) for r in date_rows]
    origin = date.fromisoformat(sessions[0])
    ordinals_match = (len(date_rows) == len(rows) and all(
        r.get('observed_close_ordinal') == i and
        r.get('elapsed_calendar_days') == (date.fromisoformat(sessions[i]) - origin).days
        for i, r in enumerate(date_rows)))
    clock_rows_digest = hashlib.sha256(_encoded(date_rows)).hexdigest()
    clock_bound = (clock_projection == expected_projection and ordinals_match and
                   clock_rows_digest == clock.get('observation_date_sources_sha256'))
    if not clock_bound:
        gates.append('EXACT_OBSERVATION_DATE_SOURCE_CLOCK_BINDING')
    result = dict(schema='daily-close-unit-aware-input-readiness-v1', profile=DAILY_PROFILE,
        series_id=request['series_id'], requested_from=request['requested_from'],
        requested_through=request['requested_through'], actual_endpoint_from=sessions[0],
        actual_endpoint_through=sessions[-1], observation_count=len(rows), pair_count=len(rows)-1,
        observed_close_clock='OBSERVED_CLOSE_PAIRS', raw_close_vector=verified,
        row_unit_basis=row_basis, pair_inputs=pair_inputs, implemented_unit_events=schedule,
        observation_inventory=inventory, clock_evidence=clock,
        validated_clock_rows_sha256=clock_rows_digest if clock_bound else None,
        required_source_hashes=sorted(required), missing_requirements=sorted(set(gates)),
        blockers=sorted(set(blockers)), retained_nonblocking_conflicts=retained, blocking_conflicts=blocking,
        source_bounded_not_absolute_undisclosed_event_absence=True,
        field_scope=['close'], global_ohlc_waiver=False, raw_prices_overwritten=False,
        cash_distributions_included=False, dividend_reinvestment_assumed=False,
        noncash_unsupported_claims_ignored=False, economic_returns_computed=False,
        actual_private_holder_records_required=False, holder_credit_or_sellability_certified=False,
        full_session_clock_certified=False, causal_information_admitted=False,
        causal_sample_selection_admitted=False, execution_admitted=False,
        backtesting_admitted=False, total_return_admitted=False)
    result['state'] = 'BLOCKED' if blockers else 'REVIEW' if gates else 'INPUTS_READY'
    result['daily_observed_close_path_certified'] = result['state'] == 'INPUTS_READY'
    result['capabilities'] = dict(source_verified_all_closes='PASS' if len(verified) == len(rows) and not bad else 'REVIEW',
        bounded_primary_economic_identity=base['capabilities']['bounded_primary_economic_identity'],
        bounded_primary_held_unit_and_claim_coverage=base['capabilities']['bounded_primary_held_unit_and_claim_coverage'],
        observed_pair_elapsed_calendar_days='PASS',
        full_session_clock='NOT_CERTIFIED_BY_THIS_CONTRACT')
    result['contract_code_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    result['preparation_id'] = hashlib.sha256(_encoded(dict(request=request,
        observations=rows, identity_evidence=identity_evidence, action_evidence=action_evidence,
        conflicts=list(conflicts), observation_inventory=inventory, clock_evidence=clock,
        validated_clock_rows_sha256=clock_rows_digest if clock_bound else None,
        clock_date_rows=date_rows, source_hashes=sorted(required), contract_code_sha256=result['contract_code_sha256']))).hexdigest()
    return result
