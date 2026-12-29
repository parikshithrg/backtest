"""Read-only archive evidence for absent observations, not inferred prices."""
from collections import defaultdict
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import zipfile


def session_date(value):
    for fmt in ('%Y-%m-%d', '%d-%b-%Y', '%d-%b-%y'):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError('Unrecognised archive date')


def requested_gaps(coverage, reference):
    """Expand intervals against observed reference dates, never calendar days."""
    result = {}
    for row in coverage:
        for interval in row['missing_intervals']:
            for day in reference:
                if interval['start'] <= day <= interval['end']:
                    result[row['symbol'], day] = dict(symbol=row['symbol'], session=day,
                        candidates=[], verified_archives=[], failed_archives=[])
    return result


def row_candidates(row, day, members, links, known_isins=None):
    raw_symbol = row.get('TckrSymb') or row.get('SYMBOL')
    raw_isin = row.get('ISIN') or row.get('ISINCODE') or ''
    series = row.get('SctySrs') or row.get('SERIES')
    by_symbol = {m['symbol']: m for m in members}
    by_isin = {m['isin']: m for m in members if m.get('isin')}
    known_isins = known_isins if known_isins is not None else {isin: m['symbol'] for isin, m in by_isin.items()}
    hits = {}
    if raw_symbol in by_symbol:
        hits[raw_symbol] = 'current_symbol'
    for link in links:
        if link['old'] == raw_symbol:
            valid = (not link['valid_from'] or day >= link['valid_from']) and day < link['valid_before']
            target = link['current']
            if target not in hits or valid:
                hits[target] = 'dated_alias' if valid else 'out_of_interval_alias'
    if raw_isin in by_isin:
        hits.setdefault(by_isin[raw_isin]['symbol'], 'current_isin_only')
    for target, basis in hits.items():
        member = by_symbol.get(target)
        if member is None:
            continue
        contradiction = raw_isin in known_isins and known_isins[raw_isin] != target
        eligible = series in {'EQ', 'BE', 'BZ', 'SM', 'ST', member.get('series', 'EQ')}
        yield target, dict(raw_symbol=raw_symbol, raw_isin=raw_isin, trading_series=series,
            match_basis=basis, contradictory_current_isin=contradiction,
            eligible_series=eligible, close=row.get('ClsPric') or row.get('CLOSE'))


def classify(gap):
    candidates = gap['candidates']
    admissible = [r for r in candidates if r['match_basis'] in ('current_symbol', 'dated_alias')
                  and not r['contradictory_current_isin']]
    if any(r['eligible_series'] for r in admissible):
        return 'eligible_row_present_requires_review'
    if admissible:
        return 'noneligible_series_row_present'
    if candidates:
        return 'identity_candidate_only_requires_review'
    if gap['failed_archives']:
        return 'source_review_required'
    if gap['verified_archives']:
        return 'no_matching_row_in_verified_archive'
    return 'no_verified_archive_for_reference_date'


def inspect_archive(body, expected_days, requests, members, links, sha, known_isins=None):
    """Check actual row dates; archive filenames alone never establish a date."""
    observed = set()
    names_of_interest = {m['symbol'] for m in members} | {l['old'] for l in links}
    isins_of_interest = {m['isin'] for m in members if m.get('isin')}
    # Only relevant target names/ISINs are inspected, but all row dates are checked.
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        names = [n for n in archive.namelist() if n.lower().endswith('.csv')]
        if len(names) != 1:
            raise ValueError('Expected one CSV in archive')
        with archive.open(names[0]) as handle:
            reader = csv.DictReader(io.TextIOWrapper(handle, encoding='utf-8-sig', newline=''))
            fields = set(reader.fieldnames or ())
            if not ({'SYMBOL','TIMESTAMP','CLOSE'} <= fields or {'TckrSymb','TradDt','ClsPric'} <= fields):
                raise ValueError('Unrecognised archive schema')
            parsed_dates = {}
            for raw in reader:
                row = {k.strip(): v.strip() for k, v in raw.items() if k is not None and v is not None}
                value = row.get('TradDt') or row.get('TIMESTAMP')
                if value not in parsed_dates:
                    parsed_dates[value] = session_date(value)
                day = parsed_dates[value]
                if day not in expected_days:
                    raise ValueError('Archive contains unexpected row date: ' + day)
                observed.add(day)
                if ((row.get('TckrSymb') or row.get('SYMBOL')) not in names_of_interest
                        and (row.get('ISIN') or row.get('ISINCODE') or '') not in isins_of_interest):
                    continue
                for target, candidate in row_candidates(row, day, members, links, known_isins):
                    if (target, day) in requests:
                        candidate.update(source_sha256=sha)
                        requests[target, day]['candidates'].append(candidate)
    if observed != set(expected_days):
        raise ValueError('Archive did not contain all registered source dates')
    return observed


def investigate(connection, coverage, summary, plan, progress=None):
    reference = [r[0] for r in connection.execute(
        "SELECT DISTINCT session FROM observations WHERE series_id LIKE 'NSE:%' ORDER BY session")]
    requests = requested_gaps(coverage['coverage'], reference)
    wanted = {day for _, day in requests}
    members = [r for r in summary['series'] if r.get('asset_class') == 'equity' and r.get('current_constituent', True)]
    known_isins = {m['isin']: m['symbol'] for m in members if m.get('isin')}
    active_symbols = {symbol for symbol, _ in requests}
    members = [m for m in members if m['symbol'] in active_symbols]
    links = [l for l in plan['links'] if l['current'] in active_symbols]
    by_day = defaultdict(list)
    for (_, day), gap in requests.items():
        by_day[day].append(gap)
    sources = []
    for sha, path, metadata, first, last in connection.execute('''
        SELECT s.sha,s.path,s.metadata,MIN(o.session),MAX(o.session)
        FROM sources s JOIN observations o ON s.sha=o.sha
        WHERE o.series_id LIKE 'NSE:%' GROUP BY s.sha'''):
        url = json.loads(metadata).get('url', '')
        if 'bhav.csv.zip' not in url and 'BhavCopy_NSE_CM' not in url:
            continue
        if first in wanted or last in wanted:
            sources.append((sha, path, url, first, last))
    checked = []; failures = []
    for index, (sha, path, url, first, last) in enumerate(sources):
        days = {first, last}
        try:
            body = Path(path).read_bytes()
            if hashlib.sha256(body).hexdigest() != sha:
                raise ValueError('Source checksum mismatch')
            # Roll back candidate additions if any later row invalidates this archive.
            lengths = {id(g): len(g['candidates']) for day in days for g in by_day[day]}
            try:
                inspect_archive(body, days, requests, members, links, sha, known_isins)
            except Exception:
                for day in days:
                    for gap in by_day[day]:
                        del gap['candidates'][lengths[id(gap)]:]
                raise
            for day in days:
                for gap in by_day[day]:
                    gap['verified_archives'].append(sha)
            checked.append(dict(sha256=sha, path=path, url=url, sessions=sorted(days)))
        except Exception as error:
            failures.append(dict(sha256=sha, error=str(error)))
            for day in days:
                for gap in by_day[day]:
                    gap['failed_archives'].append(sha)
        if progress and index % 250 == 0:
            progress(index + 1, len(sources))
    totals = defaultdict(int); per_symbol = {}
    for key in sorted(requests):
        gap = requests[key]; status = classify(gap); gap['classification'] = status
        totals[status] += 1
        counts = per_symbol.setdefault(gap['symbol'], defaultdict(int)); counts[status] += 1
    return dict(scope='Read-only gap evidence; no inferred prices or certified trading calendar',
        reference_basis=coverage['reference_basis'], gaps_checked=len(requests),
        archives_verified=len(checked), source_failures=failures, counts=dict(totals),
        per_symbol=per_symbol, archives=checked, gaps=[requests[k] for k in sorted(requests)])
