#!/usr/bin/env python3
"""Unified local backtest entry point. Refresh uses public sources; no live trading."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.backtest_service import BacktestService
p=argparse.ArgumentParser();p.add_argument('command',choices=['catalog','validate','run','show','list','results','refresh','datasets','refresh-status']);p.add_argument('--config');p.add_argument('--run-id');p.add_argument('--workers',type=int,default=4);p.add_argument('--run-root');p.add_argument('--path');p.add_argument('--min-trades',type=int,default=0);p.add_argument('--min-pf');p.add_argument('--sort-by',default='symbol');p.add_argument('--descending',action='store_true');p.add_argument('--dataset-profile');p.add_argument('--through');p.add_argument('--bundle');p.add_argument('--no-activate',action='store_true');p.add_argument('--engine',choices=['delivery','intraday'],default='delivery');p.add_argument('--execution-profile');a=p.parse_args()
try:
 if a.engine=='intraday':
  if a.command in ('refresh','datasets','refresh-status'):raise ValueError('Intraday uses published inputs; refresh is a separate delivery/data operation')
  from backtests.intraday_service import IntradayService
  service=IntradayService(run_root=a.run_root,dataset_profile=a.dataset_profile,execution_profile=a.execution_profile)
 else:
  if a.execution_profile:raise ValueError('--execution-profile applies only to intraday')
  service=BacktestService(run_root=a.run_root,dataset_profile=a.dataset_profile)
 if a.command in ('refresh','datasets','refresh-status'):
  from backtests.data_refresh_service import DataRefreshService
  refresh=DataRefreshService()
  if a.command=='datasets':result=refresh.versions()
  elif a.command=='refresh-status':result=refresh.attempts()
  else:result=refresh.refresh(a.through,workers=a.workers,base_profile=a.dataset_profile,bundle=json.loads(Path(a.bundle).read_text()) if a.bundle else None,activate=not a.no_activate)
 elif a.command=='catalog':result=service.catalog()
 elif a.command=='list':result=service.list_runs()
 elif a.command=='show':result=service.get_run(a.run_id or '')
 elif a.command=='results':result=service.stock_rows(a.run_id or '',path=a.path,min_trades=a.min_trades,min_pf=a.min_pf,sort_by=a.sort_by,descending=a.descending)
 else:
  if not a.config:raise ValueError('--config is required')
  spec=json.loads(Path(a.config).read_text());result=service.validate(spec) if a.command=='validate' else service.execute(spec,workers=a.workers)
 print(json.dumps(result,indent=2,allow_nan=False))
except (ValueError,OSError,KeyError) as exc:print(json.dumps(dict(error=str(exc))),file=sys.stderr);raise SystemExit(2)
