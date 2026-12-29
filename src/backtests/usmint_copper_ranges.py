"""Reviewed copper point quotations and published range endpoints,1964–1966."""
from pathlib import Path
from datetime import date
from decimal import Decimal
import json
from .data_store import DatasetStore,digest
from .market_provider import PublicHTTP
from .public_collection import numeric
from .usmint_copper import SERIES,UNIT,DEFINITION
MANIFEST=Path(__file__).resolve().parents[2]/'data/public_collection/commodity_evidence/usmint_copper_1964_1966.json'
LOWER=SERIES+':RANGE_LOWER'
UPPER=SERIES+':RANGE_UPPER'

def reviewed_rows(body,source_sha,end):
    m=json.loads(body)
    if m.get('schema')!='reviewed-usmint-copper-table-v2' or m.get('source_sha256')!=source_sha:raise ValueError('Unmatched copper source or schema')
    if m.get('unit')!=UNIT or m.get('definition')!=DEFINITION:raise ValueError('Unreviewed copper unit or definition')
    seen=set()
    for c in m['cells']:
        day=c['session'];d=date.fromisoformat(day)
        if day in seen:raise ValueError('Duplicate reviewed date')
        seen.add(day)
        if d.year not in (1964,1965,1966) or c['source_table']!={1964:'c',1965:'d',1966:'e'}[d.year] or c['source_pdf_page']!=(51 if d.year==1966 else 50):raise ValueError('Outside reviewed source scope')
        if c['source_printed_page']!=c['source_pdf_page']-11 or (c['year'],c['month'],c['day'])!=(d.year,d.month,d.day):raise ValueError('Source page or cell/date mismatch')
        lower=numeric(c['lower']);upper=numeric(c['upper'])
        if c['status']=='SOURCE_NO_QUOTE':
            if lower is not None or upper is not None:raise ValueError('Non-price cell has numeric bounds')
            continue
        if c['status'] not in ('VERIFIED_POINT','VERIFIED_RANGE') or lower is None or upper is None:raise ValueError('Unreviewed copper cell')
        if not Decimal(0)<Decimal(lower)<=Decimal(upper):raise ValueError('Invalid quotation bounds')
        point=c['status']=='VERIFIED_POINT'
        if point!=(Decimal(lower)==Decimal(upper)):raise ValueError('Point/range status conflicts with bounds')
        if day>end:continue
        flags=['HISTORICAL_PRODUCER_QUOTATION_NOT_EXCHANGE_CLOSE']+c.get('quality_flags',[])
        p=dict(frequency='daily',currency='USD',unit=UNIT,rate_definition=DEFINITION,
            observation_time='Daily quotation date in printed table; time not stated',source_pdf_page=c['source_pdf_page'],source_printed_page=c['source_printed_page'],
            source_table=c['source_table'],source_row=c['source_row'],source_cell=day,raw_cell_text=c['source_cell_text'],transcription_method=c['review_method'],
            original_source_sha256=source_sha,original_source_url=m['source_capture']['url'],quotation_type='point' if point else 'published_range',quality_flags=flags)
        if point:
            yield SERIES,day,lower,dict(p,price_basis='domestic_producer_electrolytic_delivered_US_quotation')
        else:
            p.update(quoted_range_lower=lower,quoted_range_upper=upper,range_definition='Published producer quotation interval; not bid/ask or intraday extremes')
            for sid,bound,value in ((LOWER,'lower',lower),(UPPER,'upper',upper)):
                yield sid,day,value,dict(p,quotation_bound=bound,price_basis='domestic_producer_electrolytic_published_range_'+bound)

def collect(warehouse,end,refresh=False):
    body=MANIFEST.read_bytes();m=json.loads(body);store=DatasetStore(warehouse.root/'commodity_research')
    cap=PublicHTTP(store,timeout=30).get(m['source_capture']['url'],refresh=False);original=store.read_capture(cap)
    if not original.startswith(b'%PDF-') or digest(original)!=m['source_sha256']:raise ValueError('Mint report hash/signature changed')
    parsed=list(reviewed_rows(body,cap['sha256'],end))
    if not parsed:raise ValueError('No reviewed copper observations')
    reviewcap=warehouse.sources.capture('derived://reviewed-usmint-copper-ranges/'+digest(body),body)
    warehouse.source(cap,path=store.object_path(cap['sha256']));warehouse.source(reviewcap,body=body)
    count=0
    with warehouse.db:
        existing=warehouse.db.execute('SELECT metadata FROM series WHERE id=?',(SERIES,)).fetchone();meta=json.loads(existing[0]) if existing else {}
        prior=meta.get('transcription_manifest_sha256');manifests=list(dict.fromkeys(meta.get('transcription_manifests',[])+([prior] if prior else [])+[reviewcap['sha256']]))
        meta.update(name='Copper — U.S. domestic producer point quotations (Mint report)',asset_class='commodity',frequency='daily',currency='USD',unit=UNIT,
            provider='U.S. Mint report / FRASER archive',instrument_type='historical_domestic_producer_quotation',price_basis='domestic_producer_electrolytic_delivered_US_quotation',
            source_definition=DEFINITION,original_source_url=cap['url'],original_source_sha256=cap['sha256'],transcription_manifests=manifests,
            scope_limit='Reviewed point quotations1962–1966; four ranges stored separately. Not continuous exchange-traded history.')
        warehouse.register(SERIES,**meta)
        for sid,bound in ((LOWER,'lower'),(UPPER,'upper')):
            warehouse.register(sid,name='Copper — published producer quotation range '+bound,asset_class='commodity',frequency='daily',currency='USD',unit=UNIT,
                provider='U.S. Mint report / FRASER archive',instrument_type='historical_producer_quotation_interval_bound',price_basis='domestic_producer_electrolytic_published_range_'+bound,
                source_definition=DEFINITION,quotation_bound=bound,original_source_url=cap['url'],original_source_sha256=cap['sha256'],transcription_manifest_sha256=reviewcap['sha256'],
                scope_limit='Four printed quotation intervals1964–1965 only; no midpoint, intraday range or bid/ask inference')
        for sid,day,value,payload in parsed:count+=warehouse.add(sid,day,reviewcap['sha256'],value,**payload)
        warehouse.receipt(reviewcap['sha256'],'reviewed-usmint-copper-ranges-v1-'+end,count)
    return dict(status='PASSED_REVIEWED_TABLE_IMPORT',inserted=count,priced_cells=len(parsed),point_observations=sum(s==SERIES for s,d,v,p in parsed),
        range_endpoint_observations=sum(s!=SERIES for s,d,v,p in parsed),quoted_source_dates=len({d for s,d,v,p in parsed}),
        first=min(r[1] for r in parsed),last=max(r[1] for r in parsed),original_capture=cap,transcription_capture=reviewcap,
        nonprice_cells=sum(c['status']=='SOURCE_NO_QUOTE' for c in m['cells']),scope=m['review_scope'])
