"""Earlier public ECB indicative INR observations, separate from reference rates."""
import csv
from datetime import date
from decimal import Decimal
import io
import json
import xml.etree.ElementTree as ET
import zipfile
from .data_store import DatasetStore, digest, encoded
from .market_provider import PublicHTTP
from .public_collection import numeric, ECB_URL

KEY='EXR.D.INR.EUR.SP00.A'
BASE='https://data-api.ecb.europa.eu/service/data/EXR/D.INR.EUR.SP00.A'
EUR='FX:EURINR:ECB:INDICATIVE'
USD='FX:USDINR:ECB_INDICATIVE_CROSS'
FLAG='INDICATIVE_RATE_NOT_FORMAL_ECB_REFERENCE'

def csv_records(body,end):
    required={'KEY','FREQ','CURRENCY','CURRENCY_DENOM','EXR_TYPE','EXR_SUFFIX','TIME_PERIOD','OBS_VALUE','OBS_STATUS','OBS_COM','OBS_CONF','UNIT','UNIT_MULT'}
    reader=csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
    if not required<=set(reader.fieldnames or []):raise ValueError('Unexpected ECB SDMX CSV schema')
    result={}
    for r in reader:
        if tuple(r[k] for k in ('KEY','FREQ','CURRENCY','CURRENCY_DENOM','EXR_TYPE','EXR_SUFFIX','UNIT','UNIT_MULT'))!=(KEY,'D','INR','EUR','SP00','A','INR','0'):
            raise ValueError('Unexpected ECB series, currency, unit or scale')
        day=r['TIME_PERIOD'];date.fromisoformat(day)
        if day in result:raise ValueError('Duplicate ECB period')
        value=numeric(r['OBS_VALUE'])
        if value is not None and Decimal(value)<=0:raise ValueError('Nonpositive ECB FX observation')
        if day<=end:result[day]=dict(value=value,status=r['OBS_STATUS'],comment=r['OBS_COM'],confidentiality=r['OBS_CONF'])
    if not result:raise ValueError('Empty ECB response')
    return result

def verify_xml(body,expected,end):
    ns={'g':'http://www.sdmx.org/resources/sdmxml/schemas/v2_1/data/generic'}
    series=ET.fromstring(body).findall('.//g:Series',ns)
    if len(series)!=1:raise ValueError('Expected one ECB XML series')
    key={n.attrib['id']:n.attrib['value'] for n in series[0].findall('g:SeriesKey/g:Value',ns)}
    if key!={'FREQ':'D','CURRENCY':'INR','CURRENCY_DENOM':'EUR','EXR_TYPE':'SP00','EXR_SUFFIX':'A'}:raise ValueError('Unexpected ECB XML series key')
    attrs={n.attrib['id']:n.attrib['value'] for n in series[0].findall('g:Attributes/g:Value',ns)}
    if attrs.get('UNIT')!='INR' or attrs.get('UNIT_MULT')!='0':raise ValueError('Unexpected ECB XML units')
    actual={}
    for obs in series[0].findall('g:Obs',ns):
        day=obs.find('g:ObsDimension',ns).attrib['value'];date.fromisoformat(day)
        if day in actual:raise ValueError('Duplicate ECB XML period')
        val=obs.find('g:ObsValue',ns);a={n.attrib['id']:n.attrib['value'] for n in obs.findall('g:Attributes/g:Value',ns)}
        raw=val.attrib['value'] if val is not None else ''
        if raw=='NaN' and a.get('OBS_STATUS')=='H':raw=''
        if day<=end:actual[day]=dict(value=numeric(raw),status=a.get('OBS_STATUS',''),comment=a.get('OBS_COM',''),confidentiality=a.get('OBS_CONF',''))
    if actual!=expected:raise ValueError('ECB CSV/XML observation or attribute disagreement')
    return len(actual)

def rows(records,reference_zip,end):
    with zipfile.ZipFile(io.BytesIO(reference_zip)) as z:
        files=[n for n in z.namelist() if n.endswith('.csv')]
        if len(files)!=1:raise ValueError('Expected one ECB reference CSV')
        table=list(csv.DictReader(io.StringIO(z.read(files[0]).decode('utf-8-sig'))))
    reference={}
    for r in table:
        day=r['Date'];date.fromisoformat(day)
        if day in reference:raise ValueError('Duplicate ECB reference period')
        reference[day]=r
    for day,r in sorted(records.items()):
        if day>end or r['value'] is None:continue
        value=Decimal(r['value']);comment=r['comment']
        if comment!='Indicative rate':
            # Require the priced post-2009 observations to reproduce the existing
            # formal-reference publication; never replace it with this import.
            formal=numeric(reference.get(day,{}).get('INR'))
            if day<'2009-01-02' or formal is None or Decimal(formal)!=value:raise ValueError('Unreviewed indicative scope or formal-reference mismatch')
            continue
        if day>='2009-01-02' or r['status']!='A':raise ValueError('Unreviewed indicative date/status')
        usd=numeric(reference.get(day,{}).get('USD'))
        if usd is None or Decimal(usd)<=0:raise ValueError('Missing same-date USD reference input')
        payload=dict(frequency='daily',currency='INR',source_observation_status=r['status'],source_observation_comment=comment,
                     source_confidentiality_status=r['confidentiality'],quality_flags=[FLAG])
        yield EUR,day,str(value),dict(payload,unit='INR per EUR',price_basis='ECB_SDMX_indicative_rate',rate_definition='ECB SDMX observation explicitly labelled Indicative rate')
        yield USD,day,str(value/Decimal(usd)),dict(payload,unit='INR per USD',price_basis='same_date_ECB_indicative_INR_reference_USD_cross',
              rate_definition='Indicative EUR/INR divided by same-date reference EUR/USD; mixed-rate-definition cross',formula='INR per EUR / USD per EUR',input_inr_per_eur=str(value),input_usd_per_eur=usd)

def collect(warehouse,end,refresh=False):
    store=DatasetStore(warehouse.root/'fx_research');http=PublicHTTP(store,timeout=25)
    urls=[BASE+f'?format={fmt}&startPeriod=1999-01-01&endPeriod={end}' for fmt in ('csvdata','genericdata')]
    caps=[];bodies=[]
    for url in urls:
        cap=http.get(url,refresh=refresh);caps.append(cap);bodies.append(store.read_capture(cap))
    reference_http=PublicHTTP(warehouse.sources);reference_cap=reference_http.get(ECB_URL,refresh=refresh);reference=warehouse.sources.read_capture(reference_cap)
    records=csv_records(bodies[0],end);checked=verify_xml(bodies[1],records,end);parsed=list(rows(records,reference,end))
    if not parsed:raise ValueError('No earlier indicative observations')
    lineage=dict(formula='INR per EUR / USD per EUR',input_source_sha256=[caps[0]['sha256'],reference_cap['sha256']],scope='Indicative INR only; keep formal ECB and Fed references separate')
    derived=encoded(lineage);cross_cap=warehouse.sources.capture('derived://ecb-indicative-usdinr/'+digest(derived),derived)
    for cap in caps:warehouse.source(cap,path=store.object_path(cap['sha256']))
    warehouse.source(reference_cap,body=reference);warehouse.source(cross_cap,body=derived)
    inserted=0
    with warehouse.db:
        for sid in (EUR,USD):
            sample=next(p for s,d,v,p in parsed if s==sid)
            warehouse.register(sid,name='EUR/INR — ECB indicative' if sid==EUR else 'USD/INR — ECB indicative/reference cross',asset_class='forex',frequency='daily',currency='INR',unit=sample['unit'],provider='ECB SDMX',price_basis=sample['price_basis'],rate_definition=sample['rate_definition'],input_sources=[caps[0],reference_cap] if sid==USD else [caps[0]],scope_limit='Earlier indicative observations; not formal ECB reference rates')
        for sid,day,value,payload in parsed:
            sha=caps[0]['sha256'] if sid==EUR else cross_cap['sha256']
            inserted+=warehouse.add(sid,day,sha,value,**payload)
        warehouse.receipt(caps[0]['sha256'],'ecb-indicative-v1-'+end,inserted)
    return dict(status='PASSED_IMPORT_SOURCE_REPRODUCTION_ONLY',inserted=inserted,priced_cells=len(parsed),first=min(r[1] for r in parsed),last=max(r[1] for r in parsed),csv_xml_periods_checked=checked,captures=caps,reference_capture=reference_cap,cross_capture=cross_cap,definition='Separate earlier indicative rates and mixed-definition cross; no daily history splicing')
