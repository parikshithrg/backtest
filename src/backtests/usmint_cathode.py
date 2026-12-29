"""Reviewed1967–1968 copper captions, point quotes and interval endpoints."""
from pathlib import Path
from datetime import date
from decimal import Decimal
import json
from .data_store import DatasetStore,digest
from .market_provider import PublicHTTP
from .public_collection import numeric
from .usmint_copper import SERIES,UNIT,DEFINITION
MANIFEST=Path(__file__).resolve().parents[2]/'data/public_collection/commodity_evidence/usmint_copper_1967_1968.json'
DEFINITIONS={
'electrolytic_delivered':DEFINITION,
'cathode_full_plated':'Domestic producers — Electrolytic cathode, full-plated',
'delivered_cathode_full_plated':'Domestic producers — (Delivered U.S. destinations), Electrolytic cathode, full-plated',
'delivered_cathode_full_plate':'Domestic producers — (Delivered U.S. destinations), Electrolytic cathode, full-plate'}
BASES={'electrolytic_delivered':SERIES,'cathode_full_plated':'QUOTE:COPPER:USMINT:DOMESTIC_CATHODE_FULL_PLATED','delivered_cathode_full_plated':'QUOTE:COPPER:USMINT:DELIVERED_CATHODE_FULL_PLATED','delivered_cathode_full_plate':'QUOTE:COPPER:USMINT:DELIVERED_CATHODE_FULL_PLATE'}

def expected_definition(day):
    if day<'1967-01-09':return 'electrolytic_delivered'
    if day<'1968-01-01':return 'cathode_full_plated'
    if day<='1968-04-01':return 'delivered_cathode_full_plated'
    return 'delivered_cathode_full_plate'

def reviewed_rows(body,source_sha,end):
    m=json.loads(body)
    if m.get('schema')!='reviewed-usmint-copper-table-v3' or m.get('source_sha256')!=source_sha or m.get('unit')!=UNIT or m.get('definitions')!=DEFINITIONS:raise ValueError('Unreviewed source, schema, units or definitions')
    seen=set()
    for c in m['cells']:
        day=c['session'];d=date.fromisoformat(day)
        if day in seen:raise ValueError('Duplicate quote date')
        seen.add(day);key=c['definition_id'];expected_page=(51 if d.day<=16 else 52) if d.year==1967 else (52 if d.day<=16 else 53)
        if d.year not in (1967,1968) or (c['year'],c['month'],c['day'])!=(d.year,d.month,d.day) or c['source_table']!=('f' if d.year==1967 else 'g') or c['source_pdf_page']!=expected_page or c['source_printed_page']!=expected_page-11:raise ValueError('Outside reviewed source cell scope')
        if key!=expected_definition(day):raise ValueError('Source definition/date boundary mismatch')
        lo=numeric(c['lower']);hi=numeric(c['upper'])
        if c['status']=='SOURCE_NO_QUOTE':
            if lo is not None or hi is not None:raise ValueError('Numeric non-price cell')
            continue
        if c['status'] not in ('VERIFIED_POINT','VERIFIED_RANGE') or lo is None or hi is None or not Decimal(0)<Decimal(lo)<=Decimal(hi):raise ValueError('Invalid or unreviewed bounds')
        point=c['status']=='VERIFIED_POINT'
        if point!=(Decimal(lo)==Decimal(hi)):raise ValueError('Point/range distinction inconsistent')
        if day>end:continue
        p=dict(frequency='daily',currency='USD',unit=UNIT,rate_definition=DEFINITIONS[key],definition_id=key,
            observation_time='Daily producer quotation date; time not stated in table',source_pdf_page=expected_page,source_printed_page=expected_page-11,source_table=c['source_table'],
            source_cell=day,source_row=c['source_row'],raw_cell_text=c['source_cell_text'],transcription_method=c['review_method'],original_source_sha256=source_sha,original_source_url=m['source_capture']['url'],
            quotation_type='point' if point else 'published_range',quality_flags=['HISTORICAL_PRODUCER_QUOTATION_NOT_EXCHANGE_CLOSE'])
        base=BASES[key]
        if point:
            basis='domestic_producer_electrolytic_delivered_US_quotation' if base==SERIES else 'usmint_'+key+'_point'
            yield base,day,lo,dict(p,price_basis=basis)
        else:
            p.update(quoted_range_lower=lo,quoted_range_upper=hi,range_definition='Published producer quotation interval; not bid/ask or intraday extremes')
            for bound,value in (('lower',lo),('upper',hi)):yield base+':RANGE_'+bound.upper(),day,value,dict(p,quotation_bound=bound,price_basis='usmint_'+key+'_range_'+bound)

def collect(warehouse,end,refresh=False):
    body=MANIFEST.read_bytes();m=json.loads(body);store=DatasetStore(warehouse.root/'commodity_research');cap=PublicHTTP(store,timeout=30).get(m['source_capture']['url'],refresh=False);original=store.read_capture(cap)
    if not original.startswith(b'%PDF-') or digest(original)!=m['source_sha256']:raise ValueError('Original report hash/signature changed')
    parsed=list(reviewed_rows(body,cap['sha256'],end))
    if not parsed:raise ValueError('No reviewed cathode observations')
    reviewcap=warehouse.sources.capture('derived://reviewed-usmint-cathode/'+digest(body),body);warehouse.source(cap,path=store.object_path(cap['sha256']));warehouse.source(reviewcap,body=body);count=0
    with warehouse.db:
        for sid in sorted({r[0] for r in parsed}):
            sample=next(p for s,d,v,p in parsed if s==sid);existing=warehouse.db.execute('SELECT metadata FROM series WHERE id=?',(sid,)).fetchone();meta=json.loads(existing[0]) if existing else {}
            prior=meta.get('transcription_manifest_sha256');manifests=list(dict.fromkeys(meta.get('transcription_manifests',[])+([prior] if prior else [])+[reviewcap['sha256']]))
            meta.update(name='Copper producer '+sample['quotation_type']+' — '+sample['rate_definition']+(' — '+sample['quotation_bound'] if 'quotation_bound' in sample else ''),asset_class='commodity',frequency='daily',currency='USD',unit=UNIT,provider='U.S. Mint report / FRASER archive',
                instrument_type='historical_producer_quotation_interval_bound' if sample['quotation_type']=='published_range' else 'historical_domestic_producer_quotation',price_basis=sample['price_basis'],source_definition=sample['rate_definition'],definition_id=sample['definition_id'],
                original_source_url=cap['url'],original_source_sha256=cap['sha256'],transcription_manifests=manifests,scope_limit='Reviewed printed definitions kept separate; no midpoint, bid/ask, intraday extreme or continuous market history inferred')
            if 'quotation_bound' in sample:meta['quotation_bound']=sample['quotation_bound']
            warehouse.register(sid,**meta)
        for sid,day,value,payload in parsed:count+=warehouse.add(sid,day,reviewcap['sha256'],value,**payload)
        warehouse.receipt(reviewcap['sha256'],'reviewed-usmint-cathode-v1-'+end,count)
    return dict(status='PASSED_REVIEWED_TABLE_IMPORT',inserted=count,priced_cells=len(parsed),point_observations=sum(p['quotation_type']=='point' for s,d,v,p in parsed),range_endpoint_observations=sum(p['quotation_type']=='published_range' for s,d,v,p in parsed),quoted_source_dates=len({d for s,d,v,p in parsed}),first=min(r[1] for r in parsed),last=max(r[1] for r in parsed),original_capture=cap,transcription_capture=reviewcap,nonprice_cells=sum(c['status']=='SOURCE_NO_QUOTE' for c in m['cells']),scope=m['review_scope'])
