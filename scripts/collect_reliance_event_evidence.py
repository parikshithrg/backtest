"""Retain targeted primary demerger documents without altering prior snapshots."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('source_fetch', ROOT / 'scripts/verify_reliance_sources.py')
fetcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetcher)
fetcher.RAW = ROOT / 'data/raw/RELIANCE/event-evidence-2026-11-23'


def main():
    fetcher.RAW.mkdir(parents=True, exist_ok=True)
    jobs = {
        'nse_jio_listing_20230818.pdf': 'https://nsearchives.nseindia.com/web/sites/default/files/2023-08/PR_list_18082023.pdf',
        'ril_jio_allotment_credit_20230811.pdf': 'https://www.ril.com/sites/default/files/2023-08/JFSLnew.pdf',
        'nse_jio_information_memorandum.pdf': 'https://nsearchives.nseindia.com/corporates/offerdocument/scheme/IM_JIOFIN.pdf',
        'nse_reliance_special_session_20230712.pdf': 'https://nsearchives.nseindia.com/content/circulars/CMTR57524.pdf',
        'ril_bonus_record_notice_20241016.pdf': 'https://www.ril.com/sites/default/files/2024-10/SE_16102024.pdf',
    }
    records = []
    for item in jobs.items():
        record = fetcher.fetch(item)
        records.append(record)
        print(record['file'], record.get('status_code'), record.get('success'), flush=True)
    (fetcher.RAW / 'manifest.json').write_text(json.dumps(records, indent=2) + '\n')


if __name__ == '__main__':
    main()
