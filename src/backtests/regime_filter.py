"""Causal entry-only Nifty 50 close > SMA200 exploratory regime condition.

Uses only preserved benchmark closes. No interpolation, market label backfill,
regime optimization, stock-price changes, or historical publication certification.
"""
from collections import deque, Counter
from datetime import date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import hashlib
import json

PERIOD = 200
CONDITION = 'PREVIOUS_COMPLETED_NIFTY50_CLOSE_STRICTLY_ABOVE_200_OBSERVED_CLOSE_SMA'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _dates(values):
    values = list(values)
    if values != sorted(set(values)) or any(not isinstance(d, str) or date.fromisoformat(d).isoformat() != d for d in values):
        raise ValueError('Unique ordered canonical dates required')
    return values


def build_benchmark(rows):
    """Derive exact rolling values through each source date, inclusive of it.

    The caller must lag these close-time observations before entering a trade.
    A record with fewer than 200 source observations is UNKNOWN, not bearish.
    """
    rows = list(rows)
    _dates(r['session'] for r in rows)
    total = Fraction(0)
    window = deque()
    by_session = {}
    for row in rows:
        close = Decimal(row['close'])
        if not close.is_finite() or close <= 0 or row.get('all_version_closes_agree') is False:
            raise ValueError('Conflicted or invalid benchmark CLOSE cannot generate a regime')
        value = Fraction(close)
        window.append(value)
        total += value
        if len(window) > PERIOD:
            total -= window.popleft()
        observed = len(window)
        if observed < PERIOD:
            state, allowed, reason = 'UNKNOWN', False, 'BENCHMARK_WARMUP_LT_200'
            average = None
        else:
            average = total / PERIOD
            allowed = value > average
            state = 'BULLISH' if allowed else 'NOT_BULLISH'
            reason = 'CLOSE_ABOVE_SMA200' if allowed else 'CLOSE_NOT_ABOVE_SMA200'
        by_session[row['session']] = {
            'state': state, 'allowed': allowed, 'reason': reason,
            'close': row['close'], 'observations': observed,
            'sma200_numerator': average.numerator if average is not None else None,
            'sma200_denominator': average.denominator if average is not None else None,
            'source_refs': row.get('source_refs', []),
        }
    return {'condition': CONDITION, 'by_session': by_session,
            'summary': {'source_dates': len(rows), 'source_from': rows[0]['session'] if rows else None,
                        'source_through': rows[-1]['session'] if rows else None,
                        'states': dict(Counter(v['state'] for v in by_session.values())),
                        'historical_publication_certified': False}}


def load_benchmark(project_root):
    root = Path(project_root)
    profile_path = root / 'config/research/benchmark_nifty50_v1.json'
    profile = json.loads(profile_path.read_text())
    candidate_path = root / profile['candidate_path']
    if sha(candidate_path) != profile['candidate_sha256']:
        raise ValueError('Benchmark candidate no longer matches its source-bound profile')
    candidate = json.loads(candidate_path.read_text())
    if candidate.get('schema') != 'SOURCE_BOUND_NIFTY50_CLOSE_CANDIDATES_V1':
        raise ValueError('Unexpected benchmark source schema')
    result = build_benchmark(candidate['rows'])
    if result['summary']['source_dates'] != profile['distinct_dates']:
        raise ValueError('Benchmark source-date count mismatch')
    result['provenance'] = {
        'profile_path': str(profile_path.relative_to(root)), 'profile_sha256': sha(profile_path),
        'candidate_path': str(candidate_path.relative_to(root)), 'candidate_sha256': sha(candidate_path),
        'price_basis': profile['price_basis'], 'historical_publication_certified': False,
        'strict_execution_admitted': False, 'interpolation_or_forward_fill': False,
        'source_refs_retained_per_observation': True,
    }
    return result


def eligibility(stock_dates, benchmark):
    """Map entry-day dates to the regime known at the previous stock close.

    An exact previous observed stock session must exist in benchmark inputs.
    Future/current entry-day benchmark information cannot alter this gate.
    UNKNOWN prevents entry and is distinct from a known non-bullish condition.
    Existing exits must never be disabled by this entry-only helper.
    """
    stock_dates = _dates(stock_dates)
    by_session = benchmark['by_session']
    gates = {}
    for i, day in enumerate(stock_dates):
        source_session = stock_dates[i-1] if i else None
        row = by_session.get(source_session)
        if row is None:
            gates[day] = {
                'allowed': False, 'state': 'UNKNOWN',
                'reason': 'NO_PREVIOUS_STOCK_CLOSE' if i == 0 else 'EXACT_PREVIOUS_BENCHMARK_CLOSE_UNAVAILABLE',
                'source_session': source_session,
            }
        else:
            gates[day] = {**row, 'source_session': source_session}
            if source_session >= day:
                raise ValueError('Regime source must precede entry date')
    return gates
