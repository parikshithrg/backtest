"""Available-data research adapter, separate from strict execution admission.

No annual-report or blank-ISIN gate is waived: those qualifications remain
unknown. This adapter makes independent, explicitly bounded research episodes.
It never joins returns or carries positions across quarantined observations or
unsupported economic events. Decisions about episode boundaries use only source
metadata, dates and event terms, never strategy outcomes.
"""
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import re
import sqlite3

from .boundary_direct_evidence import explicit_terms

POLICY = {
    'schema': 'EXPLORATORY_AVAILABLE_DATA_EPISODES_V1',
    'start': '2000-01-01',
    'end': '2026-11-30',
    'minimum_observations': 52,
    'universe': 'FROZEN_CURRENT_500_RETROSPECTIVE_NOT_POINT_IN_TIME',
    'episodes': 'ALL_STRUCTURALLY_VALID_EPISODES_INDEPENDENT_FLAT_ACCOUNTS',
    'unsupported_event': 'SPLIT_EPISODE_AT_FIRST_OBSERVATION_ON_OR_AFTER_EX_DATE',
    'invalid_bar': 'QUARANTINE_AND_SPLIT_EPISODE_NO_POSITION_CARRY',
    'unit_actions': 'EXPLICIT_UNAMBIGUOUS_POSITIVE_INTEGER_BONUS_OR_SPLIT_ONLY',
    'unit_action_timing': 'SOURCE_EX_DATE_FIRST_OBSERVATION_ON_OR_AFTER_UNCERTIFIED',
    'compound_actions': 'QUARANTINE_BOUNDARY_UNLESS_SINGLE_EXPLICIT_TOTAL_FACTOR',
    'scheme_and_non_cash_security_claims': 'QUARANTINE_BOUNDARY_NOT_ORDINARY_EQUITY_BONUS',
    'missing_isin': 'RETAIN_WITH_RESEARCH_FLAG',
    'gaps': 'OBSERVED_SESSION_CLOCK_NO_FORWARD_FILL',
    'dividends': 'EXCLUDED_UNCHANGED_BASELINE_PRICE_RETURN_MODEL',
    'strict_admission': False,
}
UNSUPPORTED = {'rights', 'merger', 'demerger', 'consolidation', 'capital_reduction'}
TRUSTS = {'BAGMANE', 'BIRET', 'EMBASSY'}


def load_shared(project_root):
    root = Path(project_root)
    snapshot = root / 'outputs/universe-readiness-20261215/snapshot'
    stocks = json.loads((snapshot / 'stocks.json').read_text())
    action_path = root / 'outputs/bulk-evidence-20261215/actions/per_stock_v3.json'
    canonical_path = root / 'outputs/priority-window-qualification-20261221/events/canonical_unit_events.json'
    canonical = defaultdict(list)
    for e in json.loads(canonical_path.read_text())['events']:
        canonical[(e['symbol'], e['source_ex_date'])].append(e)
    return {'root': str(root), 'database': str(snapshot / 'market.sqlite3'),
            'stocks': {s['metadata']['symbol']: s for s in stocks},
            'actions': json.loads(action_path.read_text()), 'canonical': dict(canonical),
            'source_paths': [str(snapshot / 'stocks.json'), str(action_path), str(canonical_path)]}


def _factor(term):
    if term['kind'] == 'bonus':
        return Fraction(term['declared_bonus_units'] + term['existing_units'], term['existing_units'])
    r = term['declared_new_units_per_old_unit']
    return Fraction(r['numerator'], r['denominator'])


def abbreviated_unit_kinds(subject):
    """Recognize literal unit notices without treating 'Spl Div' as a split.

    Old NSE subjects abbreviate both 'special' and 'split' as Spl. A face-value
    or old-to-new declaration, or a standalone slash-delimited token, establishes
    a unit-review candidate; an amount/percentage special dividend does not.
    Recognition never supplies an unstated ratio or resolves compound order.
    """
    text = (subject or '').casefold()
    kinds = set()
    if re.search(r'\bbon\b', text):
        kinds.add('bonus')
    if re.search(r'\b(?:split|splt|sub[- /]?div(?:ision)?|subdivision)\b', text):
        kinds.add('split')
    if re.search(r'\bspl\b', text) and (
            re.search(r'\b(?:fv|face\s*value)\b', text)
            or re.search(r'\d(?:\.\d+)?\s*to\s*(?:rs\.?|re\.?)?\s*\d', text)
            or re.search(r'(?:^|[/;&])\s*spl\s*(?=[/;&]|$)', text)):
        kinds.add('split')
    return kinds


def event_plan(symbol, events, canonical=()):
    """Deduplicate source variants, never infer a factor from a price jump."""
    by_date = defaultdict(list)
    for e in events:
        if e.get('ex_date'):
            by_date[e['ex_date']].append(e)
    actions = []
    barriers = []
    for day, group in sorted(by_date.items()):
        # Explicitly non-equity source series cannot change ordinary equity units.
        applicable = [e for e in group if e.get('series_as_returned') in (None, '', 'EQ', 'BE')]
        kinds = set().union(*(set(e.get('kinds', [])) for e in applicable))
        unit = kinds & {'bonus', 'split'}
        claim_notices = [e for e in applicable if re.search(
            r'\bscheme\s+of\s+arrangement\b|\bbonus\s+(?:debentures?|ncrps|ncd|preference|redeemable|non[- ]convertible)\b',
            e.get('subject_as_returned', ''), re.IGNORECASE)]
        if claim_notices:
            barriers.append({'session': day, 'reason': 'UNSUPPORTED_SCHEME_OR_NONCASH_SECURITY_CLAIM',
                             'kinds': sorted(kinds), 'event_ids': [e['event_id'] for e in claim_notices]})
            continue
        if kinds & UNSUPPORTED:
            barriers.append({'session': day, 'reason': 'UNSUPPORTED_ECONOMIC_EVENT',
                             'kinds': sorted(kinds & (UNSUPPORTED | {'bonus', 'split'})),
                             'event_ids': [e['event_id'] for e in applicable if set(e.get('kinds', [])) & (UNSUPPORTED | {'bonus', 'split'})]})
            continue
        terms = []
        for e in applicable:
            subject = e.get('subject_as_returned', '')
            unit |= abbreviated_unit_kinds(subject)
            # 'Bon 1:1' states the same literal entitlement as 'Bonus 1:1'.
            # No FV, price jump or annual-report inference is introduced.
            normalized = re.sub(r'\bbon\b', 'bonus', subject, flags=re.IGNORECASE)
            terms.extend(explicit_terms(normalized))
        if terms:
            unit |= {t['kind'] for t in terms}
        if not unit:
            continue
        factors = defaultdict(set)
        for t in terms:
            factors[t['kind']].add(_factor(t))
        # Reviewed candidates resolve abbreviated face-value terms but do not
        # silently establish order/basis for compound split-plus-bonus events.
        for e in canonical:
            if e['source_ex_date'] != day or e['kind'] not in ('SPLIT', 'BONUS'):
                continue
            r = e['declared_total_units_per_old_unit']
            factors[e['kind'].lower()].add(Fraction(r['numerator'], r['denominator']))
        reason = None
        if len(unit) != 1:
            reason = 'UNSUPPORTED_COMPOUND_UNIT_EVENT'
        elif len(factors.get(next(iter(unit)), set())) != 1:
            reason = 'UNRESOLVED_OR_CONFLICTING_UNIT_TERMS'
        else:
            factor = next(iter(factors[next(iter(unit))]))
            if factor.denominator != 1 or factor.numerator < 1:
                reason = 'UNSUPPORTED_FRACTIONAL_UNIT_EVENT'
        if reason:
            barriers.append({'session': day, 'reason': reason, 'kinds': sorted(unit),
                             'event_ids': [e['event_id'] for e in applicable if set(e.get('kinds', [])) & {'bonus', 'split'} or abbreviated_unit_kinds(e.get('subject_as_returned', '')) or explicit_terms(e.get('subject_as_returned', ''))]})
        else:
            ids = sorted(e['event_id'] for e in applicable if set(e.get('kinds', [])) & {'bonus', 'split'} or abbreviated_unit_kinds(e.get('subject_as_returned', '')) or explicit_terms(e.get('subject_as_returned', '')))
            actions.append({'event_id': hashlib.sha256(('EXPLORATORY|' + symbol + '|' + day + '|' + '|'.join(ids)).encode()).hexdigest(),
                            'kind': next(iter(unit)).upper(), 'multiplier': factor.numerator,
                            'source_ex_date': day, 'source_event_ids': ids,
                            'timing_certified': False})
    return actions, barriers


def valid_native(payload):
    try:
        v = {k: Decimal(payload[k]) for k in ('open', 'high', 'low', 'close', 'volume')}
        if not all(x.is_finite() for x in v.values()):
            return False
        return (0 < v['low'] <= min(v['open'], v['close']) <= max(v['open'], v['close']) <= v['high']
                and v['volume'] > 0 and v['volume'] == v['volume'].to_integral_value()
                and payload.get('price_basis') == 'exchange_reported_unadjusted'
                and payload.get('trading_series', 'EQ') in ('EQ', 'BE'))
    except (KeyError, InvalidOperation, ValueError, TypeError):
        return False


def build_from_rows(symbol, records, events=(), canonical=(), metadata=None):
    """Pure adapter used by both the SQL entry point and known-answer tests.

    records are (session, source_sha256, native_payload) tuples.
    """
    grouped = defaultdict(list)
    for day, sha, payload in records:
        if POLICY['start'] <= day <= POLICY['end']:
            grouped[day].append((sha, payload))
    dates = sorted(grouped)
    base = {'symbol': symbol, 'policy': POLICY, 'status': 'RESEARCH', 'source_rows': len(dates),
            'source_versions': sum(map(len, grouped.values())), 'episodes': [], 'barriers': [],
            'flags': ['CURRENT_CONSTITUENT_SURVIVORSHIP_BIAS', 'CORPORATE_ACTION_COMPLETENESS_REVIEW',
                      'IDENTITY_CONTINUITY_REVIEW', 'HISTORICAL_PUBLICATION_REVIEW',
                      'OBSERVED_CLOCK_NOT_COMPLETE_EXCHANGE_CALENDAR', 'CASH_DIVIDENDS_EXCLUDED'],
            'source_start': dates[0] if dates else None, 'source_end': dates[-1] if dates else None,
            'blank_isin_rows': 0, 'retained_rows': 0, 'excluded_rows': 0,
            'short_episode_rows': 0, 'invalid_or_conflicting_rows': 0}
    if symbol in TRUSTS or metadata and metadata.get('series') == 'RR':
        return {**base, 'status': 'UNSUPPORTED_ASSET_SCOPE', 'excluded_rows': len(dates),
                'flags': base['flags'] + ['RR_TRUST_UNITS_OUTSIDE_ORDINARY_EQUITY_BASELINE']}
    if not dates:
        return {**base, 'status': 'NO_DATA'}
    actions, barriers = event_plan(symbol, events, canonical)
    action_map = defaultdict(list)
    boundaries = defaultdict(list)
    for item in barriers:
        i = bisect_left(dates, item['session'])
        if 0 < i < len(dates):
            boundaries[dates[i]].append(item)
            base['barriers'].append({**item, 'effective_observed_session': dates[i]})
    for action in actions:
        i = bisect_left(dates, action['source_ex_date'])
        if i < len(dates) and action['source_ex_date'] >= dates[0]:
            action_map[dates[i]].append({**action, 'effective_on': dates[i]})
    if any(action_map.values()):
        base['flags'].append('DECLARED_INTEGER_UNIT_ACTION_EXDATE_TIMING_ASSUMPTION')
    chunks = []
    chunk = []
    for day in dates:
        if day in boundaries and chunk:
            chunks.append(chunk)
            chunk = []
        versions = sorted(grouped[day], key=lambda x: x[0])
        identities = {tuple(str(p.get(k)) for k in ('open', 'high', 'low', 'close', 'volume')) for _, p in versions}
        sha, payload = versions[0]
        if len(identities) != 1 or not all(valid_native(p) for _, p in versions):
            if chunk:
                chunks.append(chunk)
                chunk = []
            base['invalid_or_conflicting_rows'] += 1
            base['barriers'].append({'session': day, 'reason': 'INVALID_OR_CONFLICTING_NATIVE_BAR'})
            continue
        if not payload.get('raw_isin'):
            base['blank_isin_rows'] += 1
        chunk.append({'session': day, 'source_sha256': sha,
                      'native_values': {k: str(payload[k]) for k in ('open', 'high', 'low', 'close', 'volume')}})
    if chunk:
        chunks.append(chunk)
    for chunk in chunks:
        if len(chunk) < POLICY['minimum_observations']:
            base['short_episode_rows'] += len(chunk)
            continue
        window = [chunk[0]['session'], chunk[-1]['session']]
        # An action on the first observation changes no carried position and
        # is irrelevant to the reset forward-unit basis.
        episode_actions = [a for day in sorted(action_map) if window[0] < day <= window[1] for a in action_map[day]]
        low_variants = {'NATIVE': {}}
        if symbol == 'RELIANCE' and window[0] <= '2017-07-10' <= window[1]:
            low_variants['ALTERNATE_LOW'] = {'2017-07-10': '1489.10'}
        base['episodes'].append({'episode_id': f'{symbol}_{window[0].replace("-", "")}_{window[1].replace("-", "")}',
                                 'window': window, 'rows': chunk, 'events': episode_actions,
                                 'low_variants': low_variants})
        base['retained_rows'] += len(chunk)
    base['excluded_rows'] = base['source_rows'] - base['retained_rows']
    base['status'] = 'RESEARCH' if base['episodes'] else 'INSUFFICIENT_VALID_EPISODE'
    if base['blank_isin_rows']:
        base['flags'].append('BLANK_NATIVE_ISIN_RETAINED')
    base['barrier_counts'] = dict(Counter(x['reason'] for x in base['barriers']))
    base['episode_resets'] = max(0, len(base['episodes']) - 1)
    base['strict_execution_admitted'] = False
    return base


def build_symbol(project_root, symbol, shared=None):
    shared = shared or load_shared(project_root)
    stock = shared['stocks'][symbol]
    connection = sqlite3.connect(f'file:{shared["database"]}?mode=ro', uri=True)
    try:
        records = [(day, sha, json.loads(payload)) for day, sha, payload in connection.execute(
            'SELECT session,sha,payload FROM observations WHERE series_id=? AND session>=? AND session<=? ORDER BY session,sha',
            (stock['series_id'], POLICY['start'], POLICY['end']))]
    finally:
        connection.close()
    canonical = [e for (s, _), es in shared['canonical'].items() if s == symbol for e in es]
    return build_from_rows(symbol, records, shared['actions'].get(symbol, {}).get('events', []),
                           canonical, stock['metadata'])
