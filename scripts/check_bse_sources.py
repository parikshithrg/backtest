"""Check annual-window coverage and separately published BSE bhavcopy quotes."""
import argparse
import csv
from decimal import Decimal
import io
import json
from pathlib import Path
import sqlite3
import sys
import zipfile
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.bse_collection import BSEHTTP, history_url, price_rows
from backtests.data_store import DatasetStore, atomic_json


def canonical_conflicts(reviews):
    """Compare every dated variant by value, independently of CSV row order."""
    return sorted((r['session'], sorted(json.dumps(v, sort_keys=True) for v in r['source_rows']))
                  for r in reviews)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT / 'data/public_collection')
    p.add_argument('--manifest', type=Path, default=ROOT / 'outputs/bse-history-v3/collection_result.json')
    p.add_argument('--output', type=Path, default=ROOT / 'outputs/bse-history-v3/source_comparisons.json')
    args = p.parse_args(); manifest = json.loads(args.manifest.read_text())
    store = DatasetStore(args.root / 'bse_research'); annual_store = DatasetStore(args.root); http = BSEHTTP(store)
    partitions = []; comparisons = []; errors = []
    for window in manifest['window_results']:
        if window['start'] != '2000-01-01':
            continue
        sha = window['source_sha256']; body = annual_store.object_path(sha).read_bytes()
        annual_review = []
        annual = {d:payload for d, _, payload in price_rows(body, window['start'], window['end'], annual_review)} if body else {}
        divided = {}; captures = []; partition_review = []
        try:
            for first, last in [('2000-01-01','2000-06-30'), ('2000-07-01','2000-12-31')]:
                cap = http.get(history_url(window['bse_code'], first, last)); part = store.read_capture(cap)
                captures.append(dict(start=first, end=last, capture=cap))
                if part:
                    divided.update({d:payload for d, _, payload in price_rows(part, first, last, partition_review)})
            same = annual == divided and canonical_conflicts(annual_review) == canonical_conflicts(partition_review)
            partitions.append(dict(symbol=window['symbol'], bse_code=window['bse_code'],
                annual_source=sha, annual_rows=len(annual), partition_rows=len(divided),
                status='MATCH' if same and annual else 'EMPTY_BOTH_REMAINS_REVIEW' if same else 'DIFFERENT',
                captures=captures))
            if not same:
                errors.append(dict(symbol=window['symbol'], check='annual_vs_half_year',
                    annual_only=sorted(set(annual)-set(divided)), partitions_only=sorted(set(divided)-set(annual)),
                    differing_dates=[d for d in sorted(set(annual)&set(divided)) if annual[d]!=divided[d]]))
        except Exception as error:
            errors.append(dict(symbol=window['symbol'], check='partition_source', error=str(error)))
            break
    codes = {w['bse_code']:w['symbol'] for w in manifest['window_results']}
    archives = json.loads((ROOT/'outputs/bse-source-v1/bhavcopy_checks.json').read_text())
    db = sqlite3.connect((args.root/'market.sqlite3').resolve().as_uri()+'?mode=ro', uri=True)
    try:
        for archive in archives:
            if 'capture' not in archive:
                continue
            body = store.read_capture(archive['capture'])
            if body[:2] == b'PK':
                with zipfile.ZipFile(io.BytesIO(body)) as z:
                    body = z.read(next(n for n in z.namelist() if n.lower().endswith('.csv')))
            rows = list(csv.DictReader(io.StringIO(body.decode('utf-8-sig'))))
            modern = 'TradDt' in rows[0]
            by_code = {r['FinInstrmId'] if modern else r['SC_CODE']:r for r in rows}
            for code, symbol in codes.items():
                raw = by_code.get(code)
                quote = db.execute('SELECT payload FROM observations WHERE series_id=? AND session=?',
                    ('BSE:'+code, archive['session'])).fetchone()
                entry = dict(symbol=symbol, bse_code=code, session=archive['session'], archive_sha256=archive['capture']['sha256'])
                if raw is None or quote is None:
                    entry.update(status='UNAVAILABLE_COMPARISON', bhavcopy_present=raw is not None, history_present=quote is not None)
                else:
                    payload = json.loads(quote[0]); differences = []
                    columns = [('open','OpnPric' if modern else 'OPEN'), ('high','HghPric' if modern else 'HIGH'),
                               ('low','LwPric' if modern else 'LOW'), ('close','ClsPric' if modern else 'CLOSE'),
                               ('volume','TtlTradgVol' if modern else 'NO_OF_SHRS')]
                    for field, column in columns:
                        if Decimal(payload[field]) != Decimal(raw[column]):
                            differences.append(dict(field=field, history=payload[field], bhavcopy=raw[column]))
                    entry.update(status='DIFFERENT' if differences else 'MATCH', fields_compared=len(columns), differences=differences)
                    if differences:
                        errors.append(entry)
                comparisons.append(entry)
    finally:
        db.close()
    atomic_json(args.output, dict(status='FAILED' if errors else 'PASSED', partition_checks=partitions,
        bhavcopy_checks=comparisons, errors=errors,
        scope='Two BSE publications and bounded-window comparisons; not independent-exchange accuracy or full-history certification'))
    print(json.dumps(dict(status='FAILED' if errors else 'PASSED', partition_matches=sum(r['status']=='MATCH' for r in partitions),
        partition_empty=sum(r['status']=='EMPTY_BOTH_REMAINS_REVIEW' for r in partitions),
        bhavcopy_matches=sum(r['status']=='MATCH' for r in comparisons),
        bhavcopy_unavailable=sum(r['status']=='UNAVAILABLE_COMPARISON' for r in comparisons), errors=errors), indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
