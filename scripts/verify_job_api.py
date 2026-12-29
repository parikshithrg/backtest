#!/usr/bin/env python3
"""Ephemeral localhost HTTP probe while the real calculation queue is active."""
from pathlib import Path
from http.server import ThreadingHTTPServer
import importlib.util,json,statistics,sys,tempfile,threading,time
from urllib.request import Request,urlopen
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.job_service import JobQueue
spec=importlib.util.spec_from_file_location('backtests_site_job_probe',ROOT/'site/server.py');site=importlib.util.module_from_spec(spec);spec.loader.exec_module(site)
q=JobQueue();record=json.loads((ROOT/'outputs/background-jobs-20261227/submitted_job.json').read_text());job_id=record['id']
with tempfile.TemporaryDirectory() as tmp:
 service=site.SiteService(store_root=Path(tmp)/'store',run_root=Path(tmp)/'runs');service._backtest_jobs=q
 server=ThreadingHTTPServer(('127.0.0.1',0),site.Handler);server.service=service;thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base='http://127.0.0.1:'+str(server.server_port);latencies=[];states=[]
 try:
  for _ in range(8):
   start=time.monotonic()
   with urlopen(base+'/api/backtest-jobs/'+job_id,timeout=10) as r:body=json.load(r);assert r.status==200
   latencies.append(time.monotonic()-start);states.append(body['state']);assert body['warnings'] and 'publication_complete' in body and 'progress_unit' in body
  with urlopen(base+'/api/backtest-jobs',timeout=10) as r:listing=json.load(r);assert listing['worker']['running']
  request=Request(base+'/api/backtest-jobs/'+'0'*64+'/cancel',data=b'{}',headers={'Content-Type':'application/json','X-Backtests-Token':'invalid'},method='POST')
  try:urlopen(request,timeout=5)
  except HTTPError as e:assert e.code==403
  else:raise AssertionError('Token guard failed')
  report=dict(status='PASS',job_id=job_id,polls=8,observed_states=states,max_status_latency_seconds=round(max(latencies),4),mean_status_latency_seconds=round(statistics.mean(latencies),4),coordinator_alive=True,wrong_token_rejected=True,source_writes=False,ephemeral_http_server=True)
 finally:server.shutdown();server.server_close();thread.join(timeout=5)
p=ROOT/'outputs/background-jobs-20261227/api_verification.json';p.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
