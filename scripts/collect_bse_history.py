"""Collect separate BSE histories for exact-ISIN-linked NIFTY 500 members."""
import argparse
from datetime import date, datetime, timedelta
import fcntl
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.stock_history_scope import STOCK_START
from backtests.bse_collection import BSEHTTP, MASTER_URL, YEARS_URL, available_years, map_master, history_url, price_rows, pending_batch, collection_end
from backtests.public_collection import Warehouse
from backtests.bse_mapping_evidence import supplement_mappings
from backtests.data_store import atomic_json, digest, encoded, utc_now


def collect(w, http, symbols, end, output, refresh=False, progress=None):
    snapshots = [json.loads(r[0]) for r in w.db.execute("SELECT metadata FROM snapshots WHERE kind='nifty500'")]
    if not snapshots:
        raise ValueError('Collect official NIFTY membership first')
    membership = max(snapshots, key=lambda s:s['observed_at_utc'])
    master = http.get(MASTER_URL, refresh=refresh); years_capture = http.get(YEARS_URL, refresh=refresh)
    master_body = w.sources.read_capture(master); years_body = w.sources.read_capture(years_capture)
    w.source(master, body=master_body); w.source(years_capture, body=years_body)
    mappings, reviews = map_master(master_body, membership['members'])
    mappings, reviews, supplemental = supplement_mappings(w.root, membership['members'], mappings, reviews)
    for item in supplemental:
        w.source(item['capture'], path=item['path'])
    years = [y for y in available_years(years_body) if y>=int(STOCK_START[:4])]
    plan = dict(master_sha256=master['sha256'], years_sha256=years_capture['sha256'],
        membership_snapshot=membership['snapshot_id'], available_years=years, mappings=mappings, reviews=reviews,
        supplemental_identity_sources=supplemental)
    plan_id = digest(encoded(plan))
    w.db.execute('INSERT OR IGNORE INTO snapshots VALUES(?,?,?)', (plan_id, 'bse_current_isin_mapping', json.dumps(plan, sort_keys=True)))
    w.db.commit(); atomic_json(output / 'mapping_plan.json', dict(plan_id=plan_id, **plan))
    selected = [r for r in mappings if r['nse_symbol'] in symbols]
    order = list(symbols) if isinstance(symbols, (list, tuple)) else sorted(symbols)
    rank = {symbol:index for index,symbol in enumerate(order)}
    selected.sort(key=lambda r:rank[r['nse_symbol']])
    unmatched = sorted(set(symbols) - {r['nse_symbol'] for r in selected})
    if unmatched:
        raise ValueError('Selected symbols lack unique BSE ISIN mapping: ' + ', '.join(unmatched))
    result = dict(plan_id=plan_id, requested_symbols=sorted(symbols), window_results=[], failures=[],
        mapping_count=len(mappings), mapping_reviews=reviews, inserted_source_versions=0,
        scope='Separate BSE quotes, no NSE gap filling or adjusted economic continuity claim')
    jobs = [(m, year) for m in selected for year in years if year <= int(end[:4])]
    for index, (mapping, year) in enumerate(jobs):
        sid = 'BSE:' + mapping['bse_code']
        start = f'{year}-01-01'; last = min(f'{year}-12-31', end)
        url = history_url(mapping['bse_code'], start, last)
        receipt = 'bse-raw-csv-v2-' + mapping['bse_code'] + '-' + start + '-' + last
        conflicts = []
        try:
            capture = http.get(url, refresh=refresh); body = w.sources.read_capture(capture)
            w.source(capture, body=body)
            with w.db:
                w.register(sid, asset_class='equity_alternate_exchange', exchange='BSE', symbol=mapping['nse_symbol'],
                    bse_code=mapping['bse_code'], name=mapping['name'], isin=mapping['isin'], frequency='daily', currency='INR',
                    unit=mapping.get('unit', 'INR per share'), provider='BSE official price CSV', related_nse_series='NSE:' + mapping['nse_symbol'],
                    price_basis='BSE_reported_unadjusted', identity_basis=mapping['mapping_basis'],
                    raw_symbol_basis=mapping.get('raw_symbol_basis', 'current_BSE_master_ticker_not_a_price_CSV_field'),
                    instrument_type=mapping.get('instrument_type', 'equity'),
                    identity_source_sha256=mapping.get('mapping_source_sha256'), identity_session=mapping.get('mapping_session'))
                if w.done(capture['sha256'], receipt):
                    status = 'CACHED_ZERO_BYTES_REQUIRES_REVIEW' if not body else 'CACHED_IMPORTED'; n = 0
                else:
                    # Parse whole response before inserting: no partial acceptance of wrong/truncated schema.
                    rows = list(price_rows(body, start, last, conflicts)) if body else []; n = 0
                    if mapping.get('observation_identity_status'):
                        for _, _, payload in rows:
                            payload['identity_status'] = mapping['observation_identity_status']
                        for conflict in conflicts:
                            for payload in conflict['source_rows']:
                                payload['identity_status'] = mapping['observation_identity_status']
                    for conflict in conflicts:
                        w.issue(capture['sha256'], 'BSE_CONFLICTING_DATE', dict(series_id=sid, **conflict))
                    for day, value, payload in rows:
                        n += w.add(sid, day, capture['sha256'], value, **payload,
                            raw_symbol=mapping['bse_symbol'], raw_isin=None, bse_code=mapping['bse_code'])
                    w.receipt(capture['sha256'], receipt, n)
                    status = ('IMPORTED' if rows else 'RETURNED_EMPTY_NOT_CERTIFIED_NONTRADING') if body else 'RETURNED_ZERO_BYTES_REQUIRES_REVIEW'
            result['inserted_source_versions'] += n
            result['window_results'].append(dict(symbol=mapping['nse_symbol'], bse_code=mapping['bse_code'],
                start=start, end=last, source_sha256=capture['sha256'], capture_id=capture['capture_id'], status=status, inserted=n))
            if conflicts:
                result['window_results'][-1]['quarantined_dates'] = [r['session'] for r in conflicts]
        except Exception as error:
            w.db.rollback(); result['failures'].append(dict(symbol=mapping['nse_symbol'], start=start, end=last, url=url, error=str(error)))
            # Stop on network/refusal errors; malformed captured windows remain available for review.
            from backtests.market_provider import SourceError
            if isinstance(error, SourceError) and ('HTTP' in str(error) or 'unavailable' in str(error)):
                break
        if progress:
            progress(index + 1, len(jobs), mapping['nse_symbol'], result['inserted_source_versions'])
        atomic_json(output / 'collection_result.json', result)
    atomic_json(output / 'collection_result.json', dict(result, finished_at_utc=utc_now()))
    atomic_json(w.root / 'coverage.json', w.summary())
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT / 'data/public_collection')
    p.add_argument('--output', type=Path, help='Run artifact folder; defaults to a new timestamped folder')
    selection = p.add_mutually_exclusive_group()
    selection.add_argument('--symbols')
    selection.add_argument('--next-uncollected', type=int, metavar='N', help='Resume partial batches and select the next N exact-mapped histories')
    p.add_argument('--end', help='Through date; queued batches reuse the saved backfill cutoff unless overridden')
    p.add_argument('--refresh', action='store_true'); args = p.parse_args()
    if args.output is None:
        args.output = ROOT / 'outputs' / ('bse-collection-' + datetime.now(ZoneInfo('UTC')).strftime('%Y%m%dT%H%M%S_%fZ'))
    lock = (args.root / 'collector.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        p.error('Another collector is running')
    w = Warehouse(args.root)
    started = utc_now()
    def progress(n, total, symbol, inserted):
        status = dict(status='RUNNING', phase='bse_separate_history', scope='public_data_collection_only',
            started_at_utc=started, updated_at_utc=utc_now(), windows_done=n, windows_total=total,
            symbol=symbol, inserted_source_versions=inserted)
        atomic_json(w.root / 'collection_status.json', status); print(json.dumps(status), flush=True)
    try:
        backfill_path = w.root / 'bse_backfill_plan.json'
        saved = json.loads(backfill_path.read_text()) if backfill_path.exists() else {}
        args.end = collection_end(args.end, saved.get('requested_through'),
            datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat(), args.next_uncollected is not None)
        http = BSEHTTP(w.sources)
        if args.next_uncollected is not None:
            snapshots = [json.loads(r[0]) for r in w.db.execute("SELECT metadata FROM snapshots WHERE kind='nifty500'")]
            if not snapshots:
                raise ValueError('Collect official NIFTY membership first')
            membership = max(snapshots, key=lambda s:s['observed_at_utc'])
            master = http.get(MASTER_URL); years_capture = http.get(YEARS_URL)
            mappings, reviews = map_master(w.sources.read_capture(master), membership['members'])
            mappings, _, _ = supplement_mappings(w.root, membership['members'], mappings, reviews)
            years = [y for y in available_years(w.sources.read_capture(years_capture)) if y>=int(STOCK_START[:4])]
            coverage_path = w.root / 'coverage_audit.json'
            audit = json.loads(coverage_path.read_text()) if coverage_path.exists() else dict(coverage=[])
            gaps = {r['symbol']:r['missing_within_observed_span'] for r in audit['coverage']}
            batch = pending_batch(mappings, years, args.end, {r[0] for r in w.db.execute('SELECT parser FROM receipts')}, gaps, args.next_uncollected)
            atomic_json(args.output / 'batch_plan.json', dict(batch, requested_through=args.end,
                membership_snapshot=membership['snapshot_id'], master_sha256=master['sha256'], years_sha256=years_capture['sha256']))
            atomic_json(backfill_path, dict(schema='bse-backfill-plan-v1', requested_through=args.end,
                membership_snapshot=membership['snapshot_id'], updated_at_utc=utc_now(),
                scope='Fixed horizon for queued historical collection; --end explicitly changes the horizon'))
            symbols = batch['selected_symbols']
            if not symbols:
                raise ValueError('All exact-mapped download windows already attempted; source/identity review remains separate')
        else:
            symbols = {s.strip().upper() for s in (args.symbols or 'FORCEMOT,BALKRISIND,HSCL,NEULANDLAB,ELECON,GVT&D,FACT,GABRIEL,TIMKEN,HINDZINC,RELIANCE').split(',') if s.strip()}
        result = collect(w, http, symbols,
                         args.end, args.output, args.refresh, progress)
        atomic_json(w.root / 'collection_status.json', dict(status='COMPLETED_WITH_COVERAGE_REVIEW' if not result['failures'] else 'STOPPED_WITH_SOURCE_REVIEW',
            phase='bse_separate_history_complete', scope='public_data_collection_only', started_at_utc=started,
            finished_at_utc=utc_now(), requested_through=args.end, inserted_source_versions=result['inserted_source_versions'],
            failures=result['failures']))
        print(json.dumps({k:v for k,v in result.items() if k not in ('window_results','mapping_reviews')}, indent=2))
    except Exception as error:
        w.db.rollback()
        atomic_json(w.root / 'collection_status.json', dict(status='FAILED', phase='bse_separate_history',
            scope='public_data_collection_only', started_at_utc=started, finished_at_utc=utc_now(), error=str(error)))
        raise
    finally:
        w.db.close(); lock.close()


if __name__ == '__main__':
    main()
