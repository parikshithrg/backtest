"""Targeted public-source follow-up; no broker connection or strategy run."""
import concurrent.futures
import argparse
import csv
import importlib.util
import json
import threading
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('verification_fetch',ROOT/'scripts/verify_reliance_sources.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.RAW=ROOT/'data/raw/RELIANCE/followup-2026-11-23'
module.RAW.mkdir(parents=True,exist_ok=True)

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--archive-probes',action='store_true')
 parser.add_argument('--remaining-archives',action='store_true')
 parser.add_argument('--older-dividends',action='store_true')
 args=parser.parse_args()
 dates=['2015-09-15','2015-10-16','2015-11-30','2017-07-10','2025-03-18','2025-05-02']
 jobs={}
 for ds in dates:
  d=datetime.strptime(ds,'%Y-%m-%d')
  jobs[f'press_bhavcopy_{d:%Y%m%d}.zip']=f'https://nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PR{d:%d%m%y}.zip'
 jobs['ril_bonus_allotment_2024.pdf']='https://www.ril.com/sites/default/files/2024-10/SE_29102024.pdf'
 jobs['ril_first_call_update_2021.pdf']='https://www.ril.com/sites/default/files/2022-12/UpdateFirstCall09062021.pdf'
 jobs['ril_final_call_notice_2021.pdf']='https://www.ril.com/sites/default/files/2023-01/Newsclippings13112021.pdf'
 jobs['delivery_conflict_20170710.csv']='https://nsearchives.nseindia.com/products/content/sec_bhavdata_full_10072017.csv'
 jobs['press_turnover_20200713.zip']='https://nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PR130720.zip'
 if args.archive_probes:
  jobs={}
  for ds in ['2012-03-21','2014-09-01','2016-01-12']:
   d=datetime.strptime(ds,'%Y-%m-%d').date()
   jobs[f'recheck_bhavcopy_{d:%Y%m%d}.zip']=module.archive_url(d)
 if args.older_dividends:
  jobs={}
  for ds in ['2000-04-06','2001-04-26','2002-10-23','2003-05-23','2004-05-20']:
   d=datetime.strptime(ds,'%Y-%m-%d')
   jobs[f'press_dividend_{d:%Y%m%d}.zip']=f'https://nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PR{d:%d%m%y}.zip'
 if args.remaining_archives:
  jobs={}
  for r in csv.DictReader((ROOT/'outputs/reliance-verification-2026-11-23/unverified_archive_dates.csv').open()):
   d=datetime.strptime(r['session_date'],'%Y-%m-%d').date()
   jobs[f'recheck_bhavcopy_{d:%Y%m%d}.zip']=module.archive_url(d)
 stop=threading.Event();lock=threading.Lock();denied=0
 def guarded_fetch(item):
  nonlocal denied
  if stop.is_set():return {'file':item[0],'url':item[1],'success':False,'skipped':'archive_access_circuit_breaker'}
  r=module.fetch(item)
  if args.remaining_archives:
   with lock:
    denied=denied+1 if r.get('status_code')==403 else 0
    if denied>=6:stop.set()
  return r
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  results=[]
  for i,r in enumerate(pool.map(guarded_fetch,jobs.items()),1):
   results.append(r)
   if not args.remaining_archives or i%200==0:print(i,r['file'],r.get('status_code'),flush=True)
 name='remaining_archives_manifest.json' if args.remaining_archives else ('archive_probes_manifest.json' if args.archive_probes else ('older_dividends_manifest.json' if args.older_dividends else 'manifest.json'))
 (module.RAW/name).write_text(json.dumps(results,indent=2)+'\n')
 print('Finished',len(results),'ok',sum(r.get('success',False) for r in results),'skipped',sum('skipped' in r for r in results),flush=True)

if __name__=='__main__':main()
