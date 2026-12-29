"""Public Perth chart CSVs; do not splice into older daily-average summaries."""
import csv
from datetime import datetime,date
from decimal import Decimal
import io
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from .public_collection import numeric
from .data_store import DatasetStore

PAGE='https://www.perthmint.com/invest/information-for-investors/metal-prices/'

def chart_url(metal,currency):
 if metal not in ('Gold','Silver') or currency not in ('USD','AUD'):raise ValueError('Unsupported chart instrument')
 return 'https://www.perthmint.com/api/exchangerate/metal/retail/priceHistoryCSV?'+urlencode(dict(currency=currency,metal=metal,timeSpanShort='false',range='5 years'))

def rows(body,metal,currency,end):
 chart_url(metal,currency);date.fromisoformat(end)
 reader=csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
 if reader.fieldnames!=['DateTime','Offer','Mid','Bid']:raise ValueError('Unexpected chart CSV schema')
 seen=set()
 for line,r in enumerate(reader,2):
  moment=datetime.strptime(r['DateTime'],'%m/%d/%Y %H:%M:%S');day=moment.date().isoformat()
  if day in seen:raise ValueError('Multiple chart rows on one date; daily import blocked')
  seen.add(day)
  values={field:numeric(r[field]) for field in ('Offer','Mid','Bid')}
  if day>end:continue
  flags=[]
  if all(v is not None for v in values.values()) and not Decimal(values['Bid'])<=Decimal(values['Mid'])<=Decimal(values['Offer']):flags.append('SOURCE_CHART_QUOTE_ORDER_INCONSISTENT')
  for field,value in values.items():
   if value is None:continue
   sid=f'SPOT:{metal.upper()}:PERTH_CHART:{currency}:{field.upper()}'
   yield sid,day,value,dict(currency=currency,frequency='daily',unit=currency+' per source quotation unit',
    unit_status='Mass unit not explicitly stated in chart CSV',price_basis='Perth_Mint_chart_'+field.lower(),
    quote_side=field.lower(),source_timestamp=r['DateTime'],source_row=line,
    observation_time='Source timestamp without declared timezone; no conversion applied',
    aggregation_status='Chart export; compatibility with historical daily averages not established',
    quality_flags=flags+(['NONPOSITIVE_SOURCE_QUOTE'] if Decimal(value)<=0 else []))
 if not seen:raise ValueError('Empty chart CSV')

def collect(warehouse,end,refresh=False):
 store=DatasetStore(warehouse.root/'metals_research');results=[]
 for metal in ('Gold','Silver'):
  for currency in ('USD','AUD'):
   url=chart_url(metal,currency);result=dict(metal=metal,currency=currency,url=url)
   try:
    cap=None if refresh else store.cached(url)
    if cap is None:
     request=Request(url,headers={'User-Agent':'Mozilla/5.0','Referer':PAGE,'Accept':'text/csv,*/*'})
     with urlopen(request,timeout=30) as response:
      cap=store.capture(url,response.read(),status=response.status,content_type=response.headers.get('Content-Type',''),final_url=response.url)
    body=store.read_capture(cap);parsed=list(rows(body,metal,currency,end))
    if not parsed:raise ValueError('No priced rows through requested cutoff')
    warehouse.source(cap,path=store.object_path(cap['sha256']))
    for sid in sorted({r[0] for r in parsed}):
     sample=next(r for r in parsed if r[0]==sid)[3]
     warehouse.register(sid,name=sid.replace(':',' '),asset_class='commodity',currency=currency,frequency='daily',unit=sample['unit'],
      unit_status=sample['unit_status'],provider='The Perth Mint public chart',instrument_type='chart_spot_quote',price_basis=sample['price_basis'],quote_side=sample['quote_side'],
      observation_time=sample['observation_time'],aggregation_status=sample['aggregation_status'])
    count=0;parser='perth-chart-daily-v1-'+end
    if not warehouse.done(cap['sha256'],parser):
     for sid,day,value,payload in parsed:count+=warehouse.add(sid,day,cap['sha256'],value,**payload)
     warehouse.receipt(cap['sha256'],parser,count)
    warehouse.db.commit();result.update(status='PASSED_SOURCE_REPRODUCTION_ONLY',capture=cap,inserted=count,priced_cells=len(parsed),first=min(r[1] for r in parsed),last=max(r[1] for r in parsed),flagged_cells=sum(bool(r[3]['quality_flags']) for r in parsed))
   except Exception as error:
    warehouse.db.rollback();warehouse.issue(url,'PERTH_CHART_SOURCE_REVIEW',dict(error=str(error)));warehouse.db.commit();result.update(status='SOURCE_REVIEW',error=str(error))
   results.append(result)
 return results
