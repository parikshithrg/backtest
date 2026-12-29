"""Normalise captured sources and audit data only. Does not run any strategy."""
import csv
import hashlib
import io
import json
import re
import subprocess
import zipfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/RELIANCE/2026-11-23'
OUT=ROOT/'data/processed/RELIANCE'
DOC=ROOT/'docs/reliance'
OUT.mkdir(parents=True,exist_ok=True)
CUTOFF='2026-11-20'
LISTING='1995-11-29'
CAPITAL_URL='https://rilstaticasset.akamaized.net/sites/default/files/reports/Build-up-of-Equity-Share-Capital.pdf'
ACTION_URL='https://www.nseindia.com/api/corporates-corporateActions?index=equities&symbol=RELIANCE&from_date=01-01-1977&to_date=23-11-2026'
PRICE_FIELDS=['session_date','symbol','exchange','series','currency','open','high','low','close','previous_close','volume','turnover_inr','vwap','trades','deliverable_quantity','delivery_percent','price_basis','source_file','source_url']

def write_csv(name,rows,fields=None):
 rows=list(rows)
 if fields is None: fields=list(rows[0]) if rows else []
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields)
  w.writeheader();w.writerows(rows)

def metadata(file):return json.loads((RAW/(file+'.metadata.json')).read_text())
def parse_date(s):
 if not s or s=='-':return ''
 for fmt in ['%d-%b-%Y','%d-%B-%Y','%Y-%m-%d']:
  try:return datetime.strptime(s,fmt).date().isoformat()
  except ValueError:pass
 raise ValueError(s)

def nse_row(r,file):
 return dict(zip(PRICE_FIELDS,[parse_date(r['mTIMESTAMP']),'RELIANCE','NSE','EQ','INR',
  r['CH_OPENING_PRICE'],r['CH_TRADE_HIGH_PRICE'],r['CH_TRADE_LOW_PRICE'],r['CH_CLOSING_PRICE'],
  r.get('CH_PREVIOUS_CLS_PRICE'),r.get('CH_TOT_TRADED_QTY'),r.get('CH_TOT_TRADED_VAL'),r.get('VWAP'),
  r.get('CH_TOTAL_TRADES'),r.get('COP_DELIV_QTY'),r.get('COP_DELIV_PERC'),
  'exchange_reported_unadjusted',file,metadata(file)['url']]))

def bhav_rows(file):
 with zipfile.ZipFile(RAW/file) as z:
  for name in z.namelist():
   if not name.lower().endswith('.csv'):continue
   for r in csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig'))):
    if (r.get('SYMBOL') or r.get('TckrSymb'))!='RELIANCE':continue
    if (r.get('SERIES') or r.get('SctySrs'))!='EQ':continue
    modern='TradDt' in r
    fields=['OpnPric','HghPric','LwPric','ClsPric','PrvsClsgPric','TtlTradgVol','TtlTrfVal'] if modern else ['OPEN','HIGH','LOW','CLOSE','PREVCLOSE','TOTTRDQTY','TOTTRDVAL']
    values=[float(r[k]) for k in fields]
    values[5]=int(values[5])
    return dict(zip(PRICE_FIELDS,[parse_date(r['TradDt'] if modern else r['TIMESTAMP']),'RELIANCE','NSE','EQ','INR',*values,None,
     int(r['TtlNbOfTxsExctd']) if modern and r.get('TtlNbOfTxsExctd') else None,None,None,
     'exchange_reported_unadjusted',file,metadata(file)['url']]))
 return None

def category(text):
 t=text.lower()
 if 'bonus' in t:return 'bonus'
 if 'rights' in t:return 'rights_issue'
 if 'bought back' in t:return 'buyback_extinguishment'
 if 'forfeited' in t:return 'forfeiture'
 if 'merged' in t or 'shareholders of' in t:return 'merger_allotment'
 if 'esos' in t:return 'employee_share_allotment'
 if 'warrant' in t:return 'warrant_conversion'
 if 'debenture' in t or 'ecb' in t:return 'debt_conversion'
 if 'loan' in t:return 'loan_conversion'
 if 'gdr' in t:return 'gdr_issue'
 return 'other_capital_change'

def capital_table():
 rows=[];current=None
 pages=(DOC/'share_capital_source.txt').read_text().split('\f')
 for page_index,text in enumerate(pages[:4],1):
  for line in text.splitlines():
   s=line.strip()
   if s.startswith('Total Equity Shares'):break
   if not s or s.startswith(('Build-Up','Particulars','Regd.','Phone','CIN-')):continue
   parts=re.split(r'\s{2,}',s)
   # PDF extraction sometimes leaves only one space between date and share count.
   if len(parts)==2:
    joined=re.fullmatch(r'(.+?,\s*\d{4})\s+(-?[\d,]+)',parts[1])
    if joined:parts=[parts[0],joined[1],joined[2]]
   if len(parts)>=2 and re.fullmatch(r'-?[\d,]+',parts[-1]):
    amount=int(parts[-1].replace(',',''))
    if len(parts)>=3:description,reported_date=' '.join(parts[:-2]),parts[-2]
    elif re.match(r'(January|February|March|April|May|June|July|August|September|October|November|December)\b',parts[0]):
     description=current['description'] if current else 'Unresolved continuation'
     reported_date=parts[0]
    else:description,reported_date=parts[0],''
    current={'description':description,'date_as_reported':reported_date,'date_basis':'allotment_or_capital_change_not_ex_date','exact_date':'','shares_change':amount,'event_type':'','source_page':page_index,'source_url':CAPITAL_URL}
    rows.append(current)
   elif current:
    current['description']+=' '+s
 for r in rows:
  r['event_type']=category(r['description'])
  t=r['date_as_reported']
  if not t:
   dates=re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December)\s*\d{1,2},?\s*\d{4}',r['description'])
   if dates:t=' to '.join(dates);r['date_as_reported']=t
  if ' to ' not in t:
   t=re.sub(r',\s*',', ',t)
   try:r['exact_date']=datetime.strptime(t,'%B %d, %Y').date().isoformat()
   except ValueError:pass
 write_csv('company_capital_changes.csv',rows)
 return rows

def dividends():
 rows=[];fy=''
 for line in (DOC/'dividend_table_source.txt').read_text().splitlines():
  match=re.match(r'^\s*\d+\.\s+(\d{4}-\d{2,4})\s+(.+?)\s+(\d+(?:\.\d+)?)\*?\s+\d+\s*$',line)
  partly=re.match(r'^\s*(Final \(Partly Paid-up\))\s+(\d+(?:\.\d+)?)\*?\s+\d+\s*$',line)
  if match:fy,kind,value=match.groups()
  elif partly:kind,value=partly.groups()
  else:continue
  rows.append({'financial_year':fy,'dividend_type':kind,'nominal_dividend_inr':float(value),'amount_basis':'as_reported_per_share_at_time_not_back_adjusted','ex_date':'','record_date':'','note':'Financial year is not an ex-date. Partly paid-up shares are separate securities.','source_url':metadata('doc_ril_dividend_history.pdf')['url']})
 write_csv('company_dividends_by_financial_year.csv',rows)
 return rows

def main():
 DOC.mkdir(parents=True,exist_ok=True)
 for source,target in [('doc_ril_share_capital.pdf','share_capital_source.txt'),('doc_ril_dividend_history.pdf','dividend_table_source.txt'),('doc_ril_annual_report_2001.pdf','annual_report_2001_source.txt')]:
  subprocess.run(['pdftotext','-layout',str(RAW/source),str(DOC/target)],check=True,capture_output=True)
 raw_rows=defaultdict(list);chunks=[]
 for f in sorted(RAW.glob('nse_daily_*.json')):
  if '.metadata.' in f.name:continue
  start,end=f.stem.removeprefix('nse_daily_').split('_')
  data=json.loads(f.read_text())['data']
  assert len(data)<70,(f.name,'possible response truncation')
  for r in data:
   assert r['CH_SYMBOL']=='RELIANCE' and r['CH_SERIES']=='EQ'
   row=nse_row(r,f.name)
   assert start<=row['session_date']<=end
   raw_rows[row['session_date']].append((row,r))
  chunks.append({'from':start,'to':end,'rows':len(data),'file':f.name})
 assert chunks[0]['from']==LISTING and chunks[-1]['to']==CUTOFF
 for a,b in zip(chunks,chunks[1:]):assert date.fromisoformat(a['to'])+timedelta(days=1)==date.fromisoformat(b['from'])
 duplicate_audit=[];prices={}
 for d,items in raw_rows.items():
  assert all(r==items[0][1] for row,r in items),'conflicting duplicate on '+d
  prices[d]=items[0][0]
  if len(items)>1:duplicate_audit.append({'session_date':d,'extra_rows':len(items)-1,'resolution':'identical raw rows deduplicated','source_file':items[0][0]['source_file']})
 archive_checks=[]
 for f in sorted(RAW.glob('archive_bhavcopy_*.zip')):
  r=bhav_rows(f.name)
  if not r:continue
  d=r['session_date']
  if d in prices:
   diffs={k:{'history':prices[d][k],'bhavcopy':r[k]} for k in ['open','high','low','close','previous_close','volume','turnover_inr'] if abs(float(prices[d][k] or 0)-float(r[k] or 0))>.011}
   archive_checks.append({'session_date':d,'result':'match' if not diffs else 'conflict','differences':json.dumps(diffs),'archive_file':f.name,'history_file':prices[d]['source_file']})
  elif LISTING<=d<=CUTOFF:prices[d]=r
 ordered=[prices[d] for d in sorted(prices) if LISTING<=d<=CUTOFF]
 ohlc_issues=[];previous_issues=[];prev=None
 for r in ordered:
  o,h,l,c=[r[k] for k in ['open','high','low','close']]
  if not (all(isinstance(v,(int,float)) and v>0 for v in [o,h,l,c]) and l<=min(o,c)<=max(o,c)<=h):ohlc_issues.append(r['session_date'])
  assert r['volume'] is not None and r['volume']>=0
  if prev and abs((r['previous_close'] or 0)-prev['close'])>.011:
   previous_issues.append({'session_date':r['session_date'],'previous_observed_session':prev['session_date'],'previous_observed_close':prev['close'],'reported_previous_close':r['previous_close'],'status':'source_discrepancy_preserved_not_repaired'})
  prev=r
 assert not ohlc_issues
 write_csv('daily_prices_nse.csv',ordered,PRICE_FIELDS)
 write_csv('duplicate_rows_audit.csv',duplicate_audit)
 write_csv('bhavcopy_crosschecks.csv',archive_checks)
 write_csv('previous_close_discrepancies.csv',previous_issues)
 # Keep the secondary series separate: neither its close nor dividend amounts are nominal historical quotes.
 y=json.loads((RAW/'yahoo_nse_daily.json').read_text())['chart']['result'][0]
 q=y['indicators']['quote'][0];adj=y['indicators']['adjclose'][0]['adjclose']
 secondary=[];rejected=[]
 for i,t in enumerate(y['timestamp']):
  d=datetime.fromtimestamp(t,ZoneInfo('Asia/Kolkata')).date().isoformat()
  r={'session_date':d,**{k:v[i] for k,v in q.items()},'provider_adjusted_close':adj[i],'price_basis':'provider_adjusted_unverified_not_exchange_raw','admission':'quarantined_do_not_backtest','source_url':metadata('yahoo_nse_daily.json')['url']}
  if d>CUTOFF:rejected.append({'session_date':d,'reason':'current_session_not_completed_at_retrieval'});continue
  secondary.append(r)
 write_csv('daily_prices_yahoo_comparison_only.csv',secondary)
 write_csv('excluded_current_session.csv',rejected)
 yevents=[]
 for family,events in y.get('events',{}).items():
  for e in events.values():yevents.append({'event_family':family,'reported_event_date':datetime.fromtimestamp(e['date'],ZoneInfo('Asia/Kolkata')).date().isoformat(),'amount':e.get('amount'),'ratio':e.get('splitRatio'),'status':'vendor_event_not_verified_legal_classification','source_url':metadata('yahoo_nse_daily.json')['url']})
 write_csv('yahoo_action_observations.csv',yevents)
 actions=[]
 for r in json.loads((RAW/'nse_actions_all.json').read_text()):
  assert r['symbol']=='RELIANCE' and r['series']=='EQ'
  purpose=r['subject'].strip();low=purpose.lower()
  kind='cash_dividend' if 'div' in low else ('bonus' if 'bonus' in low else ('rights_issue' if 'rights' in low else ('demerger' if 'demerger' in low else 'meeting_other')))
  amount=re.search(r'Rs\.?\s*(\d+(?:\.\d+)?)',purpose,re.I)
  ratio=re.search(r'(\d+)\s*:\s*(\d+)',purpose)
  actions.append({'event_type':kind,'ex_date':parse_date(r['exDate']),'record_date':parse_date(r['recDate']),'purpose':purpose,'nominal_cash_amount_inr':float(amount[1]) if amount and kind=='cash_dividend' else '',
   'entitlement_ratio':f'{ratio[1]}:{ratio[2]}' if ratio else '',
   'status':'official_observation_adjustment_not_applied','source_url':ACTION_URL})
 actions.sort(key=lambda r:r['ex_date'])
 write_csv('nse_corporate_actions.csv',actions)
 cap=capital_table();divs=dividends()
 bonus=[]
 for fy,ratio,allot,ex in [('1980-81','3:5','1980-09-19',''),('1983-84','6:10','1983-09-30',''),('1997-98','1:1','1997-12-20',''),('2009-10','1:1','2009-11-28','2009-11-26'),('2017-18','1:1','2017-09-13','2017-09-07'),('2024-25','1:1','2024-10-29','2024-10-28')]:
  bonus.append({'financial_year':fy,'bonus_ratio_new_to_held':ratio,'allotment_date':allot,'confirmed_nse_ex_date':ex,'vendor_reported_date':'1997-10-27' if fy=='1997-98' else '',
   'observed_nse_price_discontinuity':'1997-11-05' if fy=='1997-98' else '',
   'review_status':'ex_date_conflict_requires_reconciliation' if fy=='1997-98' else ('ex_date_not_obtained' if not ex else 'official_nse_ex_date_obtained'),
   'source_url':CAPITAL_URL,'ex_date_source_url':ACTION_URL if ex else ''})
 write_csv('bonus_history.csv',bonus)
 # Corporate reorganisation dates are distinct from share-allotment dates.
 reorganisations=[
 {'event_type':'demerger','effective_date':'2005-12-21','ex_or_price_discovery_date':'2006-01-18','record_date':'2006-01-25','entitlement':'one share in each of four resulting companies per eligible RIL share, subject to scheme exceptions','source_url':metadata('doc_nse_demerger_2006.html')['url'],'note':'Do not interpret the parent-price drop as the entire shareholder loss; resulting-company value and availability require reconciliation.'},
 {'event_type':'demerger','effective_date':'2023-07-01','ex_or_price_discovery_date':'2023-07-20','record_date':'2023-07-20','entitlement':'1 RSIL/Jio Financial Services share per RIL share','source_url':metadata('doc_ril_demerger_2023.pdf')['url'],'note':'Record date and ratio confirmed by issuer; ex-date confirmed by NSE circular FAOP57525. No total-return reconstruction performed.'},
 {'event_type':'rights_issue','effective_date':'','ex_or_price_discovery_date':'2020-05-13','record_date':'2020-05-14','entitlement':'1:15 at INR 1257 per rights share; INR 314.25 initially payable, balance by calls','source_url':metadata('ril_rights_2020.pdf')['url'],'note':'NSE confirms ex-date. Rights entitlements and subscription cash must be accounted separately; not a free bonus.'}]
 write_csv('major_reorganisations_and_rights.csv',reorganisations)
 # Weekday absences are candidates, not asserted missing exchange sessions.
 gaps=[];d=date.fromisoformat(LISTING)
 while d<=date.fromisoformat(CUTOFF):
  if d.weekday()<5 and d.isoformat() not in prices:
   gaps.append({'date':d.isoformat(),'status':'no_observation_calendar_or_suspension_not_independently_classified'})
  d+=timedelta(days=1)
 write_csv('weekday_absences_for_calendar_review.csv',gaps)
 yextra=[r for r in secondary if r['session_date'] not in prices and r['close'] is not None]
 report={'symbol':'RELIANCE','exchange':'NSE','isin':'INE002A01018','currency':'INR','timeframe':'1d','timezone':'Asia/Kolkata',
  'collection_as_of':'2026-11-23','latest_completed_session_cutoff':CUTOFF,'nse_listing_date':LISTING,
  'original_bse_listing_month':'1978-01','original_bse_listing_day':'not_obtained','ipo_year':1977,
  'first_session':ordered[0]['session_date'],'last_session':ordered[-1]['session_date'],'sessions':len(ordered),
  'year_counts':dict(sorted(Counter(r['session_date'][:4] for r in ordered).items())),
  'history_api_chunks':len(chunks),'history_api_rows_before_deduplication':sum(c['rows'] for c in chunks),'identical_duplicate_rows_removed':sum(r['extra_rows'] for r in duplicate_audit),
  'conflicting_duplicate_rows':0,'invalid_ohlc_rows':len(ohlc_issues),'previous_close_discrepancies':previous_issues,
  'bhavcopy_overlap_checks':len(archive_checks),'bhavcopy_conflicts':[r for r in archive_checks if r['result']=='conflict'],
  'nse_action_records':len(actions),'nse_actions_by_type':dict(Counter(r['event_type'] for r in actions)),
  'company_bonus_issues':len(bonus),'company_capital_change_rows':len(cap),'capital_changes_sum':sum(r['shares_change'] for r in cap),'company_reported_total_equity_shares_2026_04_16':13532538722,
  'company_dividend_rows':len(divs),'company_dividend_ex_dates':'not supplied by fiscal-year table; NSE ex-dates kept separately',
  'secondary_extra_dates':len(yextra),'secondary_extra_dates_with_positive_volume':sum((r['volume'] or 0)>0 for r in yextra),
  'excluded_current_session_rows':len(rejected),'weekday_absence_candidates':len(gaps),
  'backtest_admission':'BLOCKED_pending_corporate_action_reconciliation_and_calendar_review',
  'adjustment_policy':'No new adjustments applied. NSE exchange-reported quotes retained. Secondary adjusted series quarantined.',
  'limitations':['Daily BSE prices from original January 1978 listing to NSE listing have not been obtained. No synthetic extension or BSE/NSE splice.',
   '1997 bonus event date conflict: vendor reports 27 October, NSE quotes show approximately half-price transition on 5 November. Allotment date is 20 December. These are distinct observations, not interchangeable dates.',
   'Full exchange-session calendar not independently reconciled. Weekday absences are not automatically missing data.',
   'Nominal dividends before fiscal year 1989-90 and exact older ex/payment dates are incomplete.',
   'Price and total-return adjustments for demergers/rights/dividends have not been reconstructed. No double adjustment or assumption that bonus equals legal stock split.',
   'Capital register is dated through 16 April 2026; no assertion of complete later capital-issuance coverage.',
   'Market news can affect prices but this action register is not an exhaustive causal news history.'],
  'backtests_run':0}
 (DOC/'data_quality.json').write_text(json.dumps(report,indent=2)+'\n')
 # The capital reconstruction is an extraction control, not a performance test.
 report['capital_sum_matches_reported_total']=report['capital_changes_sum']==report['company_reported_total_equity_shares_2026_04_16']
 assert report['capital_sum_matches_reported_total'], 'Capital table extraction does not reconcile to issuer total'
 (DOC/'data_quality.json').write_text(json.dumps(report,indent=2)+'\n')
 manifest=[]
 for f in sorted(RAW.glob('*')):
  if f.is_file() and not f.name.endswith('.metadata.json') and 'manifest' not in f.name:
   m=metadata(f.name)
   assert hashlib.sha256(f.read_bytes()).hexdigest()==m['sha256'],f.name
   manifest.append(m)
 (DOC/'source_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for f in sorted(OUT.glob('*.csv')):
  with f.open(newline='') as stream:list(csv.DictReader(stream))
 print(json.dumps({k:report[k] for k in ['first_session','last_session','sessions','history_api_chunks','identical_duplicate_rows_removed','bhavcopy_overlap_checks','bhavcopy_conflicts','company_capital_change_rows','capital_changes_sum','capital_sum_matches_reported_total','company_dividend_rows','backtests_run']},indent=2))

if __name__=='__main__':main()
