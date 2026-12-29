"""Preserve Perth Mint daily average bid/ask quotes without inventing closes."""
import csv
from datetime import date
from decimal import Decimal
import io
from .public_collection import numeric

BASE='https://www.perthmint.com/globalassets/assets/metal-prices---csvs/historical-metals-page/'
URLS={
 'GOLD_OLD':BASE+'csvs-archived-data-1968-2015/historic-daily-gold-prices-1975-2015.csv',
 'SILVER_OLD':BASE+'csvs-archived-data-1968-2015/historic-silver-prices.csv',
 'GOLD_RECENT':BASE+'csvs-archived-data-2016-2021/daily-gold-prices-01-01-2016-to-31-12-2021.csv',
 'SILVER_RECENT':BASE+'csvs-archived-data-2016-2021/daily-silver-prices-01-01-2016-to-31-12-2021.csv'}

def source_date(text):
 parts=text.strip().split('/')
 if len(parts)!=3:raise ValueError('Expected daily day/month/year, not monthly summary')
 d,m,y=map(int,parts)
 if len(parts[2])==2:y+=(1900 if y>=68 else 2000)
 result=date(y,m,d)
 if y<1968 or y>2026:raise ValueError('Unreviewed source year')
 return result.isoformat()

def rows(body,metal,end):
 if metal not in ('GOLD','SILVER'):raise ValueError('Unsupported metal')
 table=list(csv.reader(io.StringIO(body.decode('utf-8-sig'))))
 labels=['Market','Metal/Currency','Priced In','Price Type','Summary']
 if len(table)<6 or [r[0].strip() for r in table[:5]]!=labels:raise ValueError('Unexpected Perth Mint CSV header')
 headers=table[:5];columns={}
 for col in range(1,min(map(len,headers))):
  key=tuple(r[col].strip() for r in headers)
  if key[0]=='Perth Mint Spot' and key[1].upper() in ({'SILVER','SILV'} if metal=='SILVER' else {'GOLD'}) and key[2] in ('USD','AUD') and key[3] in ('Bid','Ask') and key[4] in ('High','Low','Average'):
   descriptor=key[2:]
   if descriptor in columns:raise ValueError('Ambiguous quote column')
   columns[descriptor]=col
 required={(currency,side,summary) for currency in ('USD','AUD') for side in ('Bid','Ask') for summary in ('High','Low','Average')}
 if set(columns)!=required:raise ValueError('Missing daily average/high/low quote columns')
 seen=set()
 for line,r in enumerate(table[5:],6):
  if not any(v.strip() for v in r):continue
  day=source_date(r[0])
  if day in seen:raise ValueError('Duplicate date within Perth source')
  seen.add(day)
  if len(r)<=max(columns.values()):raise ValueError('Truncated daily source row')
  if day>end:continue
  values={k:numeric(r[c].replace(',','')) for k,c in columns.items()}
  for currency in ('USD','AUD'):
   bid,ask=values[currency,'Bid','Average'],values[currency,'Ask','Average']
   crossed=bid is not None and ask is not None and Decimal(bid)>Decimal(ask)
   for side in ('Bid','Ask'):
    avg=values[currency,side,'Average']
    if avg is None:continue
    low,high=values[currency,side,'Low'],values[currency,side,'High'];flags=[]
    if low is not None and high is not None and not Decimal(low)<=Decimal(avg)<=Decimal(high):flags.append('SOURCE_AVERAGE_OUTSIDE_REPORTED_RANGE')
    if crossed:flags.append('SOURCE_AVERAGE_BID_ABOVE_ASK')
    if Decimal(avg)<=0:flags.append('NONPOSITIVE_SOURCE_QUOTE')
    sid=f'SPOT:{metal}:PERTH:{currency}:{side.upper()}:DAILY_AVERAGE'
    yield sid,day,avg,dict(currency=currency,frequency='daily',unit=currency+' per source quotation unit',
       price_basis='Perth_Mint_spot_daily_average_'+side.lower(),quote_side=side.lower(),
       source_daily_high=high,source_daily_low=low,source_row=line,
       unit_status='Mass unit not explicitly stated in CSV',observation_time='Source daily summary; timezone/cutoff not stated in CSV',quality_flags=flags,
       **({'raw_metal_header':'Silv'} if headers[1][columns[(currency,side,'Average')]].strip()=='Silv' else {}))

def collect(warehouse,end,refresh=False):
 from .data_store import DatasetStore
 from .market_provider import PublicHTTP
 store=DatasetStore(warehouse.root/'metals_research');http=PublicHTTP(store)
 results=[]
 for key,url in URLS.items():
  result=dict(feed=key,url=url)
  try:
   cap=http.get(url,refresh=refresh);body=store.read_capture(cap)
   parsed=list(rows(body,key.split('_')[0],end))
   if not parsed:raise ValueError('No priced Perth Mint observations')
   warehouse.source(cap,path=store.object_path(cap['sha256']))
   for sid in sorted({r[0] for r in parsed}):
    sample=next(r for r in parsed if r[0]==sid)[3]
    warehouse.register(sid,name=sid.replace(':',' '),asset_class='commodity',currency=sample['currency'],frequency='daily',
      unit=sample['unit'],unit_status=sample['unit_status'],price_basis=sample['price_basis'],quote_side=sample['quote_side'],
      provider='The Perth Mint',instrument_type='published_spot_daily_average',observation_time=sample['observation_time'])
   parser='perth-daily-average-v1-'+end;inserted=0
   if not warehouse.done(cap['sha256'],parser):
    for sid,day,value,payload in parsed:inserted+=warehouse.add(sid,day,cap['sha256'],value,**payload)
    warehouse.receipt(cap['sha256'],parser,inserted)
   warehouse.db.commit()
   result.update(status='PASSED_IMPORT_SOURCE_REPRODUCTION_ONLY',capture=cap,inserted=inserted,priced_cells=len(parsed),
      flagged_cells=sum(bool(r[3]['quality_flags']) for r in parsed),first=min(r[1] for r in parsed),last=max(r[1] for r in parsed))
  except Exception as e:
   warehouse.db.rollback();warehouse.issue(url,'PERTH_METALS_SOURCE_REVIEW',dict(error=str(e)));warehouse.db.commit()
   result.update(status='SOURCE_REVIEW',error=str(e))
  results.append(result)
 return results
