import sys,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import DatasetStore,encoded,immutable_write
O=R/'outputs/historical-execution-20261220/brokerage';store=DatasetStore(O/'store')
urls=['https://zerodha.com/z-connect/general/zerodha-going-zero-brokerage','https://zerodha.com/z-connect/business-updates/big-savings-with-zero-brokerage','https://zerodha.com/z-connect/general/12-years-of-zerodha']
def get(url):
 cached=store.cached(url)
 if cached:return cached
 response=requests.get(url,timeout=30)
 if response.status_code!=200:raise ValueError((url,response.status_code))
 return store.capture(url,response.content,status=response.status_code,content_type=response.headers.get('Content-Type',''),final_url=response.url)
with ThreadPoolExecutor(max_workers=3) as pool:records=list(pool.map(get,urls))
immutable_write(O/'captures.json',encoded(records));print(json.dumps([dict(url=x['url'],bytes=x['bytes'],sha256=x['sha256']) for x in records],indent=2))
