"""Price-free clocks over actual observations; no inferred exchange sessions.

Clock readiness describes date metadata only. It does not release a CLOSE,
economic-return, causal, annualization, strategy or execution capability.
"""
import bisect
import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from .data_store import digest, encoded, immutable_write


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def _dates(values):
    result = set()
    for value in values:
        day = value.get('session', value.get('date')) if isinstance(value, dict) else value
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError('Noncanonical date')
        result.add(day)
    return result


def build_date_clocks(observations, reference, start, end, *, series_id,
                      active_cases=(), explained_cases=(), structural_findings=()):
    """Keep every actual date; reference absences never become fabricated bars.

    Observations must contain exactly one date row, with all source hashes
    grouped on it. Ordinal zero and elapsed zero refer to the first actual date.
    Pair intervals are open-left and closed-right so barriers are counted once.
    The reference is expressly source-bounded and cannot certify clock 3.
    """
    _dates([start, end])
    if start > end:
        raise ValueError('Reversed selection')
    rows = list(observations)
    days = [r['session'] for r in rows]
    observed = _dates(days)
    if not days or len(days) != len(observed) or days != sorted(days):
        raise ValueError('Expected unique increasing actual dates')
    if days[0] != start or days[-1] != end:
        raise ValueError('Fixed endpoints must both be actual observations')
    inside = lambda values: sorted(d for d in _dates(values) if start <= d <= end)
    refs = inside(reference['reference_dates'])
    source_refs = _dates(reference['source_observed_reference_dates'])
    ordered_source_refs = sorted(source_refs)
    active = inside(active_cases)
    explained = inside(explained_cases)
    if set(active) & set(explained):
        raise ValueError('Overlapping active and explained cases')
    missing = sorted(set(refs) - observed)
    extra = sorted(observed - set(refs))
    unresolved = inside(reference['unresolved_calendar_dates'])
    conflicts = inside(reference['calendar_closed_observation_conflicts'])
    origin = date.fromisoformat(start)
    date_rows = []
    for ordinal, row in enumerate(rows):
        day = row['session']
        date_rows.append(dict(session=day, observed_close_ordinal=ordinal,
            elapsed_calendar_days=(date.fromisoformat(day) - origin).days,
            source_sha256=sorted(set(row.get('source_sha256', []))),
            reference_observed=day in source_refs,
            scheduled_special_open=day in reference['scheduled_special_open_dates'],
            certified_exchange_session_ordinal=None))
    pairs = []
    for ordinal, (left, right) in enumerate(zip(days, days[1:])):
        between = lambda values: [d for d in values if left < d <= right]
        pairs.append(dict(left_session=left, right_session=right,
            left_observed_close_ordinal=ordinal, right_observed_close_ordinal=ordinal + 1,
            observed_close_steps=1,
            elapsed_calendar_days=(date.fromisoformat(right) - date.fromisoformat(left)).days,
            source_observed_reference_steps=bisect.bisect_right(ordered_source_refs, right) - bisect.bisect_right(ordered_source_refs, left),
            scheduled_or_observed_reference_steps=bisect.bisect_right(refs, right) - bisect.bisect_right(refs, left),
            missing_reference_dates=between(missing), unresolved_calendar_dates=between(unresolved),
            calendar_conflict_dates=between(conflicts), active_gap_dates=between(active),
            explained_gap_dates=between(explained), certified_exchange_session_steps=None))
    flags = [dict(session=f['session'], code=f['code']) for f in structural_findings
             if start <= f.get('session', '') <= end]
    summary = dict(schema='daily-return-clock-summary-v1',
        selection=dict(series_id=series_id, start=start, end=end, observations=len(days), pairs=len(pairs),
            rule='All actual observations in the fixed inclusive interval; no price-based or weekday selection'),
        readiness=dict(observed_close_ordinal='READY', elapsed_calendar_days='READY', certified_exchange_session='REVIEW'),
        source_bounded_reference_coverage='PASS' if not (missing or extra or conflicts) else 'REVIEW',
        reference_dates=len(refs), missing_reference_dates=missing, extra_observed_dates=extra,
        active_gap_dates=active, explained_gap_dates=explained,
        unresolved_calendar_dates=unresolved, calendar_conflict_dates=conflicts,
        structural_flags=flags, structural_flag_counts=dict(Counter(f['code'] for f in flags)),
        elapsed_calendar_days=(date.fromisoformat(end) - origin).days,
        observed_weekend_dates=[d for d in days if date.fromisoformat(d).weekday() >= 5],
        calendar_complete_certified=False, annualization_basis=None,
        return_values_computed=False, synthetic_observations=0, price_repairs_applied=False,
        backtesting_admitted=False,
        limits=['Clock 1 counts actual observed-close steps, including special/weekend trading.',
                'Clock 2 counts elapsed civil calendar days; no year-length or annualization convention is selected.',
                'Clock 3 remains REVIEW: annual notices and observed references are not an exhaustive session certificate.',
                'Reference coverage does not resolve an absent date as a holiday or certify undisclosed sessions.',
                'Clock readiness is date metadata only; CLOSE, units, claims and causal/execution capabilities are separate.'])
    return summary, date_rows, pairs


def build_frozen_clock(project, output, *, start='2007-01-02', end='2019-12-31', series_id='NSE:RELIANCE'):
    root = Path(project).resolve()
    snap = root / 'outputs/universe-readiness-20261215/snapshot'
    load = lambda p: json.loads(p.read_text())
    manifest = load(snap / 'manifest.json')
    inventory = load(snap / 'evidence_inventory.json')
    if file_hash(manifest['database_path']) != manifest['database_sha256']:
        raise ValueError('Frozen database changed')
    if digest(encoded(inventory)) != manifest['evidence_inventory_hash']:
        raise ValueError('Frozen evidence inventory changed')
    ref_path = root / 'outputs/bulk-evidence-20261215/calendar/reference_calendar.json'
    audit_path = root / 'outputs/universe-readiness-20261215/audit/results.json'
    ref = load(ref_path)
    if ref['snapshot_id'] != manifest['snapshot_id']:
        raise ValueError('Calendar belongs to different snapshot')
    if ref['calendar_evidence_hash'] != inventory['shared']['calendar_evidence_hash']:
        raise ValueError('Calendar registry dependency mismatch')
    symbol = series_id.split(':', 1)[1]
    ctx = inventory['contexts'][symbol]
    grouped = defaultdict(list)
    connection = sqlite3.connect(Path(manifest['database_path']).as_uri() + '?mode=ro&immutable=1', uri=True)
    try:
        for session, sha in connection.execute('select session,sha from observations where series_id=? and session between ? and ? order by session,sha', (series_id, start, end)):
            grouped[session].append(sha)
    finally:
        connection.close()
    audit = next(r['result'] for r in load(audit_path) if r['symbol'] == symbol)
    summary, rows, pairs = build_date_clocks(
        [dict(session=d, source_sha256=shas) for d, shas in grouped.items()], ref, start, end,
        series_id=series_id, active_cases=ctx['active_cases'], explained_cases=ctx['explained_cases'],
        structural_findings=audit['findings'])
    dependencies = [snap / 'manifest.json', snap / 'evidence_inventory.json', ref_path, audit_path,
                    Path(__file__).resolve()]
    summary['evidence_hashes'] = {str(p.relative_to(root)): file_hash(p) for p in dependencies}
    summary['database_sha256'] = manifest['database_sha256']
    summary['snapshot_id'] = manifest['snapshot_id']
    summary['observation_date_sources_sha256'] = digest(encoded(rows))
    summary['clock_checks'] = dict(ordinals_contiguous=all(r['observed_close_ordinal'] == i for i, r in enumerate(rows)),
        pair_elapsed_days_telescope=sum(p['elapsed_calendar_days'] for p in pairs) == summary['elapsed_calendar_days'],
        pair_count_matches=len(pairs) == len(rows) - 1)
    for name, obj in [('summary.json', summary), ('date_clock_rows.json', rows), ('pair_clock_metadata.json', pairs)]:
        immutable_write(Path(output) / name, encoded(obj))
    return summary


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, default=Path.cwd())
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build_frozen_clock(args.project, args.output), indent=2))
