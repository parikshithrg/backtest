"""Fetch independent exchange publications for Reliance data verification only."""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import threading
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
import requests

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/RELIANCE/verification-2026-11-23'
ORIGINAL=ROOT/'data/raw/RELIANCE/2026-11-23'
RAW.mkdir(parents=True,exist_ok=True)
LOCAL=threading.local()

def fetch(item):
 name,url=item;path=RAW/name;meta=RAW/(name+'.metadata.json')
 if path.exists() and meta.exists():return json.loads(meta.read_text())
 if meta.exists():
  prior=json.loads(meta.read_text())
  if prior.get('status_code')==404:return prior
 record={'file':name,'url':url,'retrieved_at_utc':datetime.now(timezone.utc).isoformat()}
 if not hasattr(LOCAL,'session'):
  LOCAL.session=requests.Session()
  LOCAL.session.headers.update({'User-Agent':'Mozilla/5.0','Referer':'https://www.nseindia.com/','Accept':'*/*'})
 try:
  response=LOCAL.session.get(url,timeout=25)
  record.update(status_code=response.status_code,content_type=response.headers.get('Content-Type'),bytes=len(response.content),final_url=response.url,success=response.ok)
  if response.ok:
   path.write_bytes(response.content);record['sha256']=hashlib.sha256(response.content).hexdigest()
  else:record['error_excerpt']=response.text[:140]
 except requests.RequestException as e:record.update(success=False,error=str(e)[:250])
 meta.write_text(json.dumps(record,indent=2)+'\n')
 return record

def index_url(start,end):
 return 'https://www.nseindia.com/api/historical/indicesHistory?'+urlencode({'indexType':'NIFTY 50','from':start.strftime('%d-%m-%Y'),'to':end.strftime('%d-%m-%Y')})

def archive_url(d):
 if d>=date(2024,7,8):return f'https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip'
 month=d.strftime('%b').upper()
 return f'https://nsearchives.nseindia.com/content/historical/EQUITIES/{d.year}/{month}/cm{d.day:02d}{month}{d.year}bhav.csv.zip'

def main():
 parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['probe','calendar','prices','documents','calendar-weekends','delivery-checks'])
 args=parser.parse_args();jobs={}
 if args.mode=='probe':
  for y in [2000,2026]:
   end=min(date(y,12,31),date(2026,11,20));jobs[f'calendar_or_{y}.json']=index_url(date(y,1,1),end).replace('/historical/','/historicalOR/')
 elif args.mode=='calendar':
  start=date(2000,1,1)
  while start<=date(2026,11,20):
   end=min(start+timedelta(days=74),date(2026,11,20))
   jobs[f'calendar_window_{start:%Y%m%d}_{end:%Y%m%d}.json']=index_url(start,end).replace('/historical/','/historicalOR/')
   start=end+timedelta(days=1)
 elif args.mode=='delivery-checks':
  out=ROOT/'outputs/reliance-verification-2026-11-23'
  days={r['session_date'] for r in csv.DictReader((out/'secondary_price_disagreements.csv').open()) if r['nse_archive_result']=='NOT_AVAILABLE'}
  days|={r['session_date'] for r in csv.DictReader((out/'secondary_missing_dates.csv').open())}
  for ds in sorted(days):
   d=date.fromisoformat(ds)
   jobs[f'delivery_full_{d:%Y%m%d}.csv']=f'https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_{d:%d%m%Y}.csv'
 elif args.mode=='calendar-weekends':
  observed={r['session_date'] for r in csv.DictReader((ROOT/'data/processed/RELIANCE/daily_prices_nse.csv').open())}
  d=date(2000,1,1)
  while d<=date(2026,11,20):
   if d.weekday()>=5 and d.isoformat() not in observed:jobs[f'bhavcopy_{d:%Y%m%d}.zip']=archive_url(d)
   d+=timedelta(days=1)
 elif args.mode=='documents':
  jobs={
   'rights_adjustment_2020.pdf':'https://nsearchives.nseindia.com/content/circulars/FAOP44356.pdf',
   'jio_tax_cost_allocation.pdf':'https://rilstaticasset.akamaized.net/sites/default/files/2023-08/SEIntimation_ApportionmentofCost_0.pdf',
   'nse_action_adjustment_rules.html':'https://www.nseindia.com/static/products-services/equity-derivatives-corporate-actions-adjustments',
   'nse_demerger_price_discovery_2023.pdf':'https://nsearchives.nseindia.com/content/circulars/CMTR57521.pdf',
   'ril_dividend_all_2000_2026.json':'https://www.nseindia.com/api/corporates-corporateActions?index=equities&symbol=RELIANCE&from_date=01-01-2000&to_date=20-11-2026',
   'ril_dividend_2000_2004.json':'https://www.nseindia.com/api/corporates-corporateActions?index=equities&symbol=RELIANCE&from_date=01-01-2000&to_date=31-12-2004',
   'special_live_session_20240302.pdf':'https://nsearchives.nseindia.com/content/circulars/MSD60942.pdf',
  }
 else:
  days={date.fromisoformat(r['session_date']) for r in csv.DictReader((ROOT/'data/processed/RELIANCE/daily_prices_nse.csv').open()) if r['session_date']>='2000-01-01'}
  # Include each absent weekday as well: an existing market file can expose a missing stock row.
  d=date(2000,1,1)
  while d<=date(2026,11,20):
   if d.weekday()<5:days.add(d)
   d+=timedelta(days=1)
  for d in sorted(days):
   name=f'bhavcopy_{d:%Y%m%d}.zip'
   old=ORIGINAL/f'archive_bhavcopy_{d:%Y%m%d}.zip'
   if old.exists():continue
   jobs[name]=archive_url(d)
 results=[];started=time.monotonic()
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  for i,r in enumerate(pool.map(fetch,jobs.items()),1):
   results.append(r)
   if args.mode not in ('prices','calendar-weekends') or i%200==0:
    print(json.dumps({'done':i,'total':len(jobs),'ok':sum(x.get('success',False) for x in results),'last':r['file'],'elapsed_seconds':round(time.monotonic()-started)}),flush=True)
 (RAW/(args.mode+'_manifest.json')).write_text(json.dumps(results,indent=2)+'\n')
 print('Finished',args.mode,len(results),'sources',flush=True)

if __name__=='__main__':main()
