"""Durable background jobs, independent checkpoints and isolated local runners."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,wait,FIRST_COMPLETED
from contextlib import closing
from pathlib import Path
import ast,fcntl,json,multiprocessing,os,signal,subprocess,sys,time,uuid,threading
from .backtest_service import BacktestService,sha,digest,verify_pins
from .intraday_service import IntradayService
from .job_store import JobStore,durable_json,now
from .job_runtime import IntegrityBlocked,validate_payload,verified_checkpoints,compute_task,checkpoint,assemble,service_for
from .job_process import process_info,owned_alive,kill_job_group,isolate_runner

ROOT=Path(__file__).resolve().parents[2]

def queue_pins():
 pending=['job_service.py','job_runtime.py','job_store.py','job_process.py','__init__.py'];seen=set()
 while pending:
  n=pending.pop()
  if n in seen:continue
  seen.add(n);p=ROOT/'src/backtests'/n
  for node in ast.walk(ast.parse(p.read_text())):
   if isinstance(node,ast.ImportFrom) and node.level==1 and node.module:
    child=node.module.replace('.','/')+'.py'
    if (ROOT/'src/backtests'/child).exists():pending.append(child)
 paths=[ROOT/'src/backtests'/n for n in sorted(seen)]+[ROOT/'scripts/backtest_jobs.py']
 return {str(p):sha(p) for p in paths}

class JobQueue:
 def __init__(self,queue_root=None,project_root=None):
  self.project_root=Path(project_root or ROOT).resolve();self.store=JobStore(queue_root or self.project_root/'data/backtest_jobs')
 def submit(self,config,*,engine='delivery',workers=4,dataset_profile=None,execution_profile=None):
  if type(workers) is not int or not 1<=workers<=4:raise ValueError('One to four stock workers required')
  if engine not in ('delivery','intraday'):raise ValueError('Unsupported job engine')
  for p in (dataset_profile,execution_profile):
   if p is not None:
    if not isinstance(p,(str,Path)):raise ValueError('Profile path required')
    candidate=Path(p);candidate=candidate if candidate.is_absolute() else self.project_root/candidate
    if not candidate.resolve().is_relative_to(self.project_root):raise ValueError('Job profiles must stay inside the project')
  if engine=='delivery':
   if execution_profile:raise ValueError('Separate execution profile is only for intraday')
   service=BacktestService(root=self.project_root,dataset_profile=dataset_profile);v=service.validate(config);manifest=service._manifest(v);profiles=dict(dataset_profile=str(service.profile_path));shared=v['spec']['mode']=='SHARED'
  else:
   service=IntradayService(root=self.project_root,dataset_profile=dataset_profile,execution_profile=execution_profile);v=service.validate(config);manifest=service.manifest(v);profiles=dict(dataset_profile=str(service.version/'5minute_profile.json'),execution_profile=str(service.raw_profile));shared=False
  if any(not Path(p).resolve().is_relative_to(self.project_root) for p in profiles.values()):raise ValueError('Job data profiles must stay inside the project')
  payload=dict(schema='DURABLE_BACKTEST_JOB_V1',engine=engine,shared=shared,context=dict(root=str(self.project_root),**profiles),backend_manifest=manifest,queue_pins=queue_pins(),warnings=v.get('warnings',v.get('flags',[])))
  return self.store.insert(payload,['__SHARED__'] if shared else manifest['symbols'],workers)
 def get(self,job_id):
  r=self.store.get(job_id);r['coordinator_running']=self.worker_status()['running']
  if r['state'] in ('RUNNING','CANCEL_REQUESTED') and not r['coordinator_running']:r['attention']='COORDINATOR_OFFLINE_RESTART_WORKER_TO_RECOVER'
  return r
 def list(self):return self.store.list()
 def cancel(self,job_id):return self.store.cancel(job_id)
 def resume(self,job_id,workers=None):
  record=self.get(job_id)
  if record['state'] in ('COMPLETE','COMPLETE_WITH_FLAGS','QUEUED'):return record
  if record['state'] in ('RUNNING','CANCEL_REQUESTED'):raise ValueError('Wait for the running attempt to stop before resuming')
  if workers is not None and (type(workers) is not int or not 1<=workers<=4):raise ValueError('One to four workers required')
  try:validate_payload(self.store.payload(job_id));verified_checkpoints(self.store,job_id)
  except (OSError,ValueError,KeyError) as exc:
   with self.store.transaction() as c:c.execute("UPDATE jobs SET state='BLOCKED',error=?,updated=? WHERE id=?",(str(exc),now(),job_id));self.store.event(c,job_id,'RESUME_BLOCKED',dict(error=str(exc)))
   return self.get(job_id)
  with self.store.transaction() as c:
   current=c.execute('SELECT state FROM jobs WHERE id=?',(job_id,)).fetchone()
   if current['state'] not in ('CANCELLED','INTERRUPTED','FAILED','BLOCKED'):raise ValueError('Job changed while preparing resume')
   c.execute("UPDATE jobs SET state='QUEUED',owner=NULL,runner_pid=NULL,runner_start=NULL,error=NULL,updated=?,workers=? WHERE id=?",(now(),workers or record['workers'],job_id));c.execute("UPDATE tasks SET state='PENDING',error=NULL WHERE job_id=? AND state!='COMPLETE'",(job_id,));self.store.event(c,job_id,'RESUMED',dict(reused_checkpoints=record['completed_tasks']))
  return self.get(job_id)
 def results(self,job_id,**filters):
  r=self.get(job_id)
  if not r['publication_complete']:raise ValueError('Results are not published; inspect progress/checkpoints instead')
  p=self.store.payload(job_id);root=Path(r['result_path']).parent;return service_for(p,root).stock_rows(r['run_id'],**filters)
 def worker_status(self):
  path=self.store.root/'worker.json'
  if not path.exists():return dict(running=False)
  try:r=json.loads(path.read_text());r['running']=owned_alive(r['pid'],r['start'],'worker') and str(self.store.root).encode() in (process_info(r['pid']) or {}).get('args',[]);return r
  except (ValueError,OSError,KeyError):return dict(running=False)
 def start(self):
  with (self.store.root/'startup.lock').open('a') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:return self._start_locked()
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
 def _start_locked(self):
  status=self.worker_status()
  if status['running']:return status|dict(already_running=True)
  log=self.store.root/'worker.log'
  with log.open('ab') as f:p=subprocess.Popen([sys.executable,str(ROOT/'scripts/backtest_jobs.py'),'worker','--queue-root',str(self.store.root)],stdin=subprocess.DEVNULL,stdout=f,stderr=f,start_new_session=True,cwd=ROOT)
  threading.Thread(target=p.wait,daemon=True).start()
  for _ in range(50):
   status=self.worker_status()
   if status.get('running'):return status|dict(already_running=status['pid']!=p.pid)
   if p.poll() is not None:raise ValueError('Background coordinator exited; see '+str(log))
   time.sleep(.1)
  raise ValueError('Coordinator startup did not report ready; see '+str(log))
 def stop(self):
  status=self.worker_status()
  if status['running']:os.kill(status['pid'],signal.SIGTERM)
  return dict(stop_requested=status['running'],pid=status.get('pid'))
 def recover(self):
  # Called only while holding worker.lock; no lease timeout can steal a live job.
  with closing(self.store.connect()) as c:ids=[r[0] for r in c.execute("SELECT id FROM jobs WHERE state IN ('RUNNING','CANCEL_REQUESTED','INTERRUPTED')")]
  for job_id in ids:
   r=self.get(job_id)
   if r['state'] not in ('RUNNING','CANCEL_REQUESTED','INTERRUPTED'):continue
   if r['runner_pid']:kill_job_group(r['runner_pid'],r['id'])
   desired='CANCELLED' if r['state']=='CANCEL_REQUESTED' else 'QUEUED' if r['attempt']<3 else 'FAILED'
   with self.store.transaction() as c:
    c.execute("UPDATE tasks SET state='PENDING' WHERE job_id=? AND state='RUNNING'",(r['id'],));c.execute('UPDATE jobs SET state=?,owner=NULL,runner_pid=NULL,runner_start=NULL,updated=?,error=? WHERE id=?',(desired,now(),None if desired=='QUEUED' else 'Interrupted attempt recovery',r['id']));c.execute("UPDATE attempts SET state='INTERRUPTED',ended=? WHERE job_id=? AND ended IS NULL",(now(),r['id']));self.store.event(c,r['id'],'WORKER_RECOVERY',dict(state=desired,reused_checkpoints=r['completed_tasks']))
 def work(self,*,once=False,idle_exit=False):
  lock=(self.store.root/'worker.lock').open('a')
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:lock.close();raise ValueError('A coordinator already owns this queue') from None
  self._stop=False
  def stop(_sig,_frame):self._stop=True
  previous={s:signal.signal(s,stop) for s in (signal.SIGTERM,signal.SIGINT)};proc=None;claimed=None
  p=process_info(os.getpid());status=dict(pid=os.getpid(),start=p['start'],queue_root=str(self.store.root),started_at=now(),heartbeat=now());durable_json(self.store.root/'worker.json',status)
  last_health=time.monotonic()
  try:
   self.recover()
   while not self._stop:
    claimed=self.store.claim()
    if not claimed:
     if idle_exit:break
     time.sleep(.2)
     if time.monotonic()-last_health>=2:status['heartbeat']=now();durable_json(self.store.root/'worker.json',status);last_health=time.monotonic()
     continue
    job_id=claimed['id'];owner=claimed['owner'];folder=self.store.folder(job_id);attempt=folder/'attempts'/f'{claimed["attempt"]:04d}';attempt.mkdir(parents=True,exist_ok=True)
    with (attempt/'runner.log').open('ab') as log:
     proc=subprocess.Popen([sys.executable,str(ROOT/'scripts/backtest_jobs.py'),'_run','--queue-root',str(self.store.root),'--job-id',job_id,'--owner',owner,'--parent-pid',str(os.getpid()),'--parent-start',p['start']],stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,cwd=ROOT)
    info=process_info(proc.pid)
    with self.store.transaction() as c:
     self.store.fence(c,job_id,owner,allow_cancel=True);c.execute('UPDATE jobs SET runner_pid=?,runner_start=? WHERE id=?',(proc.pid,info['start'] if info else '',job_id))
    while proc.poll() is None:
     with closing(self.store.connect()) as c:state=c.execute('SELECT state FROM jobs WHERE id=?',(job_id,)).fetchone()[0]
     if self._stop or state=='CANCEL_REQUESTED':
      kill_job_group(proc.pid,job_id)
      try:proc.wait(timeout=5)
      except subprocess.TimeoutExpired:raise RuntimeError('Owned job process did not exit')
      break
     with self.store.transaction() as c:c.execute('UPDATE jobs SET heartbeat=? WHERE id=? AND owner=?',(now(),job_id,owner))
     status['heartbeat']=now();status['job_id']=job_id;durable_json(self.store.root/'worker.json',status);time.sleep(.2)
    proc.wait();kill_job_group(proc.pid,job_id);r=self.get(job_id)
    if r['state'] in ('RUNNING','CANCEL_REQUESTED'):
     state='CANCELLED' if r['state']=='CANCEL_REQUESTED' else 'INTERRUPTED'
     self.store.finish(job_id,owner,state,error='Coordinator stopped' if self._stop else 'Runner exited before terminal commit')
     with self.store.transaction() as c:c.execute("UPDATE tasks SET state='PENDING' WHERE job_id=? AND state='RUNNING'",(job_id,))
     if not self._stop and state=='INTERRUPTED' and r['attempt']<3:self.resume(job_id)
    proc=None;claimed=None
    if once:break
  finally:
   if proc and proc.poll() is None:kill_job_group(proc.pid,claimed['id']);proc.wait()
   status.update(heartbeat=now(),stopped_at=now());durable_json(self.store.root/'worker.json',status)
   for s,h in previous.items():signal.signal(s,h)
   fcntl.flock(lock,fcntl.LOCK_UN);lock.close()

def run_attempt(queue_root,job_id,owner,parent_pid,parent_start):
 isolate_runner(parent_pid,parent_start);queue=JobQueue(queue_root);store=queue.store;pool=None
 try:
  try:payload=store.payload(job_id)
  except (OSError,ValueError,KeyError) as exc:raise IntegrityBlocked(str(exc)) from exc
  validate_payload(payload);completed=verified_checkpoints(store,job_id);record=store.get(job_id);pending=[t['symbol'] for t in record['tasks'] if t['symbol'] not in completed];attempt=store.folder(job_id)/'attempts'/f'{record["attempt"]:04d}';active={}
  pool=ProcessPoolExecutor(max_workers=record['workers'] if not payload['shared'] else 1,mp_context=multiprocessing.get_context('fork'))
  if not hasattr(pool,'terminate_workers'):raise RuntimeError('Background jobs require Python3.14 process-pool termination support')
  while pending or active:
   with store.transaction() as c:store.fence(c,job_id,owner)
   while pending and len(active)<record['workers']:
    symbol=pending.pop(0);stage=attempt/'staging'/symbol
    if stage.exists():raise IntegrityBlocked('Attempt staging directory already exists')
    with store.transaction() as c:
     store.fence(c,job_id,owner);c.execute("UPDATE tasks SET state='RUNNING',attempt=attempt+1,error=NULL WHERE job_id=? AND symbol=? AND state!='COMPLETE'",(job_id,symbol))
    active[pool.submit(compute_task,payload,symbol,str(stage))]=(symbol,stage)
   done,_=wait(active,timeout=.2,return_when=FIRST_COMPLETED)
   for f in done:
    symbol,stage=active.pop(f)
    try:result=f.result();checkpoint(store,job_id,owner,symbol,stage,result['files'])
    except Exception as exc:
     with store.transaction() as c:
      store.fence(c,job_id,owner,allow_cancel=True);c.execute("UPDATE tasks SET state='ERROR',error=? WHERE job_id=? AND symbol=?",(str(exc),job_id,symbol));store.event(c,job_id,'TASK_ERROR',dict(symbol=symbol,error=str(exc)))
     raise
  pool.shutdown();pool=None;validate_payload(payload);backend,target,adopted=assemble(store,job_id,owner,payload)
  rows=json.loads((target/'stock_results.json').read_text());flags=dict(backend_state=backend['status'],flagged_result_rows=sum(bool(r.get('data_flags')) for r in rows),unresolved_paths=sum(bool(r.get('unresolved_claim') or r.get('ending_claim_locked')) for r in rows),warnings=payload['warnings'])
  state='COMPLETE_WITH_FLAGS' if backend['status']!='COMPLETE' or flags['flagged_result_rows'] or flags['unresolved_paths'] or flags['warnings'] else 'COMPLETE'
  durable_json(store.folder(job_id)/'quality_summary.json',flags)
  with store.transaction() as c:
   store.fence(c,job_id,owner);stamp=now();c.execute('UPDATE jobs SET state=?,backend_state=?,result_path=?,updated=?,error=NULL WHERE id=?',(state,backend['status'],str(target),stamp,job_id));c.execute('UPDATE attempts SET state=?,ended=? WHERE job_id=? AND owner=?',(state,stamp,job_id,owner));store.event(c,job_id,'PUBLISHED',dict(backend_run_id=backend['run_id'],adopted_after_interruption=adopted,**flags))
  return 0
 except Exception as exc:
  if pool:pool.terminate_workers();pool=None
  r=store.get(job_id)
  if r['state']=='CANCEL_REQUESTED':return 2
  if r['state']=='RUNNING' and r['owner']==owner:
   state='BLOCKED' if isinstance(exc,(IntegrityBlocked,FileNotFoundError)) else 'FAILED';store.finish(job_id,owner,state,error=f'{type(exc).__name__}: {exc}')
   with store.transaction() as c:c.execute("UPDATE tasks SET state='PENDING' WHERE job_id=? AND state='RUNNING'",(job_id,))
  return 1
