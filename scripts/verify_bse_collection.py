"""Independent raw-cell and request-identity checks for a BSE collection manifest."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import sqlite3
from urllib.parse import parse_qs, urlsplit
ROOT = Path(__file__).resolve().parents[1]


def number(value):
    if value is None or value.strip() in ('', '-', 'NA', 'N/A'):
        return None
    result = Decimal(value)
    if not result.is_finite():
        raise ValueError('Nonfinite number')
    return result


def source_day(value):
    for fmt in ('%d-%B-%Y', '%d-%b-%Y', '%d/%m/%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError('Unrecognised source date')


def verify(root, result):
    c = sqlite3.connect((root / 'market.sqlite3').resolve().as_uri() + '?mode=ro', uri=True)
    windows = 0; observations = 0; zero_bytes = 0; empty_csv = 0; errors = []; flagged = 0; quarantined = 0
    try:
        for window in result['window_results']:
            try:
                capture_id = window['capture_id']
                data = (root / 'captures' / (capture_id + '.json')).read_bytes()
                if hashlib.sha256(data).hexdigest() != capture_id:
                    raise ValueError('Capture metadata checksum differs')
                cap = json.loads(data); sha = window['source_sha256']
                body = (root / 'objects' / sha[:2] / sha).read_bytes()
                if cap['sha256'] != sha or hashlib.sha256(body).hexdigest() != sha:
                    raise ValueError('Source checksum differs')
                query = parse_qs(urlsplit(cap['url']).query)
                if query.get('Scode') != [window['bse_code']] or query.get('rbType') != ['D']:
                    raise ValueError('Request code/frequency differs')
                for key, value in (('FDates', window['start']), ('TDates', window['end'])):
                    if source_day(query[key][0]) != value:
                        raise ValueError('Request dates differ')
                if not body:
                    zero_bytes += 1; windows += 1
                    if 'ZERO_BYTES_REQUIRES_REVIEW' not in window['status']:
                        raise ValueError('Unlabelled zero-byte response')
                    continue
                rows = list(csv.DictReader(io.StringIO(body.decode('utf-8-sig'))))
                if not rows:
                    # Verify header too: HTML or a changed schema is not an empty history.
                    fields = next(csv.reader(io.StringIO(body.decode('utf-8-sig'))))
                    if not {'Date','Open Price','Close Price','No.of Shares'} <= set(fields):
                        raise ValueError('Empty response schema differs')
                    empty_csv += 1
                groups = {}
                for raw in rows:
                    groups.setdefault(source_day(raw['Date']), []).append(raw)
                fields = [('open','Open Price'), ('high','High Price'), ('low','Low Price'),
                          ('close','Close Price'), ('volume','No.of Shares'), ('wap','WAP'),
                          ('trades','No. of Trades'), ('turnover','Total Turnover (Rs.)'),
                          ('deliverable_quantity','Deliverable Quantity')]
                for day, variants in groups.items():
                    signatures = {tuple(number(r.get(column)) for _, column in fields) for r in variants}
                    if len(signatures) > 1:
                        issue = c.execute("SELECT detail FROM issues WHERE source=? AND code='BSE_CONFLICTING_DATE' AND json_extract(detail,'$.series_id')=? AND json_extract(detail,'$.session')=?",
                            (sha, 'BSE:'+window['bse_code'], day)).fetchone()
                        if not issue:
                            raise ValueError('Raw conflicting date has no quarantine evidence')
                        kept = {tuple(number(r.get(field)) for field, _ in fields) for r in json.loads(issue[0])['source_rows']}
                        if kept != signatures:
                            raise ValueError('Quarantine lost a conflicting raw variant')
                        if c.execute('SELECT 1 FROM observations WHERE series_id=? AND session=? AND sha=?',
                                     ('BSE:'+window['bse_code'],day,sha)).fetchone():
                            raise ValueError('A conflicting source date was imported')
                        quarantined += 1
                        continue
                    raw = variants[0]
                    day = source_day(raw['Date'])
                    if not window['start'] <= day <= window['end']:
                        raise ValueError('Source row outside window')
                    close = number(raw['Close Price'])
                    if close is None:
                        continue
                    stored = c.execute('SELECT value,payload FROM observations WHERE series_id=? AND session=? AND sha=?',
                        ('BSE:' + window['bse_code'], day, sha)).fetchone()
                    if not stored:
                        raise ValueError('Raw priced row absent from warehouse')
                    payload = json.loads(stored[1])
                    for field, column in [('open','Open Price'), ('high','High Price'), ('low','Low Price'),
                                          ('close','Close Price'), ('volume','No.of Shares')]:
                        if number(payload[field]) != number(raw[column]):
                            raise ValueError('Raw field differs: ' + field)
                    if number(stored[0]) != close or payload['bse_code'] != window['bse_code'] or payload['exchange'] != 'BSE':
                        raise ValueError('Value or instrument metadata differs')
                    if payload['identity_status'] not in {
                            'current_master_isin_link_historical_code_continuity_unverified',
                            'dated_bhavcopy_isin_link_historical_code_continuity_unverified'}:
                        raise ValueError('Historical identity qualifier missing')
                    prices = [number(payload[k]) for k in ('open','high','low','close')]
                    if all(p is not None for p in prices):
                        o, h, l, v = prices
                        if not l <= min(o, v) <= max(o, v) <= h:
                            if 'OHLC_RANGE_INCONSISTENCY' not in payload.get('quality_flags', []):
                                raise ValueError('Unflagged source OHLC inconsistency')
                            flagged += 1
                    observations += 1
                windows += 1
            except Exception as error:
                errors.append(dict(symbol=window['symbol'], start=window['start'], error=str(error)))
    finally:
        c.close()
    return dict(status='FAILED' if errors else 'PASSED', windows_checked=windows,
        raw_priced_rows_checked=observations, zero_byte_review_windows=zero_bytes, header_only_windows=empty_csv,
        flagged_ohlc_rows=flagged, quarantined_conflicting_dates=quarantined, errors=errors,
        scope='Raw source reproduction and request identity; not provider accuracy, completeness or historical economic continuity')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT / 'data/public_collection')
    p.add_argument('--manifest', type=Path, default=ROOT / 'outputs/bse-history-v3/collection_result.json')
    p.add_argument('--output', type=Path, default=ROOT / 'outputs/bse-history-v3/raw_verification.json')
    args = p.parse_args(); report = verify(args.root, json.loads(args.manifest.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True); args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    if report['errors']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
