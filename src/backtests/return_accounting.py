"""Exact retrospective share-value accounting; no signals or execution."""
from datetime import date
from decimal import Decimal, localcontext, ROUND_HALF_EVEN, Context, InvalidOperation, DivisionByZero, Overflow
from fractions import Fraction
import hashlib
import json

POLICY = {
    'schema': 'share-value-return-policy-v2',
    'return_basis': 'GROSS_ELIGIBLE_UNIT_SHARE_VALUE_EXCLUDING_CASH_DISTRIBUTIONS',
    'pair_interval': '(left_close_session,right_close_session]',
    'compounding': 'EXACT_RATIONAL_PRODUCT',
    'annualization': 'ACT/365_FIXED',
    'days_per_year': 365,
    'decimal_precision': 60,
    'display_decimal_places': 18,
    'rounding': 'ROUND_HALF_EVEN',
    'decimal_exponent_bounds': [-999999, 999999],
    'decimal_traps': ['InvalidOperation', 'DivisionByZero', 'Overflow'],
    'cash_distributions_included': False,
    'fees_taxes_slippage_included': False,
    'execution_admitted': False,
    'backtesting_admitted': False,
}

def ratio(q):
    return {'numerator': q.numerator, 'denominator': q.denominator}

def positive_ratio(q):
    if (not isinstance(q, dict) or set(q) != {'numerator', 'denominator'} or
        any(type(q[k]) is not int for k in q) or q['numerator'] <= 0 or q['denominator'] <= 0):
        raise ValueError('Positive integer unit ratio required')
    return Fraction(q['numerator'], q['denominator'])

def close_value(s):
    if not isinstance(s, str):
        raise ValueError('Original decimal CLOSE string required')
    try:
        value = Decimal(s)
        if not value.is_finite() or value <= 0:
            raise ValueError('Positive finite CLOSE required')
        return Fraction(value)
    except (ArithmeticError, ValueError) as e:
        raise ValueError('Positive finite CLOSE required') from e

def _context():
    return Context(prec=60, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999,
                   capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow])

def display(q):
    with localcontext(_context()) as ctx:
        d = Decimal(q.numerator) / Decimal(q.denominator)
        return format(d, '.18f')

def annualized_growth(gross, days):
    if not isinstance(gross, Fraction) or gross <= 0 or type(days) is not int or days <= 0:
        raise ValueError('Positive exact gross and elapsed calendar days required')
    with localcontext(_context()) as ctx:
        value = (Decimal(gross.numerator) / Decimal(gross.denominator)) ** (Decimal(365) / Decimal(days)) - 1
        return format(value, '.18f')

def account_path(rows, events, *, policy):
    """Pure arithmetic over explicit dates/units. Caller must establish readiness."""
    if policy != POLICY:
        raise ValueError('Exact predeclared policy required')
    if len(rows) < 2:
        raise ValueError('At least two CLOSE observations required')
    sessions = [r['session'] for r in rows]
    dates = [date.fromisoformat(s) for s in sessions]
    if dates != sorted(set(dates)):
        raise ValueError('Unique ordered dates required')
    if any(s != d.isoformat() for s, d in zip(sessions, dates)):
        raise ValueError('Canonical ISO dates required')
    closes = [close_value(r['close']) for r in rows]
    event_ids = set()
    schedule = []
    for e in events:
        day = date.fromisoformat(e['effective_on'])
        if e['event_id'] in event_ids or not dates[0] < day <= dates[-1] or e['effective_on'] not in sessions:
            raise ValueError('Unique observed ex-date event within the initial-close basis required')
        event_ids.add(e['event_id'])
        schedule.append((day, e['event_id'], positive_ratio(e['new_units_per_old_unit'])))
    schedule.sort()
    gross = Fraction(1)
    units = Fraction(1)
    pairs = []
    basis = [ratio(units)]
    for i in range(1, len(rows)):
        matches = [e for e in schedule if dates[i-1] < e[0] <= dates[i]]
        m = Fraction(1)
        for _, _, q in matches:
            m *= q
        units *= m
        g = closes[i] * m / closes[i-1]
        gross *= g
        basis.append(ratio(units))
        pairs.append(dict(left_index=i-1, right_index=i, left_session=sessions[i-1], right_session=sessions[i],
            raw_left_close=rows[i-1]['close'], raw_right_close=rows[i]['close'],
            elapsed_calendar_days=(dates[i]-dates[i-1]).days, eligible_unit_multiplier=ratio(m),
            event_ids=[e[1] for e in matches], gross_factor=ratio(g), simple_return=ratio(g-1),
            simple_return_decimal=display(g-1), cumulative_gross_factor=ratio(gross)))
    endpoint = closes[-1] * units / closes[0]
    if gross != endpoint:
        raise ValueError('Chaining/endpoint accounting mismatch')
    days = (dates[-1]-dates[0]).days
    return dict(schema='share-value-return-accounting-v1', state='CALCULATED', policy=dict(POLICY),
        observations=len(rows), pairs=pairs, row_unit_basis=basis, elapsed_calendar_days=days,
        endpoint_gross_factor=ratio(endpoint), chained_gross_factor=ratio(gross),
        cumulative_return=ratio(gross-1), cumulative_return_decimal=display(gross-1),
        annualized_growth_decimal=annualized_growth(gross, days), annualization='ACT/365_FIXED',
        chaining_equals_endpoint=True, economic_returns_computed=True, total_return_admitted=False,
        full_session_clock_certified=False, execution_admitted=False, backtesting_admitted=False,
        strategy_results=False, fees_taxes_slippage_included=False, cash_distributions_included=False)

def account_prepared_candidate(candidate, *, policy):
    """Recount a prepared shape. Caller MUST authenticate its external release seal.

    Internal coherence alone is not native-source/readiness authentication.
    scripts/prepare_return_accounting.py enforces the pinned parent bytes/seal.
    """
    from .daily_close_inputs import DAILY_PROFILE
    if (candidate.get('profile') != DAILY_PROFILE or candidate.get('state') != 'INPUTS_READY' or
        candidate.get('daily_observed_close_path_certified') is not True or
        candidate.get('missing_requirements') or candidate.get('blockers') or candidate.get('blocking_conflicts') or
        candidate.get('cash_distributions_included') is not False or
        candidate.get('noncash_unsupported_claims_ignored') is not False or
        any(candidate.get(k) is not False for k in ['raw_prices_overwritten','global_ohlc_waiver',
            'backtesting_admitted','execution_admitted','total_return_admitted','causal_sample_selection_admitted'])):
        raise ValueError('Prepared source-bounded CLOSE-only input contract required')
    rows = candidate['raw_close_vector']
    result = account_path(rows, candidate['implemented_unit_events'], policy=policy)
    if candidate['observation_count'] != len(rows) or candidate['pair_count'] != len(rows)-1:
        raise ValueError('Prepared input counts mismatch')
    for row, old, new in zip(rows, candidate['row_unit_basis'], result['row_unit_basis']):
        if old['session'] != row['session'] or old['eligible_units_per_initial_close_unit'] != new:
            raise ValueError('Prepared cumulative units mismatch')
    if len(candidate['row_unit_basis']) != len(rows) or len(candidate['pair_inputs']) != len(rows)-1:
        raise ValueError('Prepared vector lengths mismatch')
    keys = ['left_index','right_index','left_session','right_session','raw_left_close','raw_right_close',
            'elapsed_calendar_days','eligible_unit_multiplier']
    for old, new in zip(candidate['pair_inputs'], result['pairs']):
        if any(old[k] != new[k] for k in keys) or sorted(old['event_ids']) != sorted(new['event_ids']):
            raise ValueError('Prepared pair inputs mismatch')
    clock = candidate['clock_evidence']
    if (clock['readiness']['observed_close_ordinal'] != 'READY' or
        clock['readiness']['elapsed_calendar_days'] != 'READY' or
        clock['elapsed_calendar_days'] != result['elapsed_calendar_days']):
        raise ValueError('Ready observed/calendar clock required')
    result['input_preparation_id'] = candidate['preparation_id']
    result['series_id'] = candidate['series_id']
    result['input_sha256'] = hashlib.sha256(json.dumps(candidate,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    result['actual_from'] = rows[0]['session']
    result['actual_through'] = rows[-1]['session']
    result['source_bounded_not_absolute_undisclosed_event_absence'] = True
    result['retained_nonblocking_conflicts'] = candidate['retained_nonblocking_conflicts']
    result['unresolved_calendar_dates'] = clock['unresolved_calendar_dates']
    return result
