"""Retain verified raw OHLC anomalies as flagged collection data, never repair them."""
import argparse
from collections import defaultdict
import fcntl
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.data_store import atomic_json, digest, utc_now
from backtests.public_collection import Warehouse, archive_rows


def retain(warehouse, evidence):
    w = warehouse
    members = [r for r in w.summary()['series'] if r.get('asset_class') == 'equity' and r.get('current_constituent', True)]
    member_by_symbol = {r['symbol']: r for r in members}
    allowed = defaultdict(set)
    for gap in evidence['gaps']:
        if gap['classification'] != 'eligible_row_present_requires_review':
            continue
        for candidate in gap['candidates']:
            if (candidate['match_basis'] == 'current_symbol' and candidate['eligible_series']
                    and not candidate['contradictory_current_isin']):
                allowed[candidate['source_sha256']].add((gap['symbol'], gap['session']))
    quarantine = {}
    for sha, detail in w.db.execute("SELECT source,detail FROM issues WHERE code='ROW_QUARANTINED'"):
        row = json.loads(detail)
        if row.get('error') == 'Invalid OHLC range':
            quarantine[sha, row.get('series'), row.get('session')] = row.get('raw_values')
    result = dict(inserted_source_versions=0, added_distinct_sessions=0, retained=[], skipped=[], failures=[])
    for sha, keys in sorted(allowed.items()):
        try:
            record = w.db.execute('SELECT path FROM sources WHERE sha=?', (sha,)).fetchone()
            if not record:
                raise ValueError('Missing registered raw source')
            body = Path(record[0]).read_bytes()
            if digest(body) != sha:
                raise ValueError('Raw checksum mismatch')
            subset = [member_by_symbol[s] for s in sorted({s for s, _ in keys})]
            with w.db:
                for sid, day, value, payload in archive_rows(body, subset, max(day for _, day in keys)):
                    symbol = sid.removeprefix('NSE:')
                    if (symbol, day) not in keys:
                        continue
                    raw = quarantine.get((sha, sid, day))
                    if raw is None or raw != payload:
                        result['skipped'].append(dict(series_id=sid, session=day, source=sha,
                            reason='No exact original OHLC-range quarantine evidence'))
                        continue
                    prior = w.db.execute('SELECT 1 FROM observations WHERE series_id=? AND session=? LIMIT 1', (sid, day)).fetchone()
                    own = w.db.execute('SELECT 1 FROM observations WHERE series_id=? AND session=? AND sha=?', (sid, day, sha)).fetchone()
                    if own:
                        continue
                    # Preserve pre-existing observations; no extra alternate quote is needed here.
                    if prior:
                        continue
                    count = w.add(sid, day, sha, value, **payload)
                    result['inserted_source_versions'] += count
                    result['added_distinct_sessions'] += count
                    if count:
                        result['retained'].append(dict(series_id=sid, session=day, source=sha,
                            quality_flag='OHLC_RANGE_INCONSISTENCY'))
        except Exception as error:
            # Failed source transaction must not contribute to reported retained totals.
            rejected = [r for r in result['retained'] if r['source'] == sha]
            result['retained'] = [r for r in result['retained'] if r['source'] != sha]
            result['inserted_source_versions'] -= len(rejected)
            result['added_distinct_sessions'] -= len(rejected)
            result['failures'].append(dict(source=sha, error=str(error)))
    result.update(generated_at_utc=utc_now(), scope='Raw anomaly retention only, not corrected or admitted OHLC data')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT / 'data/public_collection')
    parser.add_argument('--evidence', type=Path, default=ROOT / 'outputs/gap-evidence-v1/gap_evidence.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/gap-evidence-v1/quarantine_retention.json')
    args = parser.parse_args()
    evidence = json.loads(args.evidence.read_text())
    lock = (args.root / 'collector.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        parser.error('Another collector is running')
    w = Warehouse(args.root)
    try:
        result = retain(w, evidence)
        result['evidence_sha256'] = digest(args.evidence.read_bytes())
        atomic_json(args.output, result)
        atomic_json(args.root / 'coverage.json', w.summary())
    finally:
        w.db.close(); lock.close()
    print(json.dumps({k: v for k, v in result.items() if k != 'retained'}, indent=2))


if __name__ == '__main__':
    main()
