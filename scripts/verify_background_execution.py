#!/usr/bin/env python3
"""Authorized real-data queue diagnostic: restart, cancel/resume and parity.

Only faults this script's own isolated backtest job/coordinator. No source edits,
no live trading and no other queued work may be present during fault injection.
"""
import gzip,hashlib,json,os,signal,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.job_service import JobQueue
from backtests.job_process import process_info,owned_alive
from backtests.backtest_service import sha

OUT=ROOT/'outputs/background-jobs-20261227'
def save(name,v):
 (OUT/name).write_text(json.dumps(v,indent=2)+'\n')
def wait_for(fn,description,timeout=600):
 start=time.monotonic();last=-1
 while time.monotonic()-start<timeout:
  value=fn()
  if value:return value
  time.sleep(.1)
 raise RuntimeError('Timed out waiting for '+description)
def unpacked_sha(path):
 h=hashlib.sha256()
 with gzip.open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def receipts(r):return {t['symbol']:t['receipt_sha'] for t in r['tasks'] if t['state']=='COMPLETE'}
def main():
 OUT.mkdir(exist_ok=True);q=JobQueue();existing=q.list()
 if any(r['state'] in ('RUNNING','QUEUED','CANCEL_REQUESTED') for r in existing):raise RuntimeError('Another job is active; do not interrupt unrelated work')
 config=json.loads((ROOT/'outputs/intraday-engine-20261227/universe_config.json').read_text());save('intraday_config.json',config);job=q.submit(config,engine='intraday',workers=4);job_id=job['id'];save('submitted_job.json',job)
 if job['publication_complete']:raise RuntimeError('Diagnostic already complete; use saved verification instead of repeating faults')
 worker=q.start();save('coordinator_started.json',worker);print('Started durable universe job '+job_id,flush=True)
 def partial(minimum):
  r=q.get(job_id)
  if r['state'] in ('BLOCKED','FAILED'):raise RuntimeError(r['error'])
  return r if r['state']=='RUNNING' and minimum<=r['completed_tasks']<480 and r['active_symbols'] and r['runner_pid'] else None
 first=wait_for(lambda:partial(12),'initial committed checkpoints');save('before_coordinator_kill.json',first);w=q.worker_status()
 if not owned_alive(w['pid'],w['start'],'worker') or w.get('job_id')!=job_id:raise RuntimeError('Coordinator identity did not match the diagnostic')
 os.kill(w['pid'],signal.SIGKILL);wait_for(lambda:not q.worker_status()['running'],'coordinator death',15)
 def old_group_gone():
  for p in Path('/proc').iterdir():
   if p.name.isdigit():
    info=process_info(p.name)
    if info and info['session']==first['runner_pid'] and info['state']!='Z':return False
  return True
 parent_cleanup=bool(wait_for(old_group_gone,'parent-death process-group cleanup',15));print('Killed coordinator after '+str(first['completed_tasks'])+' committed stocks; isolated children stopped',flush=True)
 restarted=q.start();save('coordinator_restarted.json',restarted)
 second=wait_for(lambda:partial(min(first['completed_tasks']+12,100)) if q.get(job_id)['attempt']>=2 else None,'automatic checkpoint recovery');save('before_cancel.json',second)
 assert all(receipts(second).get(s)==h for s,h in receipts(first).items())
 requested=time.monotonic();q.cancel(job_id);cancelled=wait_for(lambda:(r if (r:=q.get(job_id))['state']=='CANCELLED' else None),'cancellation',20);cancel_latency=time.monotonic()-requested;save('cancelled_job.json',cancelled)
 try:q.results(job_id)
 except ValueError:unpublished_guard=True
 else:raise AssertionError('Cancelled partial results were presented as final')
 print('Cancelled after '+str(cancelled['completed_tasks'])+' committed stocks; resuming remaining stocks',flush=True)
 q.resume(job_id);q.start();finished=wait_for(lambda:(r if (r:=q.get(job_id))['publication_complete'] else None),'resumed universe completion');save('completed_job.json',finished)
 assert finished['completed_tasks']==500 and all(receipts(finished).get(s)==h for s,h in receipts(cancelled).items())
 original_record=json.loads((ROOT/'outputs/intraday-engine-20261227/universe_record.json').read_text());assert finished['run_id']==original_record['run_id'];old=ROOT/'outputs/intraday-engine-20261227/runs'/original_record['run_id'];new=Path(finished['result_path'])
 assert json.loads((old/'stock_results.json').read_text())==json.loads((new/'stock_results.json').read_text())
 comparisons=[]
 for sym in sorted(receipts(finished)):
  for name in ['trades.jsonl.gz','sessions.jsonl.gz']:
   assert unpacked_sha(old/'stocks'/sym/name)==unpacked_sha(new/'stocks'/sym/name),(sym,name)
  assert json.loads((old/'stocks'/sym/'summary.json').read_text())==json.loads((new/'stocks'/sym/'summary.json').read_text());comparisons.append(sym)
 events=finished['events'];commits=[e['detail']['symbol'] for e in events if e['type']=='CHECKPOINT_COMMITTED'];assert len(commits)==len(set(commits))==500
 # Use the public API's own PF filtering to verify unresolved claims never enter
 # an admitted complete-result screen (full descriptive records remain saved).
 selected=q.results(job_id,path='LONG_SHORT_STOP_FIRST',min_trades=20,min_pf='0');assert all(not r['unresolved_claim'] for r in selected)
 report=dict(status='PASS',job_id=job_id,backend_run_id=finished['run_id'],queue_state=finished['state'],stock_checkpoints=500,attempts=finished['attempts'],automatic_restart_reused_at_least=len(receipts(first)),cancel_resume_reused=len(receipts(cancelled)),cancel_latency_seconds=round(cancel_latency,3),parent_death_killed_owned_group=parent_cleanup,cancelled_results_not_published=unpublished_guard,unique_checkpoint_commits=len(commits),stock_result_rows_equal=3000,full_stock_trade_session_and_summary_parity=len(comparisons),quality_summary=finished['quality_summary'],source_and_strategy_changed=False,worker=q.worker_status())
 save('fault_recovery_verification.json',report);print(json.dumps({k:v for k,v in report.items() if k not in ('attempts','quality_summary','worker')},indent=2),flush=True)
if __name__=='__main__':main()
