#!/usr/bin/env python3
"""Public NSE quarter-window index archive; four bounded workers, raw responses retained."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import date
import json,urllib.request,urllib.parse,time,hashlib,threading
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'data/sector_index_sma200_v1';LOCK=threading.Lock()
MAPPING={'Financial Services':'NIFTY FINANCIAL SERVICES','Capital Goods':'NIFTY CAPITAL GOODS','Healthcare':'NIFTY HEALTHCARE INDEX','Automobile and Auto Components':'NIFTY AUTO','Fast Moving Consumer Goods':'NIFTY FMCG','Chemicals':'NIFTY CHEMICALS','Information Technology':'NIFTY IT','Consumer Services':'NIFTY CONSUMER SERVICES','Metals & Mining':'NIFTY METAL','Power':'NIFTY POWER','Oil Gas & Consumable Fuels':'NIFTY OIL & GAS','Consumer Durables':'NIFTY CONSUMER DURABLES','Realty':'NIFTY REALTY','Construction':'NIFTY CONSTRUCTION','Construction Materials':'NIFTY CEMENT','Telecommunication':'NIFTY TELECOMMUNICATIONS','Media Entertainment & Publication':'NIFTY MEDIA'}
def fetch(job):
 name,start,end=job;key=name.replace(' & ','_').replace(' ','_')+'_'+start.isoformat()+'_'+end.isoformat();p=OUT/'nse_history'/f'{key}.json';meta=p.with_suffix('.metadata.json');url='https://www.nseindia.in/api/historicalOR/indicesHistory?'+urllib.parse.urlencode({'indexType':name,'from':start.strftime('%d-%m-%Y'),'to':end.strftime('%d-%m-%Y')})
 if p.exists() and meta.exists():return json.loads(meta.read_text())
 errors=[]
 for attempt in range(2):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.nseindia.in/'}),timeout=20) as r:b=r.read()
   d=json.loads(b)
   if not isinstance(d.get('data'),list):raise ValueError('Unexpected JSON:'+str(d)[:100])
   if len(d['data'])>=70:raise ValueError('Potential70rowtruncation_in_quarter')
   p.write_bytes(b);result=dict(index=name,start=start.isoformat(),end=end.isoformat(),url=url,path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(b).hexdigest(),rows=len(d['data']),status='SAVED',errors=errors);meta.write_text(json.dumps(result,indent=2)+'\n');time.sleep(.08);return result
  except Exception as e:errors.append(type(e).__name__+':'+str(e)[:200]);time.sleep(.3)
 result=dict(index=name,start=start.isoformat(),end=end.isoformat(),url=url,status='UNAVAILABLE',errors=errors);return result

def main():
 (OUT/'nse_history').mkdir(exist_ok=True);(OUT/'industry_sector_mapping.json').write_text(json.dumps(dict(mapping=MAPPING,unmapped_industries=['Services','Textiles','Diversified'],mapping_scope='CURRENT_BROAD_INDUSTRY_TO_SECTOR_EXPOSURE_INDEX_NOT_HISTORICAL_CONSTITUENT_MEMBERSHIP',source='outputs/universe-readiness-20261215/snapshot/stocks.json',source_catalog='https://www.niftyindices.com/indices/equity/sectoral-indices'),indent=2)+'\n')
 jobs=[]
 for name in sorted(set(MAPPING.values())):
  for y in range(2000,2027):
   for m in [1,4,7,10]:
    start=date(y,m,1);end=date(y,m+3,1)-__import__('datetime').timedelta(days=1) if m<10 else date(y,12,31);end=min(end,date(2026,12,24))
    if start<=end:jobs.append((name,start,end))
 results=[];started=time.time()
 with ThreadPoolExecutor(max_workers=4) as pool:
  fs=[pool.submit(fetch,j) for j in jobs]
  for f in as_completed(fs):
   results.append(f.result())
   if len(results)%100==0:
    print(len(results),'/',len(jobs),'saved rows',sum(r.get('rows',0) for r in results),'errors',sum(r['status']=='UNAVAILABLE' for r in results),flush=True);(OUT/'history_progress.json').write_text(json.dumps(dict(completed=len(results),total=len(jobs),elapsed=round(time.time()-started,1)))+'\n')
 results.sort(key=lambda r:(r['index'],r['start']));manifest=dict(scope='CANONICAL_NSE_SECTOR_INDEX_HISTORY_QUARTERS_2000_2026_NO_PROVIDER_STITCH',jobs=len(jobs),workers=4,results=results,elapsed_seconds=round(time.time()-started,1));(OUT/'history_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(dict(jobs=len(jobs),rows=sum(r.get('rows',0) for r in results),unavailable=sum(r['status']=='UNAVAILABLE' for r in results),elapsed=manifest['elapsed_seconds'])),flush=True)
if __name__=='__main__':main()
