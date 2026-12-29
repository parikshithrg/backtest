"""Retain issuer dividend schedules and a separately labelled research source."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('source_fetch', ROOT/'scripts/verify_reliance_sources.py')
fetcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetcher)
fetcher.RAW = ROOT/'data/raw/RELIANCE/older-dividends-2026-11-23'


def main():
    fetcher.RAW.mkdir(parents=True, exist_ok=True)
    jobs = {f'ril_annual_{year}_{year+1}.pdf':
            f'https://www.ril.com/sites/default/files/2022-12/{year}-{year+1}.pdf'
            for year in range(1999, 2004)}
    jobs['nse_hosted_dividend_delay_research.pdf'] = 'https://nsearchives.nseindia.com/content/research/revfinalpaper115.pdf'
    records = []
    for item in jobs.items():
        record = fetcher.fetch(item)
        records.append(record)
        print(record['file'], record.get('status_code'), record.get('success'), flush=True)
    (fetcher.RAW/'manifest.json').write_text(json.dumps(records, indent=2)+'\n')


if __name__ == '__main__':
    main()
