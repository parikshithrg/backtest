"""Checkpoint adapters and backend-compatible publication; strategy math reused."""
from collections import Counter,defaultdict
from contextlib import closing
from decimal import Decimal as D,localcontext
from pathlib import Path
import gzip,json,os,shutil,uuid
from .backtest_service import BacktestService,sha,digest,verify_pins,independent_worker,gzip_write,csv_write,atomic_json,timestamp
from .intraday_service import IntradayService,worker as intraday_worker
from .individual_pf import trade_stats
from .execution_terms import context
from .versioned_benchmark import load_benchmark
from .job_store import durable_json,fsync_dir,now

class IntegrityBlocked(ValueError):pass

def service_for(payload,run_root=None):
 p=payload['context'];root=Path(p['root'])
 if payload['engine']=='delivery':return BacktestService(root=root,run_root=run_root,dataset_profile=p['dataset_profile'])
 return IntradayService(root=root,run_root=run_root,dataset_profile=p['dataset_profile'],execution_profile=p['execution_profile'])

def validate_payload(payload):
 try:
  verify_pins(payload['queue_pins']);verify_pins(payload['backend_manifest']['pins'])
  service=service_for(payload);v=service.validate(payload['backend_manifest']['spec']);m=service._manifest(v) if payload['engine']=='delivery' else service.manifest(v)
  if m!=payload['backend_manifest']:raise ValueError('Frozen backend manifest changed')
  return service
 except (OSError,ValueError,KeyError) as exc:raise IntegrityBlocked(str(exc)) from exc

def compute_task(payload,symbol,stage):
 """Executed in a pool child. All writes stay in an uncommitted attempt folder."""
 stage=Path(stage);stage.mkdir(parents=True,exist_ok=True);service=service_for(payload,stage/'backend');spec=payload['backend_manifest']['spec']
 if payload['shared']:
  result=service.execute(spec,workers=1)
  if result['status'] in ('FAILED','PARTIAL'):raise ValueError('Shared calculation failed: '+str(result))
  source=service._directory(result['run_id']);output=stage/'portfolio';shutil.copytree(source,output)
  durable_json(stage/'task_result.json',dict(kind='SHARED',backend_record=result,source_dir='portfolio'))
 elif payload['engine']=='intraday':
  result=intraday_worker((symbol,service.raw['symbols'][symbol],str(service.version),str(stage),spec,service.anchor,str(service.root)))
  result.pop('artifact_pins',None);durable_json(stage/'task_result.json',dict(kind='INTRADAY',summary=result))
 else:
  entry=service.profile['symbols'][symbol];benchmark=load_benchmark(service.root,service._benchmark_path()) if spec['regime']!='NONE' else None
  result=independent_worker(symbol,str(service.root/entry['path']),entry['sha256'],spec,benchmark)
  if result['status']=='ERROR':raise ValueError('Calculation error '+symbol+': '+result.get('error',''))
  gzip_write(stage/'stocks'/f'{symbol}.json.gz',result);durable_json(stage/'task_result.json',dict(kind='DELIVERY',symbol=symbol,state=result['status']))
 files={str(p.relative_to(stage)):sha(p) for p in sorted(stage.rglob('*')) if p.is_file()}
 # Explicitly flush the data before the receipt/SQLite commit can advertise it.
 for relative in files:
  with (stage/relative).open('rb') as f:os.fsync(f.fileno())
 for p in sorted([p for p in stage.rglob('*') if p.is_dir()],key=lambda p:len(p.parts),reverse=True):fsync_dir(p)
 fsync_dir(stage);return dict(files=files)

def checkpoint(store,job_id,owner,symbol,stage,files):
 stage=Path(stage)
 for rel,h in files.items():
  p=(stage/rel).resolve()
  if not p.is_relative_to(stage) or sha(p)!=h:raise IntegrityBlocked('Uncommitted task artifact changed')
 target=store.folder(job_id)/'checkpoints'/symbol/uuid.uuid4().hex;target.parent.mkdir(parents=True,exist_ok=True)
 receipt=dict(schema='BACKTEST_TASK_CHECKPOINT_V1',job_id=job_id,symbol=symbol,owner=owner,files=files)
 with store.transaction() as c:
  store.fence(c,job_id,owner)
  current=c.execute('SELECT state FROM tasks WHERE job_id=? AND symbol=?',(job_id,symbol)).fetchone()
  if current['state']=='COMPLETE':raise IntegrityBlocked('Duplicate task commit')
  os.replace(stage,target);fsync_dir(target.parent);durable_json(target/'receipt.json',receipt);h=sha(target/'receipt.json')
  c.execute("UPDATE tasks SET state='COMPLETE',receipt_path=?,receipt_sha=?,error=NULL WHERE job_id=? AND symbol=?",(str((target/'receipt.json').relative_to(store.root)),h,job_id,symbol));store.event(c,job_id,'CHECKPOINT_COMMITTED',dict(symbol=symbol,receipt_sha=h))
 return target

def verified_checkpoints(store,job_id):
 result={}
 for t in store.get(job_id)['tasks']:
  if t['state']!='COMPLETE':continue
  p=(store.root/t['receipt_path']).resolve()
  if not p.is_relative_to(store.folder(job_id)) or sha(p)!=t['receipt_sha']:raise IntegrityBlocked('Checkpoint receipt changed: '+t['symbol'])
  receipt=json.loads(p.read_text())
  if receipt['job_id']!=job_id or receipt['symbol']!=t['symbol']:raise IntegrityBlocked('Checkpoint identity changed')
  for rel,h in receipt['files'].items():
   path=(p.parent/rel).resolve()
   if not path.is_relative_to(p.parent) or sha(path)!=h:raise IntegrityBlocked('Checkpoint artifact changed: '+t['symbol']+'/'+rel)
  result[t['symbol']]=p.parent
 return result

def delivery_rows(result):
 rows=[]
 if result['episodes']:
  groups=defaultdict(list);ms=defaultdict(list)
  for ep in result['episodes']:
   for key,r in ep['paths'].items():groups[key].extend(r['trades'])
   for m in ep['metrics']:ms[m['path']].append(m)
  for key,trades in sorted(groups.items()):
   with localcontext(context()):stats=trade_stats(trades)
   rows.append(dict(symbol=result['symbol'],path=key,status='COMPLETE',mode='INDEPENDENT',**stats,episodes=len(ms[key]),observed_start=min(m['start'] for m in ms[key]),observed_end=max(m['end'] for m in ms[key]),observations=sum(m['observations'] for m in ms[key]),worst_episode_drawdown_pct=str(max(D(m['max_drawdown_pct']) for m in ms[key])),model_costs=str(sum((D(m['model_costs']) for m in ms[key]),D(0))),data_flags=result['metadata'].get('flags',[]),account_scope='INDEPENDENT_EPISODES_NOT_SHARED_PORTFOLIO'))
  return rows,'COMPLETE'
 state=result['status'];return [dict(symbol=result['symbol'],path='',status=state,mode='INDEPENDENT',individual_stock_profit_factor='',pf_state='UNAVAILABLE',closed_trades=0,error=result.get('error',''),data_flags=result.get('metadata',{}).get('flags',[]))],state

def assemble(store,job_id,owner,payload):
 checkpoints=verified_checkpoints(store,job_id);expected={'__SHARED__'} if payload['shared'] else set(payload['backend_manifest']['symbols'])
 if set(checkpoints)!=expected:raise IntegrityBlocked('Cannot publish incomplete task set')
 run_id=digest(payload['backend_manifest']);parent=store.root/'results'/payload['engine'];parent.mkdir(parents=True,exist_ok=True);target=parent/run_id
 if target.exists():
  service=service_for(payload,parent);record=service.get_run(run_id);return record,target,True
 stage=store.folder(job_id)/('publish-'+uuid.uuid4().hex);stage.mkdir();rows=[];states=Counter();spec=payload['backend_manifest']['spec']
 if payload['shared']:
  shutil.copytree(checkpoints['__SHARED__']/'portfolio',stage,dirs_exist_ok=True);record=json.loads((stage/'record.json').read_text())
 else:
  for symbol,p in sorted(checkpoints.items()):
   if payload['engine']=='intraday':
    shutil.copytree(p/'stocks'/symbol,stage/'stocks'/symbol);summary=json.loads((p/'task_result.json').read_text())['summary'];rows.extend(summary['results'])
   else:
    source=p/'stocks'/f'{symbol}.json.gz';(stage/'stocks').mkdir(exist_ok=True);shutil.copyfile(source,stage/'stocks'/source.name);result=json.loads(gzip.decompress(source.read_bytes()));r,state=delivery_rows(result);rows.extend(r);states[state]+=1
  rows.sort(key=lambda r:(r['symbol'],r['path']));atomic_json(stage/'stock_results.json',rows);csv_write(stage/'stock_results.csv',rows)
  if payload['engine']=='intraday':
   backend_state='COMPLETE_WITH_UNRESOLVED' if any(r['unresolved_claim'] for r in rows) else 'COMPLETE_CONDITIONAL' if any(r['conditional_basis_sessions'] for r in rows) else 'COMPLETE_NO_ADMITTED_SESSIONS'
   record=dict(run_id=run_id,status=backend_state,spec=spec,symbols=len(expected),completed_symbols=len(expected),workers=store.get(job_id)['workers'],created_at_utc=store.get(job_id)['created'],finished_at_utc=timestamp(),cached=False,flags=payload['warnings'],result_rows=len(rows),errors=[],states=dict(Counter(r['status'] for r in rows)))
  else:
   atomic_json(stage/'portfolio_results.json',[]);csv_write(stage/'portfolio_results.csv',[]);backend_state='COMPLETE_WITH_EXCLUSIONS' if states.get('COMPLETE',0)<len(expected) else 'COMPLETE'
   record=dict(run_id=run_id,status=backend_state,mode=spec['mode'],spec=spec,dataset_id=payload['backend_manifest']['dataset_id'],dataset_version=service_for(payload).profile_sha,created_at_utc=store.get(job_id)['created'],finished_at_utc=timestamp(),workers=store.get(job_id)['workers'],execution_workers=store.get(job_id)['workers'],cached=False,warnings=payload['warnings'],states=dict(states),selected_symbols=len(expected),stock_result_rows=len(rows),portfolio_paths=0,artifacts=dict(stock_results='stock_results.csv',portfolio_results='portfolio_results.csv',details='stocks/'))
  atomic_json(stage/'manifest.json',payload['backend_manifest']);atomic_json(stage/'record.json',record)
  files={str(p.relative_to(stage)):sha(p) for p in sorted(stage.rglob('*')) if p.is_file() and p.name not in ('manifest.json','record.json','artifacts.json')};atomic_json(stage/'artifacts.json',files)
 verify_pins(payload['backend_manifest']['pins']);verify_pins(payload['queue_pins'])
 # Verify copied artifacts independently before the durable publication marker.
 for rel,h in json.loads((stage/'artifacts.json').read_text()).items():
  if sha(stage/rel)!=h:raise IntegrityBlocked('Publication copy checksum mismatch')
 for p in stage.rglob('*'):
  if p.is_file():
   with p.open('rb') as f:os.fsync(f.fileno())
 for p in sorted([p for p in stage.rglob('*') if p.is_dir()],key=lambda p:len(p.parts),reverse=True):fsync_dir(p)
 fsync_dir(stage)
 with store.transaction() as c:
  store.fence(c,job_id,owner);os.replace(stage,target);fsync_dir(target.parent);store.event(c,job_id,'RESULT_RENAMED',dict(path=str(target),run_id=run_id))
 return record,target,False
