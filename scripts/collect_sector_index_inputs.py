#!/usr/bin/env python3
"""Snapshot public index candles only and fetch public NSE index-close archives."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import date,timedelta
import sqlite3,json,hashlib,urllib.request,urllib.error,time,csv,io
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'data/sector_index_sma200_v1'
DB=Path('/home/parikshith/Documents/Workspace 2.0/data/workspace_market.sqlite3')
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(day):
 name='ind_close_all_'+day.strftime('%d%m%Y')+'.csv';p=OUT/'raw'/name;url='https://nsearchives.nseindia.com/content/indices/'+name
 if p.exists():return dict(session=day.isoformat(),url=url,path=str(p.relative_to(ROOT)),sha256=sha(p.read_bytes()),status='CACHED')
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as r:b=r.read()
  if not b or b'<html' in b[:300].lower():raise ValueError('Non-CSV response')
  rows=list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
  if not rows or not any('Index Name' in row for row in rows):raise ValueError('Unexpected CSV schema')
  p.write_bytes(b);return dict(session=day.isoformat(),url=url,path=str(p.relative_to(ROOT)),sha256=sha(b),status='SAVED',rows=len(rows))
 except Exception as e:return dict(session=day.isoformat(),url=url,status='UNAVAILABLE',error=type(e).__name__+':'+str(e)[:200])
def main():
 OUT.mkdir(exist_ok=True);(OUT/'raw').mkdir(exist_ok=True);target=OUT/'local_sector_candle_snapshot.json'
 if not target.exists():
  c=sqlite3.connect('file:'+str(DB)+'?mode=ro',uri=True);c.row_factory=sqlite3.Row;c.execute('begin')
  instruments=[dict(r) for r in c.execute("select instrument_id,display_name,source,adjustment_status from instruments where kind='index' and instrument_id not in ('index:Nifty 50','index:India VIX') order by instrument_id")]
  records=[]
  for i in instruments:
   records.extend(dict(r) for r in c.execute('select instrument_id,session_date,open,high,low,close,source,retrieved_at,validation_status from candles where instrument_id=? and session_date<=? order by session_date',(i['instrument_id'],'2026-12-24')))
  c.rollback();c.close();target.write_text(json.dumps(dict(scope='PUBLIC_SECTOR_INDEX_CANDLES_ONLY_NO_BROKER_OR_PORTFOLIO_ROWS',origin=str(DB),runtime_dependency=False,instruments=instruments,rows=records),separators=(',',':'))+'\n')
 days=[];d=date(2026,11,16)
 while d<=date(2026,12,24):
  if d.weekday()<5:days.append(d)
  d+=timedelta(days=1)
 with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,days))
 manifest=dict(scope='PUBLIC_LOCAL_INDEX_SNAPSHOT_AND_NSE_DAILY_CLOSE_ARCHIVES',local_snapshot=str(target.relative_to(ROOT)),local_snapshot_sha256=sha(target.read_bytes()),files=results,source_site='https://niftyindices.com/indices/equity/sectoral-indices',no_credentials=True,no_other_project_edits=True)
 (OUT/'collection_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(dict(local_rows=len(json.loads(target.read_text())['rows']),requests=len(results),status_counts={k:sum(r['status']==k for r in results) for k in {r['status'] for r in results}})))
if __name__=='__main__':main()
