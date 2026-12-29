"""Retry known ordinary moved-page exceptions once and preserve parent batch evidence."""
import argparse
import fcntl
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from backtests.bse_collection import BSEHTTP
from backtests.bse_recovery import ordinary_moved_page, reusable_price_response, merge_attempts
from backtests.data_store import atomic_json, digest, utc_now
from backtests.public_collection import Warehouse
from collect_bse_history import collect


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT/'data/public_collection')
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    original = json.loads(args.manifest.read_text())
    plan_path = args.manifest.parent/'batch_plan.json'
    if not plan_path.exists():
        p.error('Original batch_plan.json is required to preserve the request cutoff')
    end = json.loads(plan_path.read_text())['requested_through']
    lock = (args.root/'collector.lock').open('a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        p.error('Another collector is running')
    w = Warehouse(args.root)
    try:
        evidence = []; symbols = set()
        for failure in original['failures']:
            capture = w.sources.cached(failure['url'])
            body = w.sources.read_capture(capture) if capture else None
            moved = ordinary_moved_page(failure, capture)
            if moved or reusable_price_response(failure, capture, body):
                evidence.append(dict(failure=failure, original_capture=capture,
                    action='ordinary_moved_page_retry' if moved else 'reuse_valid_cached_response')); symbols.add(failure['symbol'])
        atomic_json(args.output/'original_source_exceptions.json', dict(attempts=evidence))
        if symbols:
            recovery = collect(w, BSEHTTP(w.sources), symbols, end, args.output/'recovery')
        else:
            recovery = dict(window_results=[], failures=[], inserted_source_versions=0)
        for item in evidence:
            later = w.sources.cached(item['failure']['url'])
            w.sources.read_capture(later); item['later_capture'] = later
        atomic_json(args.output/'source_retry_evidence.json', dict(attempts=evidence,
            scope='One ordinary same-URL attempt for each known moved-page cache; HTTP refusals are not retried'))
        result = merge_attempts(original, recovery)
        parents = [args.manifest]
        if symbols:
            parents.append(args.output/'recovery/collection_result.json')
        result.update(parent_manifests=[dict(path=str(path.resolve()),sha256=digest(path.read_bytes())) for path in parents],
                      resolution_finished_at_utc=utc_now())
        atomic_json(args.output/'resolved_manifest.json', result)
        atomic_json(w.root/'collection_status.json', dict(status='COMPLETED_WITH_COVERAGE_REVIEW' if not result['failures'] else 'STOPPED_WITH_SOURCE_REVIEW',
            phase='bse_source_review_complete', scope='public_data_collection_only', requested_through=end,
            finished_at_utc=utc_now(), inserted_source_versions=result['inserted_source_versions'], failures=result['failures']))
        print(json.dumps(dict(symbols_retried=sorted(symbols), windows=len(result['window_results']),
            inserted_source_versions=result['inserted_source_versions'], unresolved_failures=result['failures']), indent=2))
    finally:
        w.db.close(); lock.close()


if __name__ == '__main__':
    main()
