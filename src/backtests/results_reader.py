"""Read-only, version-bound website projections of existing published backtests."""
from collections import Counter,OrderedDict
from decimal import Decimal as D
from pathlib import Path
import csv,gzip,io,json,re,threading
from .backtest_service import digest,sha

TERMINAL={'COMPLETE','COMPLETE_WITH_FLAGS'}
def unresolved(r):return bool(r.get('unresolved_claim') or r.get('ending_claim_locked') or r.get('status')=='UNRESOLVED_EXECUTION')
def excluded(r):return not unresolved(r) and r.get('status') not in ('COMPLETE','COMPLETE_CONDITIONAL')
def finite(value):
 try:d=D(str(value));return d if d.is_finite() else None
 except ArithmeticError:return None

def csv_bytes(rows):
 columns=sorted(set().union(*(r.keys() for r in rows))) if rows else ['symbol','path','status','individual_stock_profit_factor','closed_trades','data_flags']
 stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=columns);w.writeheader()
 for r in rows:
  row={}
  for k,v in r.items():
   text=json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else '' if v is None else str(v)
   if text.startswith(('=','+','-','@','\t','\r')) and finite(text) is None:text="'"+text
   row[k]=text
  w.writerow(row)
 return stream.getvalue().encode('utf-8-sig')

class ResultsReader:
 def __init__(self,queue):self.queue=queue;self.cache=OrderedDict();self.lock=threading.RLock()
 def catalog(self):
  records=self.queue.list();jobs=[]
  for r in records:
   jobs.append({k:r.get(k) for k in ('id','run_id','engine','state','phase','created','updated','backend_state','publication_complete','completed_tasks','total_tasks','progress_unit','progress_pct','spec','warnings','quality_summary','error','active_symbols')})
  root=self.queue.project_root;sources=[]
  for label,engine,selector,key in [('Native 5-minute · NSE price checks','intraday','data/kite_datasets/latest.json','path'),('Kite daily signals · NSE execution','delivery','data/daily_delivery/latest.json','profile_path'),('NSE raw daily baseline','delivery','data/backtest_refresh/active.json','profile_path')]:
   p=root/selector
   if not p.exists():continue
   selection=json.loads(p.read_text());profile=selection[key]
   if engine=='intraday':profile=str(Path(profile)/'5minute_profile.json')
   path=(root/profile).resolve()
   if not path.is_relative_to(root):raise ValueError('Source profile outside project')
   meta=json.loads(path.read_text());sources.append(dict(id=selector,label=label,engine=engine,dataset_id=meta['dataset_id'],request=dict(dataset_profile=str(path)),start='2015-01-01' if engine=='intraday' else '2000-01-01',end=meta.get('observed_end') or '2026-12-24'))
  return dict(jobs=jobs,sources=sources,worker=self.queue.worker_status(),history_limit=50,qualification='CONDITIONAL_RESEARCH_NOT_CERTIFIED_HISTORICAL_EXECUTION')
 def _fingerprint(self,paths):
  result=[]
  for p in paths:
   s=p.stat();result.append((str(p),s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns))
  return tuple(result)
 def snapshot(self,job_id):
  record=self.queue.get(job_id)
  if not record['publication_complete']:raise ValueError('Job has no published results yet')
  payload=self.queue.store.payload(job_id);run_id=digest(payload['backend_manifest']);folder=Path(record['result_path']).resolve();expected=(self.queue.store.root/'results'/record['engine']/run_id).resolve()
  if folder!=expected:raise ValueError('Result location does not match job identity')
  with self.lock:
   entry=self.cache.get(job_id)
   if entry and self._fingerprint(entry['files'])==entry['fingerprint']:
    self.cache.move_to_end(job_id);return record,entry
   manifest=json.loads((folder/'manifest.json').read_text())
   if manifest!=payload['backend_manifest'] or digest(manifest)!=record['run_id']:raise ValueError('Published run identity mismatch')
   artifacts=json.loads((folder/'artifacts.json').read_text());files=[folder/n for n in ('manifest.json','artifacts.json','record.json')]
   for relative in artifacts:
    p=(folder/relative).resolve()
    if not p.is_relative_to(folder):raise ValueError('Unsafe result artifact path')
    files.append(p)
   before=self._fingerprint(files);rows=self.queue.results(job_id)
   # Intraday records store the winning count but omit a percentage. This is
   # a view-only ratio of those recorded counts, never a strategy rerun.
   rows=[dict(r,win_rate_pct=str(D(r['winning_trades'])/r['closed_trades']*100) if r['closed_trades'] else '') if 'win_rate_pct' not in r else r for r in rows]
   after=self._fingerprint(files)
   if before!=after:raise ValueError('Published artifacts changed during inspection')
   entry=dict(folder=folder,rows=rows,files=files,fingerprint=after,paths=sorted({r['path'] for r in rows if r['path']}),details={})
   self.cache[job_id]=entry;self.cache.move_to_end(job_id)
   while len(self.cache)>6:self.cache.popitem(last=False)
   return record,entry
 def table(self,job_id,*,path=None,search='',state='all',min_trades=0,min_pf=None,sort='symbol',descending=False,offset=0,limit=50):
  if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=2000 or type(min_trades) is not int or min_trades<0:raise ValueError('Invalid result page/filter bounds')
  if not isinstance(search,str) or len(search)>100 or state not in ('all','complete','unresolved','excluded'):raise ValueError('Invalid search/state filter')
  if sort not in ('symbol','individual_stock_profit_factor','closed_trades','closed_net_pnl','model_costs','win_rate_pct'):raise ValueError('Unsupported result sort')
  threshold=None if min_pf in (None,'') else finite(min_pf)
  if min_pf not in (None,'') and (threshold is None or threshold<0):raise ValueError('Finite nonnegative PF threshold required')
  job,snapshot=self.snapshot(job_id);paths=snapshot['paths'];path=path or ('LONG_SHORT_STOP_FIRST' if 'LONG_SHORT_STOP_FIRST' in paths else 'CENTRAL_STOP_FIRST_NATIVE' if 'CENTRAL_STOP_FIRST_NATIVE' in paths else paths[0] if paths else '')
  if path and path not in paths:raise ValueError('Result path is not published in this run')
  base=[r for r in snapshot['rows'] if r['path'] in (path,'')];summary=dict(stocks=len({r['symbol'] for r in base}),complete=sum(not unresolved(r) and not excluded(r) for r in base),unresolved=sum(unresolved(r) for r in base),excluded=sum(excluded(r) for r in base),small_samples=sum(r['closed_trades']<20 for r in base))
  rows=[r for r in base if search.upper().strip() in r['symbol'] and r['closed_trades']>=min_trades and (state=='all' or state=='unresolved' and unresolved(r) or state=='excluded' and excluded(r) or state=='complete' and not unresolved(r) and not excluded(r))]
  if threshold is not None:rows=[r for r in rows if not unresolved(r) and r.get('pf_state') in ('FINITE','NO_LOSSES') and r.get('individual_stock_profit_factor') not in ('',None) and D(r['individual_stock_profit_factor'])>=threshold]
  if sort=='symbol':rows=sorted(rows,key=lambda r:(r['symbol'],r['path']),reverse=descending)
  else:
   available=[r for r in rows if not unresolved(r) and r.get(sort) not in ('',None)];missing=[r for r in rows if r not in available]
   rows=sorted(available,key=lambda r:(D(str(r[sort])),r['symbol']),reverse=descending)+sorted(missing,key=lambda r:r['symbol'])
  return dict(job_id=job_id,run_id=job['run_id'],engine=job['engine'],spec=job['spec'],summary=summary,path=path,paths=paths,total=len(rows),offset=offset,limit=limit,rows=rows[offset:offset+limit],warnings=job['warnings'],source_scope='CLOSED_TRADE_DESCRIPTIVE_METRICS_WITH_DATA_FLAGS')
 def export(self,job_id,**filters):
  filters.update(offset=0,limit=2000);first=self.table(job_id,**filters);rows=list(first['rows'])
  for offset in range(2000,first['total'],2000):filters['offset']=offset;rows.extend(self.table(job_id,**filters)['rows'])
  return csv_bytes(rows)
 def _raw_detail(self,job_id,symbol,path):
  if not isinstance(symbol,str) or not re.fullmatch(r'[A-Z0-9][A-Z0-9&_.-]{0,39}',symbol):raise ValueError('Invalid stock symbol')
  job,snapshot=self.snapshot(job_id);matches=[r for r in snapshot['rows'] if r['symbol']==symbol and r['path'] in (path,'')]
  if not matches or path not in snapshot['paths']:raise ValueError('Stock/path not published')
  key=(symbol,path)
  if key in snapshot['details']:return job,snapshot['details'][key]
  folder=snapshot['folder'];trades=[];evidence={};claims=[]
  if job['engine']=='intraday':
   summary=json.loads((folder/'stocks'/symbol/'summary.json').read_text());evidence=dict(session_states=summary['session_states'],source_complete_sessions=summary['source_usable_sessions'],conditional_basis_sessions=summary['conditional_basis_sessions'],assessment_sha256=summary['assessment_sha256'])
   with gzip.open(folder/'stocks'/symbol/'trades.jsonl.gz','rt') as f:
    for line in f:
     t=json.loads(line)
     if t['book']+'_'+t['branch']==path:trades.append(t)
   if matches[0].get('unresolved_claim'):claims.append(matches[0]['unresolved_claim'])
  elif job['spec']['mode']=='SHARED':
   with gzip.open(folder/'shared.json.gz','rt') as f:data=json.load(f)
   result=data['results'].get(path)
   if result:trades=[t for t in result['trades'] if t['symbol']==symbol];claims=[t for t in result['locked_claims'] if t['symbol']==symbol]
   evidence=dict(account_scope='ONE_SHARED_CASH_ACCOUNT',valuation='Closed-stock trade P&L is not the shared portfolio equity curve')
  else:
   with gzip.open(folder/'stocks'/f'{symbol}.json.gz','rt') as f:data=json.load(f)
   for ep in data['episodes']:
    result=ep['paths'].get(path)
    if result:
     trades.extend(dict(t,source_episode=ep['episode_id']) for t in result['trades'])
   evidence={k:v for k,v in data.get('metadata',{}).items() if k in ('flags','barriers','barrier_counts','daily_research_join','analytical_assessment','policy','source_start','source_end','source_rows','retained_rows','episode_resets')}
  normalized=[]
  for i,t in enumerate(trades):
   e=t['entry'];x=t['exit'];costs=t.get('model_costs',t.get('costs'))
   normalized.append(dict(sequence=i+1,entry=e.get('timestamp',e.get('session')),exit=x.get('timestamp',x.get('session')),direction=t.get('direction','LONG'),entry_quantity=e.get('quantity',t.get('quantity')),exit_quantity=x.get('quantity',t.get('quantity')),entry_price=e['price'],exit_price=x['price'],gross_pnl=t['gross_pnl'],costs=costs,net_pnl=t['net_pnl'],exit_reason=x.get('reason'),episode=t.get('source_episode',e.get('episode_id')),entry_costs=e['costs'],exit_costs=x['costs'],signal_source=e.get('signal_bar_start',e.get('signal_source_session')),entry_source_task=e.get('source_task_id'),exit_source_task=x.get('source_task_id')))
  normalized.sort(key=lambda t:(t['exit'],t['entry'],t['sequence']))
  pnl=D(0);curve=[]
  for t in normalized:
   value=finite(t['net_pnl'])
   if value is None:raise ValueError('Nonfinite recorded P&L')
   pnl+=value;curve.append(dict(at=t['exit'],pnl=str(pnl)))
  if len(normalized)!=matches[0]['closed_trades'] or pnl!=D(matches[0].get('closed_net_pnl','0')):raise ValueError('Recorded ledger does not reconcile with published stock metrics')
  detail=dict(row=matches[0],trades=normalized,curve=curve,claims=claims,evidence=evidence)
  with self.lock:snapshot['details'][key]=detail
  return job,detail
 def detail(self,job_id,symbol,path,*,offset=0,limit=25):
  if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=200:raise ValueError('Invalid trade page bounds')
  job,d=self._raw_detail(job_id,symbol,path);curve=d['curve'];sample=curve
  if len(curve)>2000:
   sample=[curve[0]]
   for i in range(1,len(curve)-1,max(1,len(curve)//800)):
    chunk=curve[i:min(i+max(1,len(curve)//800),len(curve)-1)];low=min(range(len(chunk)),key=lambda j:D(chunk[j]['pnl']));high=max(range(len(chunk)),key=lambda j:D(chunk[j]['pnl']));sample.extend(chunk[j] for j in sorted({low,high}))
   sample.append(curve[-1])
  return dict(job_id=job_id,symbol=symbol,path=path,row=d['row'],spec=job['spec'],engine=job['engine'],warnings=job['warnings'],claims=d['claims'],evidence=d['evidence'],trades=list(reversed(d['trades']))[offset:offset+limit],total_trades=len(d['trades']),offset=offset,curve=sample,curve_total_points=len(curve),curve_kind='CUMULATIVE_CLOSED_TRADE_NET_PNL_NOT_PORTFOLIO_EQUITY',account_scope=d['row'].get('account_scope','INDEPENDENT_STOCK_AND_PATH_ACCOUNT'))
 def trade_export(self,job_id,symbol,path):return csv_bytes(self._raw_detail(job_id,symbol,path)[1]['trades'])
 def compare(self,left,right,symbol):
  if not isinstance(symbol,str) or not re.fullmatch(r'[A-Z0-9][A-Z0-9&_.-]{0,39}',symbol):raise ValueError('Invalid comparison symbol')
  l,ls=self.snapshot(left);r,rs=self.snapshot(right);fields=['mode','symbols','universe','start','end','initial_cash','allocation_notional','fast','slow','stop_fraction','target_fraction','regime','eligibility_policy'];diff={k:[l['spec'].get(k),r['spec'].get(k)] for k in fields if l['spec'].get(k)!=r['spec'].get(k)}
  if l['engine']!=r['engine']:diff['engine']=[l['engine'],r['engine']]
  if l['run_id']!=r['run_id']:diff['saved_run_version']=[l['run_id'],r['run_id']]
  return dict(symbol=symbol,left=dict(job_id=left,engine=l['engine'],spec=l['spec'],rows=[x for x in ls['rows'] if x['symbol']==symbol]),right=dict(job_id=right,engine=r['engine'],spec=r['spec'],rows=[x for x in rs['rows'] if x['symbol']==symbol]),differences=diff,like_for_like=not diff,scope='DESCRIPTIVE_SAVED_RESULTS_NOT_FRESH_OUT_OF_SAMPLE_EVIDENCE')
