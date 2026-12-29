"""Supplement an equity-only master with checksum-verified dated BSE unit identities."""
import csv
import io
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import zipfile

from .data_store import DatasetStore, digest


def supplement_mappings(root, members, mappings, reviews):
    path = Path(root) / 'bse_supplemental_mapping.json'
    if not path.exists():
        return mappings, reviews, []
    registry = json.loads(path.read_text())
    if registry.get('schema') != 'bse-dated-unit-mapping-v1':
        raise ValueError('Unknown supplemental BSE mapping schema')
    result = list(mappings)
    evidence = []
    by_symbol = {m['symbol']: m for m in members}
    for source in registry['sources']:
        store = DatasetStore(Path(root) / 'bse_research')
        capture_id = source['capture_id']
        store.check_id(capture_id)
        metadata = (store.root / 'captures' / (capture_id + '.json')).read_bytes()
        if digest(metadata) != capture_id:
            raise ValueError('Supplemental mapping capture checksum differs')
        capture = dict(json.loads(metadata), capture_id=capture_id)
        url = urlsplit(capture['url'])
        if url.scheme != 'https' or url.hostname != 'www.bseindia.com' or not url.path.startswith('/download/BhavCopy/Equity/'):
            raise ValueError('Supplemental identity is not a BSE bhavcopy')
        body = store.read_capture(capture)
        if body[:2] == b'PK':
            with zipfile.ZipFile(io.BytesIO(body)) as archive:
                files = [n for n in archive.namelist() if n.lower().endswith('.csv')]
                if len(files) != 1:
                    raise ValueError('Ambiguous bhavcopy contents')
                body = archive.read(files[0])
        reader = csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
        required = {'TradDt', 'Src', 'Sgmt', 'FinInstrmTp', 'FinInstrmId', 'ISIN', 'TckrSymb', 'SctySrs', 'FinInstrmNm'}
        if not required <= set(reader.fieldnames or []):
            raise ValueError('Supplemental bhavcopy schema differs')
        rows = list(reader)
        if any(r['TradDt'] != source['session'] for r in rows):
            raise ValueError('Supplemental bhavcopy date differs')
        for symbol in source['symbols']:
            member = by_symbol.get(symbol)
            if member is None:
                raise ValueError('Supplemental symbol is outside the membership snapshot')
            matches = [r for r in rows if r['ISIN'] == member['isin'] and r['Src'] == 'BSE'
                       and r['Sgmt'] == 'CM' and r['FinInstrmTp'] == 'STK' and r['SctySrs'] == 'IF']
            if len(matches) != 1 or not re.fullmatch(r'\d{6}', matches[0]['FinInstrmId']):
                raise ValueError('No unique dated BSE unit ISIN match: ' + symbol)
            row = matches[0]
            existing = [m for m in result if m['nse_symbol'] == symbol or m['bse_code'] == row['FinInstrmId']]
            if existing:
                if len(existing) != 1 or existing[0]['nse_symbol'] != symbol or existing[0]['bse_code'] != row['FinInstrmId'] or existing[0]['isin'] != member['isin']:
                    raise ValueError('Supplemental identity contradicts an existing mapping')
                continue
            result.append(dict(nse_symbol=symbol, bse_code=row['FinInstrmId'], isin=member['isin'],
                name=member['name'], bse_symbol=row['TckrSymb'],
                mapping_basis='exact_unique_dated_BSE_bhavcopy_isin', mapping_session=source['session'],
                mapping_source_sha256=capture['sha256'], instrument_type='listed_unit', unit='INR per listed unit',
                history_identity='historical_scrip_code_continuity_unverified',
                observation_identity_status='dated_bhavcopy_isin_link_historical_code_continuity_unverified',
                raw_symbol_basis='dated_BSE_bhavcopy_ticker_not_a_price_CSV_field'))
        evidence.append(dict(capture=capture, path=str(store.object_path(capture['sha256']))))
    matched = {m['nse_symbol'] for m in result}
    return result, [r for r in reviews if r['symbol'] not in matched], evidence
