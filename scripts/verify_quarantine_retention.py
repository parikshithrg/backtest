"""Independent raw CSV comparison of the anomaly-retention manifest."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import zipfile
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT / 'data/public_collection')
    parser.add_argument('--manifest', type=Path, default=ROOT / 'outputs/gap-evidence-v1/quarantine_retention.json')
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/gap-evidence-v1/raw_retention_verification.json')
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text()); groups = {}
    for row in manifest['retained']:
        groups.setdefault(row['source'], []).append(row)
    errors = []; checked = 0
    db = sqlite3.connect((args.root / 'market.sqlite3').resolve().as_uri() + '?mode=ro', uri=True)
    try:
        for sha, rows in groups.items():
            try:
                path = db.execute('SELECT path FROM sources WHERE sha=?', (sha,)).fetchone()[0]
                body = Path(path).read_bytes()
                if hashlib.sha256(body).hexdigest() != sha:
                    raise ValueError('Raw checksum mismatch')
                raw = {}
                with zipfile.ZipFile(io.BytesIO(body)) as archive:
                    csvs = [n for n in archive.namelist() if n.lower().endswith('.csv')]
                    if len(csvs) != 1:
                        raise ValueError('Unexpected archive layout')
                    with archive.open(csvs[0]) as handle:
                        for r in csv.DictReader(io.TextIOWrapper(handle, encoding='utf-8-sig', newline='')):
                            r = {k.strip(): v.strip() for k, v in r.items() if k is not None and v is not None}
                            value = r.get('TIMESTAMP', '')
                            for fmt in ('%d-%b-%Y', '%d-%b-%y'):
                                try:
                                    day = datetime.strptime(value, fmt).date().isoformat(); break
                                except ValueError:
                                    day = None
                            if day is None:
                                raise ValueError('Unexpected raw date')
                            key = (r['SYMBOL'], day, r['SERIES'])
                            if key in raw and raw[key] != r:
                                raise ValueError('Conflicting duplicate raw rows')
                            raw[key] = r
                for row in rows:
                    found = db.execute('SELECT payload,value FROM observations WHERE series_id=? AND session=? AND sha=?',
                        (row['series_id'], row['session'], sha)).fetchone()
                    if not found:
                        raise ValueError('Retained observation missing')
                    payload = json.loads(found[0])
                    source = raw[payload['raw_symbol'], row['session'], payload['trading_series']]
                    for key, field in [('open','OPEN'),('high','HIGH'),('low','LOW'),('close','CLOSE'),
                                       ('volume','TOTTRDQTY'),('previous_close','PREVCLOSE')]:
                        if Decimal(payload[key]) != Decimal(source[field]):
                            raise ValueError('Raw field differs: ' + key)
                    if Decimal(found[1]) != Decimal(source['CLOSE']):
                        raise ValueError('Stored value differs')
                    if 'OHLC_RANGE_INCONSISTENCY' not in payload.get('quality_flags', []):
                        raise ValueError('Missing quality flag')
                    checked += 1
            except Exception as error:
                errors.append(dict(source=sha, error=str(error)))
    finally:
        db.close()
    if checked != manifest['added_distinct_sessions']:
        errors.append(dict(error='Checked row count differs from manifest'))
    report = dict(status='FAILED' if errors else 'PASSED', observations_checked=checked,
                  raw_archives_checked=len(groups), errors=errors,
                  scope='Raw reproduction and quality flags only; no price correction or trading admission')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
