#!/usr/bin/env python3
"""Read-only HTTP/source parity checks for the results website."""
from pathlib import Path
from decimal import Decimal as D
from urllib.request import urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError
import csv,io,json,sqlite3,time
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/release-verification-20261228';BASE='http://127.0.0.1:8521'
def get(path):
 with urlopen(BASE+path,timeout=30) as r:return json.load(r)
def isbad(r):return bool(r.get('unresolved_claim') or r.get('ending_claim_locked'))
cat=get('/api/results/catalog');assert cat['csrf_token'];cases=[];details=[];times=[]
c=sqlite3.connect((ROOT/'data/backtest_jobs/queue.sqlite3').as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row
for db in c.execute("SELECT * FROM jobs WHERE state IN ('COMPLETE','COMPLETE_WITH_FLAGS') ORDER BY created"):
 payload=json.loads(db['payload']);source=Path(db['result_path']);original=json.loads((source/'stock_results.json').read_text());job_id=db['id'];paths=sorted({r['path'] for r in original if r['path']});job_cases=[]
 for path in paths:
  start=time.monotonic();data=get('/api/results/'+job_id+'?'+urlencode(dict(path=path,limit=2000)));times.append(time.monotonic()-start);expected=sorted([r for r in original if r['path'] in (path,'')],key=lambda r:(r['symbol'],r['path']));assert len(data['rows'])==len(expected)
  for actual,old in zip(data['rows'],expected):
   for k,v in old.items():assert actual[k]==v,(job_id,path,old['symbol'],k)
   if 'win_rate_pct' not in old and old['closed_trades']:assert D(actual['win_rate_pct'])==D(old['winning_trades'])/old['closed_trades']*100
  assert data['summary']['unresolved']==sum(isbad(r) for r in expected)
  filtered=get('/api/results/'+job_id+'?'+urlencode(dict(path=path,min_trades=20,min_pf='1',sort='individual_stock_profit_factor',descending=1,limit=2000)))
  qualified=[r for r in expected if r['closed_trades']>=20 and not isbad(r) and r.get('pf_state') in ('FINITE','NO_LOSSES') and D(r['individual_stock_profit_factor'])>=1];assert {r['symbol'] for r in filtered['rows']}=={r['symbol'] for r in qualified};assert all(not isbad(r) for r in filtered['rows'])
  with urlopen(BASE+'/api/results/'+job_id+'/export?'+urlencode(dict(path=path,min_trades=20,min_pf='1',sort='individual_stock_profit_factor',descending=1)),timeout=30) as response:
   assert response.headers.get_content_type()=='text/csv';csvrows=list(csv.DictReader(io.StringIO(response.read().decode('utf-8-sig'))));assert [r['symbol'] for r in csvrows]==[r['symbol'] for r in filtered['rows']]
  job_cases.append(dict(path=path,rows=len(expected),pf_screen_rows=len(qualified),unresolved_rows=sum(isbad(r) for r in expected)))
 preferred='LONG_SHORT_STOP_FIRST' if 'LONG_SHORT_STOP_FIRST' in paths else 'CENTRAL_STOP_FIRST_NATIVE' if 'CENTRAL_STOP_FIRST_NATIVE' in paths else paths[0]
 for symbol in ['RELIANCE','HDFCBANK','INFY','ADANIENSOL','ATGL','BOSCHLTD','OLAELEC','STLTECH','BAGMANE']:
  old=next((r for r in original if r['symbol']==symbol and r['path'] in (preferred,'')),None)
  if not old:continue
  d=get('/api/results/'+job_id+'/stock?'+urlencode(dict(path=preferred,symbol=symbol,limit=25)));assert d['total_trades']==old['closed_trades']
  if d['curve']:assert D(d['curve'][-1]['pnl'])==D(old['closed_net_pnl'])
  if isbad(old):assert d['claims']
  if d['total_trades']>25:
   second=get('/api/results/'+job_id+'/stock?'+urlencode(dict(path=preferred,symbol=symbol,offset=25,limit=25)));assert d['trades']!=second['trades']
  details.append(dict(symbol=symbol,job_id=job_id,closed_trades=d['total_trades'],claims=len(d['claims'])))
 cases.append(dict(job_id=job_id,engine=payload['engine'],shared=payload['shared'],paths=job_cases))
c.close()
for suffix in ['?limit=9999','/stock?symbol=../../&path=X','?min_pf=NaN']:
 try:get('/api/results/'+cases[0]['job_id']+suffix)
 except HTTPError as e:assert e.code in (400,404)
 else:raise AssertionError('Invalid query was accepted')
comparison=get('/api/results/compare?'+urlencode(dict(left=cases[0]['job_id'],right=cases[1]['job_id'],symbol='RELIANCE')));assert comparison['like_for_like'] is False and comparison['differences']
report=dict(status='PASS',jobs=cases,stock_details=details,source_fields_exact=True,derived_win_rate_from_recorded_counts_only=True,csv_filters_match_table=True,unresolved_accounts_never_pass_pf_screen=True,comparison_scope_differences_retained=True,max_table_request_seconds=round(max(times),4),mean_table_request_seconds=round(sum(times)/len(times),4),source_or_strategy_changed=False)
OUT.mkdir(exist_ok=True);(OUT/'api_verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('jobs','stock_details')},indent=2));print('Verified',len(cases),'jobs,',sum(len(c['paths']) for c in cases),'paths and',len(details),'stock detail views')
