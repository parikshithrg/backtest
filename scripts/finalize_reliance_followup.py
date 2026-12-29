"""Reconcile follow-up evidence without changing the original data or audit."""
import csv
import hashlib
import importlib.util
import json
import re
import zipfile
from datetime import datetime
from decimal import Decimal
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PREVIOUS=ROOT/'outputs/reliance-verification-2026-11-23'
RAW=ROOT/'data/raw/RELIANCE/followup-2026-11-23'
OUT=ROOT/'outputs/reliance-followup-2026-11-23'
OUT.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('prior_audit',ROOT/'scripts/audit_reliance_post2000.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

def write(name,rows,fields=None):
 rows=list(rows);fields=fields or (list(rows[0]) if rows else ['status'])
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def press_rows(file):
 expected=datetime.strptime(re.search(r'(\d{8})',file.stem)[1],'%Y%m%d')
 with zipfile.ZipFile(file) as z:
  names=[n for n in z.namelist() if n.lower()==f'pd{expected:%d%m%y}.csv']
  assert len(names)==1,(file,'dated security-price file missing')
  lines=z.read(names[0]).decode('utf-8-sig').splitlines()
  for r in csv.DictReader([lines[0]]+[s for s in lines[1:] if 'RELIANCE' in s]):
   if r.get('SYMBOL')=='RELIANCE' and r.get('SERIES')=='EQ' and r.get('MKT')=='N':
    return {k:Decimal(r[v].strip()) for k,v in {
     'open':'OPEN_PRICE','high':'HIGH_PRICE','low':'LOW_PRICE','close':'CLOSE_PRICE',
     'previous_close':'PREV_CL_PR','volume':'NET_TRDQTY','turnover_inr':'NET_TRDVAL','trades':'TRADES'}.items()}
 raise ValueError('Reliance normal-market EQ row not found')

def main():
 price_file=ROOT/'data/processed/RELIANCE/daily_prices_nse.csv'
 prices={r['session_date']:r for r in csv.DictReader(price_file.open()) if r['session_date']>='2000-01-01'}
 baseline=json.loads((PREVIOUS/'summary.json').read_text())
 assert hashlib.sha256(price_file.read_bytes()).hexdigest()==baseline['original_price_file_sha256']
 comparisons={r['session_date']:r for r in csv.DictReader((PREVIOUS/'all_bhavcopy_comparisons.csv').open())}
 new=[];conflict_details=[]
 for f in sorted(RAW.glob('recheck_bhavcopy_*.zip')):
  d=datetime.strptime(f.stem.removeprefix('recheck_bhavcopy_'),'%Y%m%d').date().isoformat()
  actual=audit.extract_archive(f)
  assert len(actual)==1 and actual[0]['session_date']==d
  diffs=[];details=[]
  for k in ['open','high','low','close','previous_close','volume','turnover_inr']:
   tolerance=Decimal(0) if k=='volume' else Decimal('.011')
   if abs(Decimal(prices[d][k])-actual[0][k])>tolerance:
    diffs.append(k);details.append({'field':k,'history_value':prices[d][k],'archive_value':str(actual[0][k])})
  r={'session_date':d,'result':'CONFLICT' if diffs else 'MATCH','differences':json.dumps(diffs),'archive_file':str(f.relative_to(ROOT))}
  new.append(r);comparisons[d]=r
  if details:conflict_details.append({'session_date':d,'differences':details,'archive_file':r['archive_file']})
 (OUT/'publication_conflicts.json').write_text(json.dumps(conflict_details,indent=2)+'\n')
 write('combined_archival_comparisons.csv',[comparisons[d] for d in sorted(comparisons)])
 anchors=list(csv.DictReader((PREVIOUS/'secondary_scale_anchors.csv').open()))
 secondary={r['session_date']:r for r in csv.DictReader((ROOT/'data/processed/RELIANCE/daily_prices_yahoo_comparison_only.csv').open())}
 raw_history={}
 for f in (ROOT/'data/raw/RELIANCE/2026-11-23').glob('nse_daily_*.json'):
  if '.metadata.' in f.name:continue
  for r in json.loads(f.read_text())['data']:
   d=datetime.strptime(r['mTIMESTAMP'],'%d-%b-%Y').date().isoformat();raw_history[d]=r
 disputed=[]
 for f in sorted(RAW.glob('press_bhavcopy_*.zip')):
  d=datetime.strptime(f.stem.removeprefix('press_bhavcopy_'),'%Y%m%d').date().isoformat()
  actual=press_rows(f);diffs=[]
  for k,v in actual.items():
   if not prices[d].get(k):continue
   tolerance=Decimal(0) if k in {'volume','trades'} else Decimal('.011')
   if abs(Decimal(prices[d][k])-v)>tolerance:diffs.append(k)
  scale=next(float(r['provider_to_exchange_scale']) for r in reversed(anchors) if r['effective_from']<=d)
  implied=float(secondary[d]['close'])/scale
  last=raw_history[d].get('CH_LAST_TRADED_PRICE')
  last_match=last is not None and abs(implied-float(last))<=.051
  disputed.append({'session_date':d,'independent_nse_publication':'normal-market EQ row in dated Pd press file','official_close':str(actual['close']),
   'nse_history_close':prices[d]['close'],'nse_last_traded_price':last,'provider_implied_close':f'{implied:.6f}',
   'provider_close_matches_nse_last':last_match,'fields_compared':','.join(actual),'difference_fields':','.join(diffs),
   'resolution':'NSE_HISTORY_CONFIRMED' if not diffs else 'CONFLICT_REMAINS','source_file':str(f.relative_to(ROOT)),
   'source_url':json.loads((RAW/(f.name+'.metadata.json')).read_text())['url']})
 write('six_disputed_dates_resolved.csv',disputed)
 turnover_press=press_rows(RAW/'press_turnover_20200713.zip')
 turnover_press_matches=turnover_press['turnover_inr']==Decimal(prices['2020-07-13']['turnover_inr'])
 # Per-date status is explicit; do not relabel a failed or unattempted check.
 rows=[]
 for d,r in sorted(prices.items()):
  c=comparisons.get(d)
  rows.append({**r,'archival_price_verification':c['result'] if c else 'NOT_VERIFIED','verification_source':c['archive_file'] if c else '',
   'strategy_admission':'NOT_ADMITTED_CORPORATE_ACTION_EXECUTION_AND_SIMULATION_CONTRACT_REQUIRED'})
 write('daily_prices_post2000_source_checked.csv',rows)
 matched=sum(r['result']=='MATCH' for r in comparisons.values())
 summary={'date':'2026-11-23','scope':'Reliance NSE EQ daily, 2000-01-03 through 2026-11-20','records':len(prices),
  'previous_archival_matches':baseline['bhavcopy_matching_records'],'followup_archive_files':len(new),'total_archival_matches':matched,
  'archival_conflicts':[r for r in comparisons.values() if r['result']!='MATCH'],'not_archivally_compared':len(prices)-len(comparisons),'not_strictly_matched':len(prices)-matched,
  'field_match_counts':{k:len(prices)-sum(k in json.loads(r['differences']) for r in comparisons.values()) for k in ['open','high','low','close','previous_close','volume','turnover_inr']},
  'turnover_rounding_observation':{'session_date':'2020-07-13','history':prices['2020-07-13']['turnover_inr'],'legacy_archive':'61905840823','press_publication':str(turnover_press['turnover_inr']),'press_matches_history':turnover_press_matches,'classification':'legacy whole-rupee value is rounding-compatible; no original value changed'},
  'intraday_low_conflict':{'session_date':'2017-07-10','history':'1489.1','press_publication':'1489.10','legacy_archive':'1412','status':'source conflict retained; low-sensitive studies require resolution or explicit sensitivity analysis'},
  'disputed_dates_press_checked':len(disputed),'disputed_dates_resolved':sum(r['resolution']=='NSE_HISTORY_CONFIRMED' for r in disputed),
  'provider_close_matches_last_traded_on':[r['session_date'] for r in disputed if r['provider_close_matches_nse_last']],
  'raw_price_admission':'PASS_POST2000_SOURCE_RECONCILIATION' if matched==len(prices) else 'PARTIAL',
  'strategy_admission':'NOT_ADMITTED','accounting_component':'synthetic entitlement prototype only; no actual historical action replay',
  'original_price_file_sha256':baseline['original_price_file_sha256'],'original_data_changed':False,'backtests_run':0}
 integrity=[]
 for f in RAW.glob('*.metadata.json'):
  m=json.loads(f.read_text())
  if m.get('success'):
   actual=hashlib.sha256((RAW/m['file']).read_bytes()).hexdigest()
   if actual!=m['sha256']:integrity.append(m['file'])
 summary['followup_source_hash_errors']=integrity
 assert not integrity
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
