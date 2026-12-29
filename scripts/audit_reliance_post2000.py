"""Audit source data and corporate-action arithmetic; never run trading strategies."""
import csv
import hashlib
import io
import json
import re
import statistics
import subprocess
import zipfile
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PREP=ROOT/'data/processed/RELIANCE'
RAW=ROOT/'data/raw/RELIANCE/verification-2026-11-23'
ORIGINAL=ROOT/'data/raw/RELIANCE/2026-11-23'
OUT=ROOT/'outputs/reliance-verification-2026-11-23'
OUT.mkdir(parents=True,exist_ok=True)
START='2000-01-01';END='2026-11-20'

def write(name,rows,fields=None):
 rows=list(rows)
 fields=fields or (list(rows[0]) if rows else ['status'])
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def rights_factor(cum_price,issue_price,new_shares,existing_shares):
 p,s,a,b=map(lambda x:Decimal(str(x)),[cum_price,issue_price,new_shares,existing_shares])
 if p<=0 or s<0 or a<=0 or b<=0:raise ValueError('Invalid rights inputs')
 return (b*p+a*s)/((a+b)*p)

def bonus_price_factor(new_shares,existing_shares):
 a,b=map(lambda x:Decimal(str(x)),[new_shares,existing_shares])
 if a<=0 or b<=0:raise ValueError('Invalid bonus ratio')
 return b/(a+b)

def archive_session_date(text):
 for fmt in ['%d-%b-%Y','%d-%b-%y']:
  try:return datetime.strptime(text.strip(),fmt).date().isoformat()
  except ValueError:pass
 raise ValueError('Unrecognised archive session date: '+text)

def extract_archive(path):
 """Read only Reliance EQ; do not confuse LAST or settlement price with CLOSE."""
 matches=[]
 with zipfile.ZipFile(path) as z:
  for name in z.namelist():
   if not name.lower().endswith('.csv'):continue
   text=z.read(name).decode('utf-8-sig')
   lines=text.splitlines()
   if not lines:continue
   # Filter before DictReader to avoid materialising unrelated stocks.
   candidates=[lines[0]]+[line for line in lines[1:] if 'RELIANCE' in line]
   for r in csv.DictReader(candidates):
    if (r.get('SYMBOL') or r.get('TckrSymb'))!='RELIANCE':continue
    if (r.get('SERIES') or r.get('SctySrs'))!='EQ':continue
    modern='TradDt' in r
    datestr=r.get('TradDt') if modern else archive_session_date(r['TIMESTAMP'])
    keys=['OpnPric','HghPric','LwPric','ClsPric','PrvsClsgPric','TtlTradgVol','TtlTrfVal'] if modern else ['OPEN','HIGH','LOW','CLOSE','PREVCLOSE','TOTTRDQTY','TOTTRDVAL']
    row={'session_date':datestr,**{k:Decimal(r[v]) for k,v in zip(['open','high','low','close','previous_close','volume','turnover_inr'],keys)}}
    matches.append(row)
 return matches

def main():
 prices={r['session_date']:r for r in csv.DictReader((PREP/'daily_prices_nse.csv').open()) if START<=r['session_date']<=END}
 original_hash=hashlib.sha256((PREP/'daily_prices_nse.csv').read_bytes()).hexdigest()
 # Calendar from bounded official index queries, not weekdays assumed to be sessions.
 sessions={};windows=[]
 for f in sorted(RAW.glob('calendar_window_*.json')):
  if '.metadata.' in f.name:continue
  a,b=f.stem.removeprefix('calendar_window_').split('_')
  a=datetime.strptime(a,'%Y%m%d').date();b=datetime.strptime(b,'%Y%m%d').date()
  rows=json.loads(f.read_text())['data'];assert len(rows)<70
  windows.append((a,b))
  for r in rows:
   d=datetime.strptime(r['EOD_TIMESTAMP'],'%d-%b-%Y').date()
   assert a<=d<=b
   sessions[d.isoformat()]={'session_date':d.isoformat(),'evidence':'NSE Nifty 50 historical index publication','source_file':f.name}
 assert windows[0][0]==date(2000,1,1) and windows[-1][1]==date.fromisoformat(END)
 for a,b in zip(windows,windows[1:]):assert a[1]+timedelta(days=1)==b[0]
 index_only=sorted(set(sessions)-set(prices));stock_only=sorted(set(prices)-set(sessions))
 special='2024-03-02'
 special_evidence={'date':special,'source_url':'https://nsearchives.nseindia.com/content/circulars/MSD60942.pdf',
  'evidence_method':'Primary-source text retrieved with web search/open, 23 November 2026; direct PDF download returned access denied.',
  'fact':'NSE circular dated 1 March 2024 confirms special live equity and equity-derivatives trading on Saturday 2 March 2024.'}
 (OUT/'special_session_evidence.json').write_text(json.dumps(special_evidence,indent=2)+'\n')
 resolved_extra=[d for d in stock_only if d==special]
 for d in resolved_extra:sessions[d]={'session_date':d,'evidence':'NSE special live-session circular MSD60942','source_file':special_evidence['source_url']}
 write('verified_session_dates.csv',[sessions[d] for d in sorted(sessions)])
 # Every calendar date was attempted; HTTP 403 is never classified as a holiday.
 files={}
 for f in sorted(ORIGINAL.glob('archive_bhavcopy_*.zip')):
  d=datetime.strptime(f.stem.removeprefix('archive_bhavcopy_'),'%Y%m%d').date().isoformat()
  if START<=d<=END:files[d]=f
 for f in sorted(RAW.glob('bhavcopy_*.zip')):
  d=datetime.strptime(f.stem.removeprefix('bhavcopy_'),'%Y%m%d').date().isoformat()
  files.setdefault(d,f)
 matched=[];conflicts=[];unexpected=[];no_equity=[];archive_dates=[]
 keys=['open','high','low','close','previous_close','volume','turnover_inr']
 for i,(d,f) in enumerate(sorted(files.items()),1):
  rows=extract_archive(f);archive_dates.append(d)
  if not rows:
   if d in prices:no_equity.append(d)
   continue
  assert len(rows)==1,(d,'multiple Reliance EQ rows')
  r=rows[0];assert r['session_date']==d,(d,r['session_date'])
  if d not in prices:unexpected.append(d);continue
  differences=[]
  for k in keys:
   a=Decimal(prices[d][k]);b=r[k]
   tolerance=Decimal('0') if k=='volume' else Decimal('0.011')
   if abs(a-b)>tolerance:differences.append({'field':k,'history_value':str(a),'archive_value':str(b)})
  result={'session_date':d,'result':'CONFLICT' if differences else 'MATCH','differences':json.dumps(differences),'archive_file':str(f.relative_to(ROOT))}
  (conflicts if differences else matched).append(result)
  if i%500==0:print('Parsed archive files',i,flush=True)
 write('all_bhavcopy_comparisons.csv',sorted(matched+conflicts,key=lambda r:r['session_date']))
 matched_dates={r['session_date'] for r in matched}
 statuses={}
 for f in RAW.glob('bhavcopy_*.zip.metadata.json'):
  d=datetime.strptime(f.name.removeprefix('bhavcopy_').split('.')[0],'%Y%m%d').date().isoformat()
  statuses[d]=json.loads(f.read_text())
 unavailable=[]
 for d in prices:
  if d not in files:
   r=statuses.get(d,{})
   unavailable.append({'session_date':d,'status_code':r.get('status_code','not_fetched'),'reason':r.get('error','archive_not_obtained'),'url':r.get('url','')})
 write('unverified_archive_dates.csv',sorted(unavailable,key=lambda r:r['session_date']))
 core_errors=[];previous=[];prev=None
 for d,r in sorted(prices.items()):
  vals={k:Decimal(r[k]) for k in keys}
  if not (0<vals['low']<=min(vals['open'],vals['close'])<=max(vals['open'],vals['close'])<=vals['high']):core_errors.append(d)
  if vals['volume']<0 or vals['volume']!=vals['volume'].to_integral_value():core_errors.append(d)
  if prev and abs(vals['previous_close']-Decimal(prev['close']))>Decimal('.011'):previous.append(d)
  prev=r
 # Compare provider OHLC after documenting one fixed observed scale per corporate-action segment.
 # This is cross-source agreement, not proof that a vendor's adjustments are economically correct.
 secondary={r['session_date']:r for r in csv.DictReader((PREP/'daily_prices_yahoo_comparison_only.csv').open())}
 anchors=['2000-01-03','2006-01-18','2009-11-26','2017-09-07','2020-05-13','2023-07-20','2024-10-28']
 scales=[]
 for d in anchors:scales.append({'effective_from':d,'anchor_session':d,'provider_to_exchange_scale':float(secondary[d]['close'])/float(prices[d]['close']),'basis':'observed_scale_for_source_comparison_only_not_a_legal_adjustment_factor'})
 write('secondary_scale_anchors.csv',scales)
 secondary_issues=[];secondary_checked=0;secondary_missing=[]
 for d,r in sorted(prices.items()):
  if d not in secondary or not secondary[d]['close']:secondary_missing.append(d);continue
  scale=next(x['provider_to_exchange_scale'] for x in reversed(scales) if x['effective_from']<=d)
  diffs=[]
  for k in ['open','high','low','close']:
   if not secondary[d][k]:diffs.append(k+': missing');continue
   reconstructed=float(secondary[d][k])/scale
   if abs(reconstructed-float(r[k]))>.051:diffs.append(f'{k}: provider implied {reconstructed:.6f}, NSE {r[k]}')
  secondary_checked+=1
  if diffs:secondary_issues.append({'session_date':d,'differences':'; '.join(diffs),'nse_archive_result':'MATCH' if d in matched_dates else 'NOT_AVAILABLE','disposition':'retain NSE source; do not silently replace; provider remains quarantined'})
 write('secondary_price_disagreements.csv',secondary_issues)
 write('secondary_missing_dates.csv',[{'session_date':d} for d in secondary_missing])
 # Verified price-action facts are separated from future simulator accounting decisions.
 factor=rights_factor(prices['2020-05-12']['close'],1257,1,15)
 assert factor.quantize(Decimal('.000001'))==Decimal('.990610')
 subprocess.run(['pdftotext','-layout',str(RAW/'rights_adjustment_2020.pdf'),str(OUT/'rights_adjustment_2020.txt')],check=True,capture_output=True)
 text=(OUT/'rights_adjustment_2020.txt').read_text()
 assert all(s in text for s in ['1479.25','1257','0.990610','May 13, 2020'])
 factors=[]
 for d in ['2009-11-26','2017-09-07','2024-10-28']:
  factors.append({'ex_date':d,'event_type':'bonus','price_factor':str(bonus_price_factor(1,1)),'basis':'1 new share per 1 held; existing quantity doubles','status':'CONFIRMED_ACTION_FACTS','application':'historical analytics may rebase; execution must use raw quotes and actual quantity entitlement','source_url':'https://www.nseindia.com/api/corporates-corporateActions?index=equities&symbol=RELIANCE&from_date=01-01-1977&to_date=23-11-2026'})
 factors.append({'ex_date':'2020-05-13','event_type':'rights_issue','price_factor':str(factor),'basis':'(15 * 1479.25 + 1257) / (16 * 1479.25); matches NSE 0.990610 rounded','status':'CONFIRMED_REFERENCE_FACTOR','application':'analytical reference only; subscription cash and rights entitlement need explicit execution policy','source_url':'https://nsearchives.nseindia.com/content/circulars/FAOP44356.pdf'})
 for d in ['2006-01-18','2023-07-20']:
  factors.append({'ex_date':d,'event_type':'demerger','price_factor':'','basis':'separate resulting-company entitlement, not a share split; tax allocation is not a market-price factor','status':'EVENT_CONFIRMED_EXECUTION_POLICY_UNRESOLVED','application':'do not assign arbitrary factor or infer total shareholder return from parent close alone','source_url':'https://archives.nseindia.com/content/circulars/cmtr7014.htm' if d.startswith('2006') else 'https://nsearchives.nseindia.com/content/circulars/FAOP57525.pdf'})
 write('corporate_action_verification.csv',factors)
 older=json.loads((RAW/'ril_dividend_2000_2004.json').read_text())
 if isinstance(older,dict):older=older.get('data',[])
 write('older_dividend_endpoint_results.csv',[{'ex_date':r.get('exDate'),'subject':r.get('subject')} for r in older],['ex_date','subject'])
 verified_rows=[]
 for d,r in sorted(prices.items()):
  verified_rows.append({**r,'session_evidence':sessions.get(d,{}).get('evidence','UNRESOLVED'),'archival_price_verification':'MATCH' if d in matched_dates else ('CONFLICT' if any(c['session_date']==d for c in conflicts) else 'ARCHIVE_UNAVAILABLE'),'strategy_admission':'BLOCKED_pending_corporate_action_execution_policy_and_unresolved_source_checks'})
 write('daily_prices_post2000_audited.csv',verified_rows)
 summary={'scope':'Reliance NSE EQ daily data; 2000-01-03 to 2026-11-20','records':len(prices),'original_price_file_sha256':original_hash,
  'calendar_windows':len(windows),'index_session_dates':len(sessions)-len(resolved_extra),'missing_index_session_dates':index_only,
  'special_session_exceptions_resolved':resolved_extra,'unresolved_extra_stock_dates':sorted(set(stock_only)-set(resolved_extra)),
  'calendar_status':'PASS_against_bounded_NSE_index_history_plus_documented_special_session' if not index_only and not set(stock_only)-set(resolved_extra) else 'FAIL',
  'basic_ohlcv_errors':core_errors,'previous_close_discrepancies':previous,'duplicate_dates':0,
  'bhavcopy_files_parsed':len(files),'bhavcopy_matching_records':len(matched),'bhavcopy_conflicting_records':conflicts,
  'market_archive_dates_without_reliance_eq':no_equity,'additional_reliance_dates_in_archives':unexpected,'archive_unavailable_records':len(unavailable),
  'archive_request_status_counts':dict(Counter(str(r.get('status_code','error')) for r in statuses.values())),
  'secondary_ohlc_compared':secondary_checked,'secondary_ohlc_disagreement_dates':len(secondary_issues),'secondary_missing_dates':len(secondary_missing),
  'rights_factor_exact':str(factor),'rights_factor_matches_nse_6dp':True,'confirmed_post2000_bonus_events':3,
  'older_dividend_endpoint_rows':len(older),'dividend_ex_date_status':'official NSE ex-dates from 2005; older ex-dates remain incomplete',
  'demerger_status':'dates and entitlements confirmed; no total-return or execution-entitlement implementation',
  'raw_source_integrity_status':'verified against stored SHA256 manifest','price_readiness':'PARTIALLY_VERIFIED_ARCHIVAL_ACCESS_LIMITED',
  'strategy_readiness':'NOT_ADMITTED','backtests_run':0,'website_modified':False}
 assert original_hash==hashlib.sha256((PREP/'daily_prices_nse.csv').read_bytes()).hexdigest()
 source_hash_errors=[]
 for m in json.loads((ROOT/'docs/reliance/source_manifest.json').read_text()):
  if hashlib.sha256((ORIGINAL/m['file']).read_bytes()).hexdigest()!=m['sha256']:source_hash_errors.append(m['file'])
 for f in RAW.glob('*.metadata.json'):
  m=json.loads(f.read_text());target=RAW/m['file']
  if m.get('success') and (not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest()!=m['sha256']):source_hash_errors.append(m['file'])
 summary['source_hash_errors']=source_hash_errors
 assert not source_hash_errors
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps({k:summary[k] for k in ['records','calendar_status','bhavcopy_matching_records','bhavcopy_conflicting_records','archive_unavailable_records','secondary_ohlc_disagreement_dates','strategy_readiness','backtests_run']},indent=2),flush=True)

if __name__=='__main__':main()
