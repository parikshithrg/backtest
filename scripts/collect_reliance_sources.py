"""Capture public Reliance-only sources. No strategy evaluation or broker access."""
import concurrent.futures
import argparse
import hashlib
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/RELIANCE/2026-11-23'
RAW.mkdir(parents=True, exist_ok=True)
HEADERS = {'User-Agent': 'Mozilla/5.0', 'Accept': '*/*', 'Referer': 'https://www.nseindia.com/'}
SOURCES = {
 'doc_ril_share_capital.pdf': 'https://rilstaticasset.akamaized.net/sites/default/files/reports/Build-up-of-Equity-Share-Capital.pdf',
 'doc_ril_dividends.html': 'https://www.ril.com/investors/shares/dividend-shares',
 'doc_nse_demerger_2006.html': 'https://archives.nseindia.com/content/circulars/cmtr7014.htm',
 'doc_ril_demerger_2023.pdf': 'https://www.ril.com/sites/default/files/2023-08/Update%20on%20the%20Scheme%20of%20Arrangement.pdf',
 'doc_nse_demerger_2023.pdf': 'https://nsearchives.nseindia.com/content/circulars/FAOP57525.pdf',
 'doc_ril_bonus_1997.pdf': 'https://www.ril.com/sites/default/files/2022-12/1997.pdf',
 'doc_ril_dividend_history.pdf': 'https://rilstaticasset.akamaized.net/sites/default/files/2024-05/RIL-dividend-history-since-1990_0.pdf',
 'doc_ril_annual_report_2001.pdf': 'https://www.bseindia.com/HIS_ANN_RPT/HISTANNR/2001/RELIANCE_INDS_LTD-500325-MARCH-2001.PDF',
 'nse_equity_security_master.csv': 'https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv',
 'ril_share_capital_2024.pdf': 'https://www.ril.com/sites/default/files/2024-07/Build-up-of-Equity-Share-Capital.pdf',
 'ril_rights_letter_offer_2020.pdf': 'https://www.citigroup.com/rcs/citigpa/storage/public/India/regulatory-disclosures/RIL_Letter_of_Offer_for_Residents.pdf',
 'nse_history_1996_probe.json': 'https://www.nseindia.com/api/historicalOR/generateSecurityWiseHistoricalData?from=01-01-1996&to=31-12-1996&symbol=RELIANCE&type=priceVolumeDeliverable&series=EQ',
 'nse_history_recent_probe.json': 'https://www.nseindia.com/api/historicalOR/generateSecurityWiseHistoricalData?from=01-11-2026&to=20-11-2026&symbol=RELIANCE&type=priceVolumeDeliverable&series=EQ',
 'nse_bhavcopy_19951129.zip': 'https://nsearchives.nseindia.com/content/historical/EQUITIES/1995/NOV/cm29NOV1995bhav.csv.zip',
 'nse_bhavcopy_19960101.zip': 'https://nsearchives.nseindia.com/content/historical/EQUITIES/1996/JAN/cm01JAN1996bhav.csv.zip',
 'yahoo_nse_daily.json': 'https://query1.finance.yahoo.com/v8/finance/chart/RELIANCE.NS?period1=0&period2=1795478400&interval=1d&events=div%2Csplits%2CcapitalGains',
 'yahoo_bse_daily.json': 'https://query1.finance.yahoo.com/v8/finance/chart/RELIANCE.BO?period1=0&period2=1795478400&interval=1d&events=div%2Csplits%2CcapitalGains',
 'nse_quote.json': 'https://www.nseindia.com/api/quote-equity?symbol=RELIANCE',
 'nse_actions_all.json': 'https://www.nseindia.com/api/corporates-corporateActions?index=equities&symbol=RELIANCE&from_date=01-01-1977&to_date=23-11-2026',
 'nse_history_probe.json': 'https://www.nseindia.com/api/historicalOR/generateSecurityWiseHistoricalData?from=01-11-1995&to=31-12-1995&symbol=RELIANCE&type=priceVolumeDeliverable&series=ALL',
 'nse_history_legacy_probe.json': 'https://www.nseindia.com/api/historical/cm/equity?symbol=RELIANCE&series=%5B%22EQ%22%5D&from=01-11-1995&to=31-12-1995',
 'ril_share_capital.pdf': 'https://www.ril.com/sites/default/files/2025-01/Build-up-of-Equity-Share-Capital.pdf',
 'ril_history.html': 'https://www.ril.com/about/our-history',
 'ril_shareholders.html': 'https://www.ril.com/investors/shareholders-information',
 'ril_financial_results.html': 'https://www.ril.com/investors/financial-reporting',
 'ril_rights_2020.pdf': 'https://www.ril.com/sites/default/files/2023-01/REG8418052020.pdf',
 'ril_corporate_governance_2009.pdf': 'https://www.ril.com/sites/default/files/2022-12/corp_gov_report2008_09.pdf',
}

def collect(item):
 name,url=item
 path=RAW/name
 meta=RAW/(name+'.metadata.json')
 if path.exists() and meta.exists():
  return json.loads(meta.read_text())
 record={'file':name,'url':url,'retrieved_at_utc':datetime.now(timezone.utc).isoformat()}
 try:
  response=requests.get(url,headers=HEADERS,timeout=35)
  record.update(status_code=response.status_code,final_url=response.url,content_type=response.headers.get('Content-Type'),bytes=len(response.content))
  record['success']=response.ok
  if response.ok:
   path.write_bytes(response.content)
   record['sha256']=hashlib.sha256(response.content).hexdigest()
  else:
   record['error_excerpt']=response.text[:180]
 except requests.RequestException as e:
  record.update(success=False,error=str(e)[:250])
 meta.write_text(json.dumps(record,indent=2)+'\n')
 print(name,record.get('status_code'),record.get('bytes'),flush=True)
 return record

if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--history',action='store_true')
 parser.add_argument('--documents',action='store_true')
 parser.add_argument('--archives',action='store_true')
 args=parser.parse_args()
 jobs=dict(SOURCES)
 if args.documents:
  jobs={k:v for k,v in jobs.items() if k.startswith('doc_')}
 if args.archives:
  jobs={}
  start=date(1995,11,29)
  days=[]
  while start<=date(1995,12,31):
   days.append(start)
   start+=timedelta(days=1)
  days += [date.fromisoformat(d) for d in ['1996-07-05','1996-07-08','1996-07-19','1996-07-22','1997-02-28','1997-03-01','1997-10-27','1997-11-04','1997-11-05','1997-11-06','2006-01-18','2009-11-26','2017-09-07','2020-05-13','2023-07-20','2024-10-28','2026-11-20']]
  for d in days:
   if d>=date(2024,7,8):
    url=f'https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip'
   else:
    month=d.strftime('%b').upper()
    url=f'https://nsearchives.nseindia.com/content/historical/EQUITIES/{d.year}/{month}/cm{d.day:02d}{month}{d.year}bhav.csv.zip'
   jobs[f'archive_bhavcopy_{d:%Y%m%d}.zip']=url
 if args.history:
  start=date(1995,11,29)
  cutoff=date(2026,11,20)  # Exclude current, incomplete India session.
  while start<=cutoff:
   end=min(start+timedelta(days=74),cutoff)
   name=f'nse_daily_{start.isoformat()}_{end.isoformat()}.json'
   jobs[name]=('https://www.nseindia.com/api/historicalOR/generateSecurityWiseHistoricalData'
      f'?from={start:%d-%m-%Y}&to={end:%d-%m-%Y}&symbol=RELIANCE&type=priceVolumeDeliverable&series=EQ')
   start=end+timedelta(days=1)
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  results=list(pool.map(collect,jobs.items()))
 manifest='archives_manifest.json' if args.archives else ('documents_manifest.json' if args.documents else 'download_manifest.json')
 (RAW/manifest).write_text(json.dumps(results,indent=2)+'\n')
