"""Dated1998 depository quotes; never splice historical segments into ordinary EQ."""
from datetime import date
from decimal import Decimal
import csv,io,json,zipfile,hashlib
from pathlib import Path
from .public_collection import numeric
from .market_provider import source_date

PREFIX='NSE_SEGMENT:'

def validate_definition(record):
    if (record.get('schema'),record.get('exchange'),record.get('raw_series'))!=('historical-nse-series-definition-v1','NSE','AE'):raise ValueError('Unsupported historical series scope')
    if (record.get('issued_on'),record.get('collection_start'),record.get('collection_end'))!=('1998-01-12','1998-01-15','1998-12-31'):raise ValueError('Unreviewed definition dates')
    if record.get('source_capture',{}).get('sha256')!=record['source_sha256']:raise ValueError('Definition capture/source hash mismatch')
    body=Path(record['source_path']).read_bytes();fmt=record['native_format']
    valid=(fmt=='mswrite' and body.startswith(b'\x31\xbe\x00\x00')) or (fmt=='word_ole' and body.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1') and 'WordDocument'.encode('utf-16le') in body)
    if not valid or hashlib.sha256(body).hexdigest()!=record['source_sha256']:raise ValueError('Historical definition source signature/hash mismatch')
    return body

def rows(body,bindings,definition,expected_sessions,reviews=None):
    if definition.get('raw_series')!='AE' or definition.get('collection_start')!='1998-01-15' or definition.get('collection_end')!='1998-12-31':raise ValueError('Unreviewed AE period')
    parents=bindings['parent_metadata'];links=bindings['dated_alias_links'];seen={};expected_sessions=set(expected_sessions)
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        names=[n for n in z.namelist() if n.lower().endswith('.csv')]
        if len(names)!=1:raise ValueError('Expected one archive CSV')
        reader=csv.DictReader(io.StringIO(z.read(names[0]).decode('utf-8-sig')))
        required={'SYMBOL','SERIES','TIMESTAMP','OPEN','HIGH','LOW','CLOSE','TOTTRDQTY','PREVCLOSE'}
        if not required<=set(reader.fieldnames or []):raise ValueError('Unreviewed historical archive schema')
        for line,r in enumerate(reader,2):
            if r['SERIES'].strip()!='AE':continue
            day=source_date(r['TIMESTAMP'].strip())
            if day not in expected_sessions:raise ValueError('Archive date does not match registered sessions')
            if not definition['collection_start']<=day<=definition['collection_end']:continue
            symbol=r['SYMBOL'].strip();candidates={symbol:'current_symbol'} if symbol in parents else {};matching=[]
            for link in links:
                if link['old']==symbol and link['current'] in parents and (not link.get('valid_from') or day>=link['valid_from']) and (not link.get('valid_before') or day<link['valid_before']):
                    candidates[link['current']]='dated_symbol_alias';matching.extend(link.get('change_ids',[]))
            if not candidates:continue
            if len(candidates)!=1:
                if reviews is not None:reviews.append(dict(date=day,symbol=symbol,status='AMBIGUOUS_PARENT',candidates=candidates))
                continue
            parent,basis=next(iter(candidates.items()));rawisin=r.get('ISIN',r.get('ISINCODE','')).strip()
            if rawisin and rawisin!=parents[parent]['isin']:
                if reviews is not None:reviews.append(dict(date=day,symbol=symbol,status='CURRENT_ISIN_CONTRADICTION',raw_isin=rawisin))
                continue
            sid=PREFIX+parent+':AE';key=(sid,day)
            p=dict(open=numeric(r['OPEN']),high=numeric(r['HIGH']),low=numeric(r['LOW']),close=numeric(r['CLOSE']),previous_close=numeric(r['PREVCLOSE']),volume=numeric(r['TOTTRDQTY']),
                frequency='daily',currency='INR',unit='INR per source quoted security unit',exchange='NSE',raw_symbol=symbol,raw_isin=rawisin,trading_series='AE',
                related_nse_series='NSE:'+parent,identity_status='historical_symbol_link_economic_continuity_unverified',identity_match_basis=basis,alias_change_ids=sorted(set(matching)),
                price_basis='exchange_reported_unadjusted_depository_segment',settlement_basis='rolling_T_plus_5',market_lot_basis='source_market_lot',
                volume_unit='Source TOTTRDQTY; no lot-to-share conversion',definition_source_sha256=definition['source_sha256'],source_row=line,
                quality_flags=['SEPARATE_HISTORICAL_MARKET_SEGMENT'])
            if 'TOTTRDVAL' in r:p['turnover']=numeric(r['TOTTRDVAL'])
            if key in seen:raise ValueError('Duplicate historical parent/date within archive')
            seen[key]=p
            yield sid,day,p['close'],p
