#!/usr/bin/env python3
"""Durable local backtest queue. Does not place trades or modify source data."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.job_service import JobQueue,run_attempt
p=argparse.ArgumentParser();p.add_argument('command',choices=['submit','status','list','cancel','resume','start','stop','worker-status','worker','results','_run']);p.add_argument('--queue-root');p.add_argument('--config');p.add_argument('--engine',choices=['delivery','intraday'],default='delivery');p.add_argument('--workers',type=int);p.add_argument('--dataset-profile');p.add_argument('--execution-profile');p.add_argument('--job-id');p.add_argument('--once',action='store_true');p.add_argument('--idle-exit',action='store_true');p.add_argument('--owner');p.add_argument('--parent-pid',type=int);p.add_argument('--parent-start');p.add_argument('--path');p.add_argument('--min-trades',type=int,default=0);p.add_argument('--min-pf');p.add_argument('--sort-by',default='symbol');p.add_argument('--descending',action='store_true');a=p.parse_args()
try:
 q=JobQueue(a.queue_root)
 if a.command=='submit':
  if not a.config:raise ValueError('--config required')
  result=q.submit(json.loads(Path(a.config).read_text()),engine=a.engine,workers=a.workers or 4,dataset_profile=a.dataset_profile,execution_profile=a.execution_profile)
 elif a.command=='worker':q.work(once=a.once,idle_exit=a.idle_exit);result=q.worker_status()
 elif a.command=='_run':raise SystemExit(run_attempt(a.queue_root,a.job_id,a.owner,a.parent_pid,a.parent_start))
 elif a.command=='status':result=q.get(a.job_id)
 elif a.command=='list':result=q.list()
 elif a.command=='cancel':result=q.cancel(a.job_id)
 elif a.command=='resume':result=q.resume(a.job_id,a.workers)
 elif a.command=='start':result=q.start()
 elif a.command=='stop':result=q.stop()
 elif a.command=='worker-status':result=q.worker_status()
 else:result=q.results(a.job_id,path=a.path,min_trades=a.min_trades,min_pf=a.min_pf,sort_by=a.sort_by,descending=a.descending)
 print(json.dumps(result,indent=2,allow_nan=False))
except (ValueError,OSError,KeyError) as exc:print(json.dumps(dict(error=str(exc))),file=sys.stderr);raise SystemExit(2)
