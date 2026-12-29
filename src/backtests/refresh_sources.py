"""Incremental public NSE capture adapter. Refusals and absences remain explicit."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date,timedelta
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
import json
from .data_store import DatasetStore
from .market_provider import PublicHTTP,source_date
from .public_collection import archive_rows
from .bulk_action_evidence import parse_api_rows,group_events

SCHEMA='BACKTEST_REFRESH_BUNDLE_V1'

def archive_url(day):
 d=date.fromisoformat(day)
 if d>=date(2024,7,8):return f'https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip'
 month=d.strftime('%b').upper();return f'https://nsearchives.nseindia.com/content/historical/EQUITIES/{d.year}/{month}/cm{d.day:02d}{month}{d.year}bhav.csv.zip'

def parse_benchmark(body,sha,start,end):
 payload=json.loads(body)
 if not isinstance(payload,dict) or not isinstance(payload.get('data'),list):raise ValueError('Invalid Nifty50 index response')
 rows=payload['data']
 if any(int(payload.get(k,len(rows)))>len(rows) for k in ['totalRecords','totalrecords']):raise ValueError('Truncated index response')
 out=[];seen={}
 for i,r in enumerate(rows,1):
  if r.get('EOD_INDEX_NAME') not in ('NIFTY 50','Nifty 50','S&P CNX NIFTY','CNX NIFTY'):raise ValueError('Wrong index identity')
  day=source_date(r.get('EOD_TIMESTAMP'));close=Decimal(str(r['EOD_CLOSE_INDEX_VAL']))
  if not day or not close.is_finite() or close<=0:raise ValueError('Invalid index close/date')
  if not start<=day<=end:continue
  if day in seen and seen[day]!=close:raise ValueError('Conflicting benchmark response closes')
  seen[day]=close;out.append(dict(session=day,close=str(close),all_version_closes_agree=True,source_refs=[dict(source_sha256=sha,row_index=i-1,index_name=r['EOD_INDEX_NAME'])]))
 return out

def parse_prices(body,sha,universe,session):
 out=[]
 for series,day,close,payload in archive_rows(body,universe,session):
  if day!=session:raise ValueError('Archive trading date differs from requested date')
  out.append(dict(symbol=series[4:],session=day,source_sha256=sha,native_values={k:payload[k] for k in ('open','high','low','close','volume')},raw_payload=payload))
 return out

def _universe(root,profile):
 # Current metadata is only an identity hint; native symbol/ISIN retained.
 stocks=json.loads((root/'outputs/universe-readiness-20261215/snapshot/stocks.json').read_text())
 return [dict(symbol=s['metadata']['symbol'],isin=s['metadata'].get('isin',''),series=s['metadata'].get('series','EQ')) for s in stocks if s['metadata']['symbol'] in profile['symbols']]

def collect(root,base_profile_path,through,workers=4,cache_root=None):
 """Fetch missing daily archives once for all symbols; never bypass a refusal.

 Weekdays are request candidates, not a certified trading calendar. Archive
 absence is UNAVAILABLE, never proof of a holiday. Source actions overlap30days.
 """
 root=Path(root).resolve();through=date.fromisoformat(through).isoformat()
 if type(workers) is not int or not 1<=workers<=4:raise ValueError('One to four source workers required')
 profile=json.loads(Path(base_profile_path).read_text());store=DatasetStore(cache_root or root/'data/backtest_refresh_sources');universe=_universe(root,profile)
 ends=[e['source_end'] for e in profile['symbols'].values() if e.get('source_end')]
 start=(date.fromisoformat(min(ends))+timedelta(days=1)).isoformat();action_start=(date.fromisoformat(min(ends))-timedelta(days=30)).isoformat()
 benchmark_profile=root/profile.get('benchmark_profile','config/research/benchmark_nifty50_v1.json');bp=json.loads(benchmark_profile.read_text());benchmark_start=(date.fromisoformat(bp['observed_to'])+timedelta(days=1)).isoformat()
 if date.fromisoformat(through)-date.fromisoformat(start)>timedelta(days=366):raise ValueError('Refresh gap exceeds366calendar days; explicit historical backfill required')
 result=dict(schema=SCHEMA,requested_through=through,start=start,stock_rows=[],actions=[],benchmark_rows=[],receipts=[],action_rejected_rows=[],action_outside_rows=[],calendar_completeness_certified=False)
 def request(job):
  kind,url,begin,end=job;receipt=dict(component=kind,start=begin,end=end,url=url)
  try:
   capture=PublicHTTP(store,timeout=12).get(url,max_age_seconds=3600);body=store.read_capture(capture)
   receipt.update(capture=capture,source_path=str(store.object_path(capture['sha256'])))
   if kind=='prices':rows=parse_prices(body,capture['sha256'],universe,begin)
   elif kind=='benchmark':rows=parse_benchmark(body,capture['sha256'],begin,end)
   else:
    parsed=parse_api_rows(json.loads(body),capture['sha256'],profile['symbols'],start=begin,end=end);rows=group_events(parsed['accepted']);receipt['rejected_rows']=parsed['rejected'];receipt['outside_rows']=parsed['outside']
   receipt.update(status='SUCCESS' if rows else 'EMPTY_RESPONSE_NOT_COMPLETENESS_PROOF',rows=len(rows));return kind,rows,receipt
  except Exception as exc:
   receipt.update(status='UNAVAILABLE',error=f'{type(exc).__name__}: {exc}');return kind,[],receipt
 jobs=[];day=date.fromisoformat(start)
 while day<=date.fromisoformat(through):
  if day.weekday()<5:jobs.append(('prices',archive_url(day.isoformat()),day.isoformat(),day.isoformat()))
  day+=timedelta(days=1)
 if action_start<=through:jobs.append(('actions','https://www.nseindia.com/api/corporates-corporateActions?'+urlencode(dict(index='equities',from_date=date.fromisoformat(action_start).strftime('%d-%m-%Y'),to_date=date.fromisoformat(through).strftime('%d-%m-%Y'))),action_start,through))
 if benchmark_start<=through:jobs.append(('benchmark','https://www.nseindia.com/api/historicalOR/indicesHistory?'+urlencode(dict(indexType='NIFTY 50',**{'from':date.fromisoformat(benchmark_start).strftime('%d-%m-%Y'),'to':date.fromisoformat(through).strftime('%d-%m-%Y')})),benchmark_start,through))
 with ThreadPoolExecutor(max_workers=workers) as pool:
  for kind,rows,receipt in pool.map(request,jobs):
   result['receipts'].append(receipt)
   result[{'prices':'stock_rows','actions':'actions','benchmark':'benchmark_rows'}[kind]].extend(rows)
 result['requests']=len(jobs)
 return result
