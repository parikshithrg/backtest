"""Read-only coverage comparison; never imports/splices BSE prices into NSE."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.collection_reader import connect
from backtests.cross_exchange_coverage import compare, verified_links
from backtests.data_store import atomic_json, utc_now


def fingerprint(connection):
    h = hashlib.sha256()
    n = 0
    for row in connection.execute('SELECT series_id,session,sha,payload_hash FROM observations ORDER BY series_id,session,sha'):
        h.update(json.dumps(row, separators=(',', ':')).encode() + b'\n')
        n += 1
    return dict(source_versions=n, sha256=h.hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT / 'data/public_collection')
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    if args.output.exists():
        raise ValueError('Use a new output directory to preserve prior evidence')
    c = connect(args.root)
    try:
        c.execute('BEGIN')
        before = fingerprint(c)
        metadata = {sid: json.loads(raw) for sid, raw in c.execute('SELECT id,metadata FROM series')}
        links = verified_links(metadata)
        nse_dates = defaultdict(list)
        for sid, session in c.execute("SELECT DISTINCT series_id,session FROM observations WHERE series_id LIKE 'NSE:%' ORDER BY series_id,session"):
            nse_dates[sid].append(session)
        reference = sorted({d for values in nse_dates.values() for d in values})
        quarantined = defaultdict(set)
        for raw, in c.execute("SELECT detail FROM issues WHERE code='BSE_CONFLICTING_DATE'"):
            row = json.loads(raw)
            quarantined[row['series_id']].add(row['session'])
        results = []; gaps = []; totals = Counter()
        for sid, meta in sorted(metadata.items()):
            if not sid.startswith('NSE:') or meta.get('asset_class') != 'equity':
                continue
            bse_sid = links.get(sid)
            versions = defaultdict(list) if bse_sid else None
            if bse_sid:
                for session, sha, raw in c.execute('SELECT session,sha,payload FROM observations WHERE series_id=? ORDER BY session,sha', (bse_sid,)):
                    row = json.loads(raw); row['source_sha256'] = sha
                    versions[session].append(row)
            result = compare(meta['symbol'], nse_dates[sid], reference, versions, quarantined[bse_sid])
            result.update(nse_series_id=sid, bse_series_id=bse_sid,
                current_isin=meta.get('isin'), mapping_basis=metadata.get(bse_sid, {}).get('identity_basis', metadata.get(bse_sid, {}).get('mapping_basis')))
            gaps.extend(result.pop('gaps')); totals.update(result['gap_counts']); results.append(result)
        after = fingerprint(c)
        assert before == after, 'Observation fingerprint changed'
    finally:
        c.close()
    report = dict(generated_at_utc=utc_now(), scope='Separate-exchange collection availability only',
        reference_basis='Union of observed NSE security dates, not a certified exchange calendar',
        reference_sessions=len(reference), reference_first=reference[0], reference_last=reference[-1],
        nse_records=len(results), mapped_bse_records=len(links),
        internal_nse_absences=len(gaps), gap_counts=dict(totals),
        instruments_with_earlier_bse_quotes=sum(r['earlier_bse_dates'] > 0 for r in results),
        earlier_bse_instrument_dates=sum(r['earlier_bse_dates'] for r in results),
        preserved_observations=before, coverage_certified=False, prices_spliced=False,
        warnings=['BSE presence does not resolve an NSE absence or prove a continuous historical identity.',
                  'No absence is classified as suspension, prelisting or nontrading without dated evidence.',
                  'BSE-only earlier dates use their own exchange calendar and retain all quality/identity limits.'],
        instruments=results)
    args.output.mkdir(parents=True)
    atomic_json(args.output / 'cross_exchange_coverage.json', report)
    atomic_json(args.output / 'gap_evidence.json', dict(gaps=gaps))
    fields=['symbol','nse_first','bse_first','earlier_bse_dates','internal_nse_absences','bse_series_id'] + sorted(totals)
    with (args.output / 'coverage_summary.csv').open('w', newline='') as f:
        writer=csv.DictWriter(f, fieldnames=fields); writer.writeheader()
        for r in sorted(results, key=lambda r:r['internal_nse_absences'], reverse=True):
            writer.writerow({**{k:r[k] for k in fields if k not in totals}, **{k:r['gap_counts'].get(k,0) for k in totals}})
    print(json.dumps({k:v for k,v in report.items() if k != 'instruments'}, indent=2))


if __name__ == '__main__':
    main()
