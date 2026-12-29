"""Pure stock-data checks for a frozen collection; never admits trade execution.

Candidate windows describe structurally valid observed rows, not gap-free market
calendars or corporate-action-adjusted returns. Unproved evidence stays REVIEW.
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
import hashlib
import json

CHECKS = (
    'source_versions_and_conflicts', 'dated_security_identity',
    'calendar_gaps_and_coverage', 'ohlcv_and_units',
    'corporate_actions_and_adjustment_basis', 'verified_usable_windows',
)
PRICE_FIELDS = ('open', 'high', 'low', 'close')
CORE_FIELDS = (*PRICE_FIELDS, 'volume')
OPTIONAL_NUMERIC_FIELDS = ('previous_close', 'wap', 'trades', 'turnover')


def _days(items):
    """Accept literal dates or retained case dictionaries without inferring dates."""
    values = {item.get('session', item.get('date')) if isinstance(item, dict) else item for item in items}
    if any(not isinstance(value, str) or date.fromisoformat(value).isoformat() != value for value in values):
        raise ValueError('Context date is not canonical ISO date')
    return sorted(values)


def _number(value):
    if value is None or isinstance(value, bool):
        raise ValueError('Missing or nonnumeric field')
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as error:
        raise ValueError('Invalid decimal') from error
    if not number.is_finite():
        raise ValueError('Nonfinite decimal')
    return number


def audit_stock(symbol, records, context=None):
    """Audit one stock from immutable source-version records.

    Records contain session, sha, value, exact stored payload JSON, payload_hash.
    A dict payload may instead carry ``payload_bytes`` for exact hash validation;
    without the original bytes its payload-integrity check remains REVIEW.

    Context flags are explicit evidence assertions, not inferred from prices:
    source_integrity_verified, calendar_verified, identity_verified,
    corporate_actions_verified, units_verified. Identity/actions flags also need
    nonempty identity_evidence/action_evidence references before a PASS.
    """
    context = context or {}
    findings = []
    groups = defaultdict(list)
    counters = Counter()
    source_hashes = set()
    evidence_unknown = False
    seen_versions = set()

    def finding(code, session=None, **detail):
        counters[code] += 1
        # Full counts stay exact; cap examples so one bad source cannot swamp UI.
        candidate = dict(code=code, session=session, **detail)
        same = [(index, x) for index, x in enumerate(findings) if x['code'] == code]
        if len(same) < 12:
            findings.append(candidate)
        else:
            key = lambda x: (x.get('session') or '', json.dumps(x, sort_keys=True))
            index, largest = max(same, key=lambda pair: key(pair[1]))
            if key(candidate) < key(largest):
                findings[index] = candidate

    for raw in records:
        counters['source_versions'] += 1
        day = raw.get('session')
        try:
            if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
                raise ValueError('Noncanonical date')
        except (ValueError, TypeError):
            finding('INVALID_SESSION', str(day))
            continue
        sha = raw.get('sha')
        if not isinstance(sha, str) or len(sha) != 64 or any(ch not in '0123456789abcdef' for ch in sha):
            finding('INVALID_SOURCE_HASH', day)
            groups[day].append(dict(valid=False, sha=str(sha)))
            continue
        source_hashes.add(sha)
        if context.get('source_integrity', {}).get(sha) is False:
            finding('NATIVE_SOURCE_INTEGRITY_FAILED', day)
            groups[day].append(dict(valid=False, sha=sha))
            continue
        if (day, sha) in seen_versions:
            finding('DUPLICATE_SOURCE_VERSION', day)
            groups[day].append(dict(valid=False, sha=sha))
            continue
        seen_versions.add((day, sha))
        payload = raw.get('payload')
        try:
            if isinstance(payload, str):
                original = payload.encode('utf-8')
                payload = json.loads(payload)
            elif isinstance(payload, dict):
                original = raw.get('payload_bytes')
                if original is None:
                    evidence_unknown = True
                    finding('EXACT_PAYLOAD_BYTES_UNAVAILABLE', day)
                elif isinstance(original, str):
                    original = original.encode('utf-8')
                if original is not None and json.loads(original) != payload:
                    raise ValueError('Payload bytes and object disagree')
            else:
                raise ValueError('Invalid payload')
            if not isinstance(payload, dict):
                raise ValueError('Payload is not an object')
            if original is not None and hashlib.sha256(original).hexdigest() != raw.get('payload_hash'):
                finding('PAYLOAD_HASH_MISMATCH', day)
                groups[day].append(dict(valid=False, sha=sha))
                continue
        except (ValueError, TypeError, UnicodeError):
            finding('INVALID_PAYLOAD', day)
            groups[day].append(dict(valid=False, sha=sha))
            continue
        try:
            numbers = {key: _number(payload.get(key)) for key in CORE_FIELDS}
            if any(numbers[key] <= 0 for key in PRICE_FIELDS):
                raise ValueError('Nonpositive price')
            if not numbers['low'] <= min(numbers['open'], numbers['close']) <= max(numbers['open'], numbers['close']) <= numbers['high']:
                raise ValueError('Impossible OHLC range')
            if numbers['volume'] < 0 or numbers['volume'] != numbers['volume'].to_integral_value():
                raise ValueError('Invalid volume')
            if _number(raw.get('value')) != numbers['close']:
                raise ValueError('Stored value and close disagree')
            optional = {key: _number(payload[key]) if payload.get(key) is not None else None
                        for key in OPTIONAL_NUMERIC_FIELDS}
        except ValueError as error:
            finding('INVALID_OHLCV', day, reason=str(error))
            groups[day].append(dict(valid=False, sha=sha))
            continue
        flags = payload.get('quality_flags') or []
        if flags:
            finding('PUBLISHED_QUALITY_FLAGS', day, flags=sorted(map(str, flags)))
        identity = (payload.get('raw_isin') or '', payload.get('trading_series') or '',
                    payload.get('raw_symbol') or '')
        if not identity[0]:
            finding('HISTORICAL_ISIN_UNVERIFIED', day)
        basis = payload.get('price_basis')
        if not basis:
            finding('PRICE_BASIS_UNDECLARED', day)
        groups[day].append(dict(valid=not flags, sha=sha, numbers=numbers,
                                optional=optional, identity=identity, basis=basis, payload=payload))

    selected = {}
    conflicts = []
    invalid_dates = set()
    for day, versions in sorted(groups.items()):
        if any(not row['valid'] for row in versions):
            invalid_dates.add(day)
            continue
        fingerprints = {tuple(row['numbers'][key] for key in CORE_FIELDS) +
                        tuple(row['optional'][key] for key in OPTIONAL_NUMERIC_FIELDS) +
                        row['identity'] + (row['basis'],) for row in versions}
        if len(fingerprints) != 1:
            finding('CONFLICTING_SOURCE_VERSIONS', day)
            conflicts.append(day)
            invalid_dates.add(day)
            continue
        # Stable equivalent core/identity/basis choice, never latest-source bias.
        selected[day] = min(versions, key=lambda row: row['sha'])
        if len(versions) > 1:
            counters['equivalent_extra_versions'] += len(versions) - 1

    days = sorted(groups)
    selected_days = sorted(selected)
    unresolved = _days(context.get('unresolved_cases', []))
    explained = _days(context.get('explained_cases', []))
    calendar_unknown = _days(context.get('unresolved_calendar_dates', []))
    expected = _days(context.get('expected_sessions', []))
    missing_expected = sorted(set(expected) - set(days))
    if days:
        left, right = days[0], days[-1]
        calendar_inside = [d for d in calendar_unknown if left <= d <= right]
        active_inside = [d for d in unresolved if left <= d <= right]
        explained_inside = [d for d in explained if left <= d <= right]
    else:
        calendar_inside = active_inside = explained_inside = []
    for d in active_inside:
        finding('UNRESOLVED_AVAILABILITY_CASE', d)
    for d in missing_expected:
        finding('EXPECTED_SESSION_ABSENT', d)
    for d in calendar_inside:
        finding('CALENDAR_AUTHORITY_UNRESOLVED', d)

    boundaries = set(_days(context.get('corporate_action_dates', [])))
    previous_day = None
    stale_run = 0
    stale_max = 0
    threshold = _number(context.get('jump_review_threshold', '0.25'))
    if threshold <= 0:
        raise ValueError('Positive preregistered jump review threshold required')
    identities = set()
    bases = set()
    for day in selected_days:
        row = selected[day]
        identities.add(row['identity'])
        bases.add(row['basis'])
        if previous_day is not None:
            prior = selected[previous_day]
            if row['identity'] != prior['identity']:
                boundaries.add(day)
                finding('IDENTITY_OR_SERIES_TRANSITION', day)
            if row['basis'] != prior['basis']:
                boundaries.add(day)
                finding('PRICE_BASIS_TRANSITION', day)
            change = row['numbers']['close'] / prior['numbers']['close'] - 1
            if abs(change) > threshold:
                boundaries.add(day)
                finding('LARGE_OBSERVED_RETURN_REVIEW', day, return_fraction=str(change))
            stale_run = stale_run + 1 if row['numbers']['close'] == prior['numbers']['close'] else 0
            stale_max = max(stale_max, stale_run)
        previous_day = day

    barriers = sorted(set(active_inside + explained_inside + calendar_inside + missing_expected) | invalid_dates)
    windows = []
    current = []
    for day in selected_days:
        if day in barriers:
            if current:
                windows.append(current)
                current = []
            continue
        prior = current[-1] if current else None
        has_barrier = prior is not None and bisect_right(barriers, day) > bisect_right(barriers, prior)
        if current and (has_barrier or day in boundaries):
            windows.append(current)
            current = []
        current.append(day)
    if current:
        windows.append(current)
    candidate_windows = [dict(observed_from=x[0], observed_to=x[-1], observations=len(x),
                              calendar_complete_certified=False,
                              adjusted_return_capability=False) for x in windows]

    source_failed = [sha for sha in source_hashes if context.get('source_integrity', {}).get(sha) is False]
    source_known = context.get('source_integrity_verified') is True or (
        bool(source_hashes) and all(context.get('source_integrity', {}).get(sha) is True for sha in source_hashes))
    integrity_bad = any(counters[k] for k in ('INVALID_SESSION', 'INVALID_SOURCE_HASH', 'PAYLOAD_HASH_MISMATCH', 'INVALID_PAYLOAD', 'DUPLICATE_SOURCE_VERSION'))
    source_state = 'BLOCKED' if integrity_bad or source_failed or conflicts else ('PASS' if source_known and not evidence_unknown else 'REVIEW')
    identity_known = context.get('identity_verified') is True and bool(context.get('identity_evidence')) and not counters['HISTORICAL_ISIN_UNVERIFIED']
    actions_known = context.get('corporate_actions_verified') is True and bool(context.get('action_evidence'))
    calendar_known = context.get('calendar_verified') is True and bool(expected) and not active_inside and not missing_expected and not calendar_inside
    units_known = context.get('units_verified') is True
    ohlcv_state = 'BLOCKED' if counters['INVALID_OHLCV'] or counters['PUBLISHED_QUALITY_FLAGS'] else ('PASS' if selected and units_known else 'REVIEW')
    checks = dict(zip(CHECKS, (
        source_state, 'PASS' if identity_known else 'REVIEW',
        'PASS' if calendar_known else 'REVIEW', ohlcv_state,
        'PASS' if actions_known and None not in bases else 'REVIEW', 'REVIEW')))
    # No automatic research or execution admission. Candidate outputs stay useful
    # for exception prioritisation even if every evidence assertion is supplied.
    blockers = []
    if not identity_known:
        blockers.append('DATED_IDENTITY_NOT_CERTIFIED')
    if not actions_known:
        blockers.append('CORPORATE_ACTION_COVERAGE_NOT_CERTIFIED')
    if not calendar_known:
        blockers.append('CALENDAR_COVERAGE_NOT_CERTIFIED')
    if not units_known:
        blockers.append('HISTORICAL_UNITS_NOT_CERTIFIED')
    if source_state != 'PASS':
        blockers.append('SOURCE_VERSION_CHECK_' + source_state)
    if ohlcv_state != 'PASS':
        blockers.append('OHLCV_CHECK_' + ohlcv_state)
    blockers.append('VERIFIED_WINDOW_RELEASE_NOT_IMPLEMENTED')
    state = 'BLOCKED' if 'BLOCKED' in checks.values() or not selected else 'REVIEW'
    findings.sort(key=lambda x: (x['code'], x.get('session') or '', json.dumps(x, sort_keys=True)))
    return dict(schema='stock-readiness-audit-v1', symbol=symbol,
                observed_from=days[0] if days else None, observed_to=days[-1] if days else None,
                sessions=len(days), selected_structurally_valid_sessions=len(selected),
                source_versions=counters['source_versions'], distinct_sources=len(source_hashes),
                equivalent_extra_versions=counters['equivalent_extra_versions'], source_conflicts=len(conflicts),
                unresolved_gaps=len(active_inside), unresolved_cases_total=len(unresolved),
                explained_availability_cases=len(explained_inside), invalid_dates=len(invalid_dates),
                ohlcv_flags=counters['INVALID_OHLCV'] + counters['PUBLISHED_QUALITY_FLAGS'],
                identity_segments=len(identities), adjustment_bases=sorted(str(x) for x in bases),
                max_repeated_close_observations=stale_max + 1 if selected else 0,
                checks=checks, identity_state=checks['dated_security_identity'],
                actions_state=checks['corporate_actions_and_adjustment_basis'], audit_state=state,
                blocker_codes=sorted(blockers), finding_counts=dict(sorted((k, v) for k, v in counters.items()
                    if k not in ('source_versions', 'equivalent_extra_versions') and v)), findings=findings,
                candidate_observed_windows=candidate_windows, verified_usable_windows=[],
                backtesting_admitted=False, price_repairs_applied=False,
                version_selection='Lexicographically smallest native SHA among equivalent OHLCV/previous-close/WAP/trades/turnover/raw-symbol/ISIN/series/basis versions only; conflicting dates excluded',
                window_qualification='Observed-row structural candidates only; not certified contiguous sessions, adjusted returns or execution inputs')
