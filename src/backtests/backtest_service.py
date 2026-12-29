"""Unified synchronous research backend. Durable job scheduling is separate.

One explicit experiment per configuration; immutable input/code identities,
per-stock metrics and detailed ledgers. No strategy search or live trading.
"""
from pathlib import Path
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
from datetime import datetime,timezone
import ast,csv,fcntl,gzip,hashlib,json,multiprocessing,re,traceback
from .backtest_contract import normalize_spec,spec_hash,validate_workers,strategy_registry
from .backtest_runtime import run_independent
from .product_shared import run_shared
from .individual_pf import trade_stats
from .execution_terms import context
from .versioned_benchmark import load_benchmark

CODE_ROOT=Path(__file__).resolve().parents[2]

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()

def encoded(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(value):return hashlib.sha256(encoded(value)).hexdigest()
def timestamp():return datetime.now(timezone.utc).isoformat()

def atomic_json(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_name(path.name+'.tmp');temp.write_bytes(encoded(value));temp.replace(path)

def gzip_write(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_name(path.name+'.tmp');temp.write_bytes(gzip.compress(encoded(value),mtime=0));temp.replace(path)

def csv_write(path,rows):
 columns=sorted(set().union(*(row.keys() for row in rows))) if rows else []
 with Path(path).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in row.items()} for row in rows)

def code_pins():
 pending=['backtest_service.py','backtest_contract.py','backtest_runtime.py','product_independent.py','product_shared.py','__init__.py'];seen=set()
 while pending:
  name=pending.pop()
  if name in seen:continue
  seen.add(name);path=CODE_ROOT/'src/backtests'/name
  for node in ast.walk(ast.parse(path.read_text())):
   if isinstance(node,ast.ImportFrom) and node.level==1 and node.module:
    child=node.module.replace('.','/')+'.py'
    if (CODE_ROOT/'src/backtests'/child).exists():pending.append(child)
 return {str(CODE_ROOT/'src/backtests'/name):sha(CODE_ROOT/'src/backtests'/name) for name in sorted(seen)}

def verify_pins(pins):
 for path,h in pins.items():
  if sha(path)!=h:raise ValueError('Versioned input or code changed: '+path)

def independent_worker(symbol,path,expected_sha,config,benchmark):
 if sha(path)!=expected_sha:raise ValueError('Versioned packet changed: '+symbol)
 packet=json.loads(gzip.decompress(Path(path).read_bytes()))
 if packet.get('symbol')!=symbol:raise ValueError('Dataset packet identity mismatch')
 try:return run_independent(symbol,packet,config,benchmark)
 except Exception as exc:return dict(symbol=symbol,status='ERROR',error=f'{type(exc).__name__}: {exc}',metadata={k:v for k,v in packet.items() if k!='episodes'},episodes=[])

class BacktestService:
 def __init__(self,root=CODE_ROOT,run_root=None,dataset_profile=None):
  self.root=Path(root).resolve();self.run_root=Path(run_root or self.root/'outputs/product-backtests').resolve()
  active=self.root/'data/backtest_refresh/active.json'
  if dataset_profile is None and active.exists():
   selection=json.loads(active.read_text());candidate=(self.root/selection['profile_path']).resolve()
   if not candidate.is_relative_to(self.root) or sha(candidate)!=selection['sha256']:raise ValueError('Active dataset selection changed or corrupted')
   dataset_profile=candidate
  self.profile_path=Path(dataset_profile or self.root/'config/backtests/datasets/frozen_available_v3.json')
  if not self.profile_path.is_absolute():self.profile_path=self.root/self.profile_path
  self.profile_path=self.profile_path.resolve()
  self.profile=json.loads(self.profile_path.read_text())
  if self.profile.get('schema')!='VERSIONED_BACKTEST_DATASET_V1':raise ValueError('Versioned dataset profile required')
  self.profile_sha=sha(self.profile_path)
  for symbol,entry in self.profile['symbols'].items():
   path=(self.root/entry['path']).resolve()
   if not path.is_relative_to(self.root):raise ValueError('Dataset packet outside project')
   if not re.fullmatch(r'[A-Z0-9][A-Z0-9&_.-]{0,39}',symbol):raise ValueError('Unsafe symbol in dataset')

 def _benchmark_path(self):
  path=(self.root/self.profile.get('benchmark_profile','config/research/benchmark_nifty50_v1.json')).resolve()
  if not path.is_relative_to(self.root):raise ValueError('Dataset benchmark outside project')
  return path

 def catalog(self):
  return strategy_registry(available_end=self.profile['observed_end'])|dict(dataset=dict(id=self.profile['dataset_id'],version_sha256=self.profile_sha,scope=self.profile['scope'],observed_start=self.profile['observed_start'],observed_end=self.profile['observed_end'],requested_through=self.profile.get('requested_through'),benchmark_profile=str(self._benchmark_path()),symbols=self.profile['symbols']),execution_interface='SYNCHRONOUS_SERVICE_AND_CLI_DURABLE_QUEUE_NOT_YET_IMPLEMENTED')

 def validate(self,request):
  spec=normalize_spec(request,available_end=self.profile['observed_end']);symbols=spec['symbols'] or sorted(self.profile['symbols']);unknown=set(symbols)-set(self.profile['symbols'])
  if unknown:raise ValueError('Symbols unavailable in selected dataset: '+','.join(sorted(unknown)))
  warnings=['Exploratory available-data study; historical economic/execution certification is incomplete.','Current-constituent membership is retrospective; no fresh out-of-sample claim.','Costs, source-clock settlement, sellability and capacity are model assumptions.']
  if self.profile.get('feature_price_mode')=='KITE_ADJUSTED_CLOSE_RESEARCH_V1':
   warnings.append('Kite adjusted daily closes drive signals only; NSE raw OHLCV drives sizing, fills and fees. Exact-session intersection windows reset indicators. Provider retrospective adjustments and cross-provider identity remain REVIEW; this is not point-in-time certified.')
  if spec['mode']=='INDEPENDENT':warnings.append('Capital is separate per stock episode; results are not one shared-capital portfolio. max_positions and priority apply only to SHARED mode.')
  else:
   warnings.append('Shared cash never resets at unsupported episode boundaries; held unresolved claims lock capital and slots at last-valid reference marks.')
   warnings.append('Shared-capital scenarios execute synchronously; the workers setting parallelizes independent-stock batches only.')
  if spec['regime']!='NONE':
   benchmark_profile=json.loads(self._benchmark_path().read_text())
   warnings.append('Benchmark source ends '+str(benchmark_profile['observed_to'])+'; unknown/warm-up/conflicted regime blocks entries, not exits.')
  if spec['fast']!=20 or spec['slow']!=50 or spec['stop_fraction']!='0.05' or spec['target_fraction']!='0.1':warnings.append('This explicit configuration is a new experiment, not the previously frozen baseline. No automatic parameter search is performed.')
  return dict(valid=True,spec=spec,spec_sha256=spec_hash(spec,available_end=self.profile['observed_end']),symbols=symbols,dataset_id=self.profile['dataset_id'],dataset_version=self.profile_sha,warnings=warnings)

 def _manifest(self,validated):
  if sha(self.profile_path)!=self.profile_sha:raise ValueError('Dataset profile changed; create a fresh service instance')
  pins=code_pins();pins[str(self.profile_path)]=self.profile_sha
  for relative,h in self.profile.get('publication_pins',{}).items():
   p=(self.root/relative).resolve()
   if not p.is_relative_to(self.root):raise ValueError('Published dataset dependency outside project')
   pins[str(p)]=h
  for symbol in validated['symbols']:
   entry=self.profile['symbols'][symbol];pins[str((self.root/entry['path']).resolve())]=entry['sha256']
  if validated['spec']['regime']!='NONE':
   path=self._benchmark_path();profile=json.loads(path.read_text());pins[str(path)]=sha(path);candidate=(self.root/profile['candidate_path']).resolve()
   if not candidate.is_relative_to(self.root):raise ValueError('Benchmark candidate outside project')
   pins[str(candidate)]=profile['candidate_sha256']
  manifest=dict(schema='UNIFIED_BACKTEST_MANIFEST_V1',spec=validated['spec'],dataset_id=self.profile['dataset_id'],dataset_version=self.profile_sha,symbols=validated['symbols'],pins=pins)
  verify_pins(pins);return manifest

 def _directory(self,run_id):
  if not re.fullmatch('[0-9a-f]{64}',run_id):raise ValueError('Invalid backtest run ID')
  return self.run_root/run_id

 def get_run(self,run_id,*,verify=True):
  folder=self._directory(run_id);record=json.loads((folder/'record.json').read_text())
  if verify and record['status'] in ('COMPLETE','COMPLETE_WITH_EXCLUSIONS','PARTIAL'):
   manifest=json.loads((folder/'manifest.json').read_text())
   if digest(manifest)!=run_id:raise ValueError('Stored manifest corrupted')
   if record['run_id']!=run_id or record['spec']!=manifest['spec']:raise ValueError('Stored run identity corrupted')
   # Old results remain readable after an intentional engine or dataset update.
   # Their recorded provenance is retained; execute() always revalidates current
   # inputs before it can use a cache with the same content-addressed identity.
   artifacts=json.loads((folder/'artifacts.json').read_text())
   for rel,h in artifacts.items():
    path=(folder/rel).resolve()
    if not path.is_relative_to(folder) or sha(path)!=h:raise ValueError('Saved backtest artifact changed: '+rel)
  return record

 def list_runs(self):
  if not self.run_root.exists():return []
  records=[]
  for p in self.run_root.glob('[0-9a-f]'*64+'/record.json'):
   try:records.append(json.loads(p.read_text()))
   except (ValueError,OSError):continue
  return sorted(records,key=lambda r:r['created_at_utc'],reverse=True)

 def stock_rows(self,run_id,*,path=None,min_trades=0,min_pf=None,sort_by='symbol',descending=False):
  record=self.get_run(run_id)
  if record['status'] not in ('COMPLETE','COMPLETE_WITH_EXCLUSIONS','PARTIAL'):raise ValueError('Run has no published results')
  if type(min_trades) is not int or min_trades<0 or type(descending) is not bool:raise ValueError('Invalid result filter')
  if sort_by not in ('symbol','individual_stock_profit_factor','closed_trades','closed_net_pnl'):raise ValueError('Unsupported result ordering')
  if min_pf is not None:
   try:threshold=D(str(min_pf))
   except Exception:raise ValueError('Invalid minimum profit factor') from None
   if not threshold.is_finite() or threshold<0 or type(min_pf) is bool:raise ValueError('Invalid minimum profit factor')
  rows=json.loads((self._directory(run_id)/'stock_results.json').read_text())
  rows=[r for r in rows if (path is None or r['path']==path) and r['closed_trades']>=min_trades]
  if min_pf is not None:rows=[r for r in rows if r.get('individual_stock_profit_factor') not in ('',None) and D(r['individual_stock_profit_factor'])>=threshold]
  if sort_by=='symbol':return sorted(rows,key=lambda r:(r['symbol'],r['path']),reverse=descending)
  available=[r for r in rows if r.get(sort_by) not in ('',None)];missing=[r for r in rows if r.get(sort_by) in ('',None)]
  return sorted(available,key=lambda r:(D(str(r[sort_by])),r['symbol']),reverse=descending)+sorted(missing,key=lambda r:r['symbol'])

 def execute(self,request,*,workers=4):
  workers=validate_workers(workers);validated=self.validate(request);manifest=self._manifest(validated);run_id=digest(manifest);folder=self._directory(run_id);folder.mkdir(parents=True,exist_ok=True)
  with (folder/'run.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   if (folder/'record.json').exists():
    previous=json.loads((folder/'record.json').read_text())
    if previous['status'] in ('COMPLETE','COMPLETE_WITH_EXCLUSIONS','PARTIAL'):return self.get_run(run_id)|dict(cached=True)
    # An interrupted/failed synchronous attempt can be rerun explicitly with the
    # same identity; detailed historical recovery belongs to the later queue.
   created=timestamp();record=dict(run_id=run_id,status='RUNNING',mode=validated['spec']['mode'],spec=validated['spec'],dataset_id=validated['dataset_id'],dataset_version=self.profile_sha,created_at_utc=created,workers=workers,execution_workers=workers if validated['spec']['mode']=='INDEPENDENT' else 1,cached=False,warnings=validated['warnings'])
   atomic_json(folder/'manifest.json',manifest);atomic_json(folder/'record.json',record)
   try:
    benchmark=load_benchmark(self.root,self._benchmark_path()) if validated['spec']['regime']!='NONE' else None
    spec=validated['spec'];rows=[];portfolio_rows=[];states=Counter();symbols=validated['symbols']
    if spec['mode']=='INDEPENDENT':
     with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
      jobs=[]
      for symbol in symbols:
       entry=self.profile['symbols'][symbol];jobs.append(pool.submit(independent_worker,symbol,str(self.root/entry['path']),entry['sha256'],spec,benchmark))
      for i,f in enumerate(as_completed(jobs),1):
       result=f.result();symbol=result['symbol'];gzip_write(folder/'stocks'/f'{symbol}.json.gz',result)
       if result['episodes']:
        state='COMPLETE';groups=defaultdict(list);ms=defaultdict(list)
        for ep in result['episodes']:
         for key,r in ep['paths'].items():groups[key].extend(r['trades'])
         for m in ep['metrics']:ms[m['path']].append(m)
        for key,trades in sorted(groups.items()):
         with localcontext(context()):stats=trade_stats(trades)
         rows.append(dict(symbol=symbol,path=key,status=state,mode='INDEPENDENT',**stats,episodes=len(ms[key]),observed_start=min(m['start'] for m in ms[key]),observed_end=max(m['end'] for m in ms[key]),observations=sum(m['observations'] for m in ms[key]),worst_episode_drawdown_pct=str(max(D(m['max_drawdown_pct']) for m in ms[key])),model_costs=str(sum((D(m['model_costs']) for m in ms[key]),D(0))),data_flags=result['metadata'].get('flags',[]),account_scope='INDEPENDENT_EPISODES_NOT_SHARED_PORTFOLIO'))
       else:
        state=result['status'];rows.append(dict(symbol=symbol,path='',status=state,mode='INDEPENDENT',individual_stock_profit_factor='',pf_state='UNAVAILABLE',closed_trades=0,error=result.get('error',''),data_flags=result.get('metadata',{}).get('flags',[])))
       states[state]+=1;atomic_json(folder/'progress.json',dict(completed=i,total=len(symbols),states=dict(states)))
    else:
     packets={s:json.loads(gzip.decompress((self.root/self.profile['symbols'][s]['path']).read_bytes())) for s in symbols}
     if any(v.get('symbol')!=s for s,v in packets.items()):raise ValueError('Dataset packet identity mismatch')
     shared=run_shared(self.root,packets,spec,benchmark);gzip_write(folder/'shared.json.gz',shared)
     excluded={r['symbol']:r for r in shared['excluded']}
     for key,r in sorted(shared['results'].items()):
      for stock in r['stock_metrics']:rows.append(stock|dict(path=key,status='COMPLETE',mode='SHARED',data_flags=packets[stock['symbol']].get('flags',[]),account_scope='ONE_SHARED_CASH_ACCOUNT'))
      portfolio_rows.append(dict(path=key,ending_equity=r['ending_equity'],account_change=r['account_change'],max_drawdown_pct=r['max_drawdown_pct'],ending_cash_plus_active_marks=r['ending_liquid_equity_mark'],ending_unresolved_claim_reference=r['ending_locked_claim_mark'],closed_trades=r['closed_trades'],positions_at_end=len(r['ending_positions']),claim_locks=len(r['locked_claims'])))
     for symbol in symbols:
      state=excluded[symbol].get('reason','EXCLUDED') if symbol in excluded else 'COMPLETE';states[state]+=1
      if symbol in excluded:rows.append(dict(symbol=symbol,path='',status=state,mode='SHARED',individual_stock_profit_factor='',pf_state='UNAVAILABLE',closed_trades=0,data_flags=packets[symbol].get('flags',[])))
    verify_pins(manifest['pins']);rows.sort(key=lambda r:(r['symbol'],r['path']));atomic_json(folder/'stock_results.json',rows);csv_write(folder/'stock_results.csv',rows);atomic_json(folder/'portfolio_results.json',portfolio_rows);csv_write(folder/'portfolio_results.csv',portfolio_rows)
    artifacts={str(p.relative_to(folder)):sha(p) for p in sorted(folder.rglob('*')) if p.is_file() and p.name not in ('artifacts.json','record.json','manifest.json','run.lock','progress.json')}
    atomic_json(folder/'artifacts.json',artifacts)
    state='PARTIAL' if states.get('ERROR') else 'COMPLETE_WITH_EXCLUSIONS' if states.get('COMPLETE',0)<len(symbols) else 'COMPLETE'
    record.update(status=state,finished_at_utc=timestamp(),states=dict(states),selected_symbols=len(symbols),stock_result_rows=len(rows),portfolio_paths=len(portfolio_rows),artifacts=dict(stock_results='stock_results.csv',portfolio_results='portfolio_results.csv',details='shared.json.gz' if spec['mode']=='SHARED' else 'stocks/'))
    atomic_json(folder/'record.json',record);return record
   except Exception as exc:
    record.update(status='FAILED',finished_at_utc=timestamp(),error=f'{type(exc).__name__}: {exc}');atomic_json(folder/'record.json',record);raise
