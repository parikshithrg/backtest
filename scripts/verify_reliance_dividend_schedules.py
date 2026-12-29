"""Verify retained PDF fingerprints and reviewed page excerpts, not receipt dates."""
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/'data/raw/RELIANCE/older-dividends-2026-11-23'
REFERENCE = ROOT/'data/reference/reliance_older_dividend_schedules.json'
OUT = ROOT/'outputs/reliance-older-dividends-2026-11-23'


def normalise(text):
    return re.sub(r'\s+', ' ', text).strip()


def main():
    manifest = json.loads((RAW/'manifest.json').read_text())
    if len(manifest) != 6 or not all(r.get('success') for r in manifest):
        raise RuntimeError('not all dividend evidence retained')
    OUT.mkdir(parents=True, exist_ok=True)
    pages, warnings = {}, {}
    for row in manifest:
        path = RAW/row['file']
        if hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise RuntimeError('source fingerprint changed')
        dest = OUT/(path.stem+'.txt')
        extraction = subprocess.run(['pdftotext','-layout',str(path),str(dest)],check=True,
                                    capture_output=True,text=True)
        if extraction.stderr.strip():
            warnings[path.name] = extraction.stderr.strip()
        pages[path.name] = dest.read_text().split('\f')
    evidence = json.loads(REFERENCE.read_text())
    verified = []
    for record in evidence['records']:
        for check in record['source_checks']:
            page = pages[record['source_file']][check['page']-1]
            if normalise(check['text']) not in normalise(page):
                raise RuntimeError(f"Reviewed source excerpt mismatch: {record['event_id']} {check}")
        verified.append(record['event_id'])
    research = pages['nse_hosted_dividend_delay_research.pdf'][13]
    if not re.search(r'RELIANCE IND LTD\s+23/05/03\s+17/06/03\s+25', research):
        raise RuntimeError('research observation does not match reviewed row')
    payload = dict(schema='issuer-dividend-schedule-verification-v1', checked_events=verified,
                   count=len(verified), receipt_dates_verified=0, new_primary_ex_dates_verified=0,
                   reference_sha256=hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),
                   sources=manifest, extraction_warnings=warnings,
                   research_observation=dict(ex_date='2003-05-23', receipt_date='2003-06-17',
                       status='research_reported_not_primary_exchange_event_or_universal_receipt',
                       source_url='https://nsearchives.nseindia.com/content/research/revfinalpaper115.pdf',
                       locator='PDF page 14, table 2'))
    (OUT/'schedule_verification.json').write_text(json.dumps(payload,indent=2)+'\n')
    print(json.dumps({key:payload[key] for key in ('count','receipt_dates_verified','new_primary_ex_dates_verified')},indent=2))


if __name__=='__main__':
    main()
