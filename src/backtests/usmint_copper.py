"""Reviewed historical producer quotations, separate from exchange OHLC/futures."""
from pathlib import Path
import json
from datetime import date
from decimal import Decimal
from .data_store import DatasetStore,digest
from .market_provider import PublicHTTP
from .public_collection import numeric

SERIES='QUOTE:COPPER:USMINT:DOMESTIC_ELECTROLYTIC'
MANIFEST=Path(__file__).resolve().parents[2]/'data/public_collection/commodity_evidence/usmint_copper_1962_1963.json'
UNIT='US cents per avoirdupois pound'
DEFINITION='Domestic producers — Electrolytic, delivered U.S. destinations'

def reviewed_rows(body,source_sha,end):
    m=json.loads(body)
    if m.get('schema')!='reviewed-usmint-copper-table-v1' or m.get('source_sha256')!=source_sha:raise ValueError('Unmatched source or transcription schema')
    if m.get('unit')!=UNIT or m.get('definition')!=DEFINITION:raise ValueError('Unreviewed copper unit/definition')
    seen=set()
    for c in m['cells']:
        day=c['session'];d=date.fromisoformat(day)
        if day in seen:raise ValueError('Duplicate reviewed source date')
        seen.add(day)
        if d.year not in (1962,1963) or c['source_table']!={1962:'a',1963:'b'}[d.year] or c['source_pdf_page']!=49:raise ValueError('Outside reviewed table scope')
        if (c['year'],c['month'],c['day'])!=(d.year,d.month,d.day):raise ValueError('Source cell/date mismatch')
        if c['status']=='SOURCE_NO_QUOTE':
            if c['value'] is not None:raise ValueError('Non-price marker cannot carry a quote')
            continue
        if c['status']!='VERIFIED_QUOTE':raise ValueError('Unchecked source cell')
        value=numeric(c['value'])
        if value is None or Decimal(value)<=0:raise ValueError('Invalid reviewed quotation')
        if day>end:continue
        yield SERIES,day,value,dict(frequency='daily',currency='USD',unit=UNIT,price_basis='domestic_producer_electrolytic_delivered_US_quotation',
            rate_definition=DEFINITION,observation_time='Daily quotation date in published table; time not stated',
            source_pdf_page=49,source_printed_page=38,source_table=c['source_table'],source_cell=day,
            source_cell_bbox=c['cell_bbox'],raw_cell_text=c['raw_cell_text'],transcription_method=c['review_method'],
            original_source_sha256=source_sha,original_source_url=m['source_capture']['url'],
            quality_flags=['HISTORICAL_PRODUCER_QUOTATION_NOT_EXCHANGE_CLOSE'])

def collect(warehouse,end,refresh=False):
    body=MANIFEST.read_bytes();m=json.loads(body);store=DatasetStore(warehouse.root/'commodity_research')
    # This fixed historical original is immutable evidence. A routine live
    # refresh must not repeatedly download a 126MB annual report.
    cap=PublicHTTP(store,timeout=30).get(m['source_capture']['url'],refresh=False)
    original=store.read_capture(cap)
    if not original.startswith(b'%PDF-') or digest(original)!=m['source_sha256']:raise ValueError('Original Mint report checksum/signature changed')
    parsed=list(reviewed_rows(body,cap['sha256'],end))
    if not parsed:raise ValueError('No reviewed copper observations in requested scope')
    reviewed_cap=warehouse.sources.capture('derived://reviewed-usmint-copper/'+digest(body),body)
    warehouse.source(cap,path=store.object_path(cap['sha256']));warehouse.source(reviewed_cap,body=body)
    inserted=0
    with warehouse.db:
        warehouse.register(SERIES,name='Copper — U.S. domestic producer quotations (Mint report)',asset_class='commodity',frequency='daily',currency='USD',unit=UNIT,
            provider='U.S. Mint report / FRASER archive',instrument_type='historical_domestic_producer_quotation',price_basis='domestic_producer_electrolytic_delivered_US_quotation',
            source_definition=DEFINITION,original_source_url=cap['url'],original_source_sha256=cap['sha256'],transcription_manifest_sha256=reviewed_cap['sha256'],
            scope_limit='Reviewed 1962–1963 printed tables only; not a continuous exchange-traded series or full copper history')
        for sid,day,value,payload in parsed:inserted+=warehouse.add(sid,day,reviewed_cap['sha256'],value,**payload)
        warehouse.receipt(reviewed_cap['sha256'],'reviewed-usmint-copper-v1-'+end,inserted)
    return dict(status='PASSED_REVIEWED_TABLE_IMPORT',inserted=inserted,priced_cells=len(parsed),first=min(r[1] for r in parsed),last=max(r[1] for r in parsed),original_capture=cap,transcription_capture=reviewed_cap,nonprice_cells=sum(c['status']=='SOURCE_NO_QUOTE' for c in m['cells']),manual_quote_transcriptions=sum(c['status']=='VERIFIED_QUOTE' and c['review_method'].startswith('Explicit manual') for c in m['cells']),scope=m['review_scope'])
