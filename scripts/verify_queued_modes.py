#!/usr/bin/env python3
"""Real-data delivery and atomic shared-cash parity through the durable queue."""
from pathlib import Path
import gzip,hashlib,json,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.job_service import JobQueue
q=JobQueue();out=ROOT/'outputs/background-jobs-20261227';daily=ROOT/'outputs/daily-delivery-20261227';profile=ROOT/json.loads((ROOT/'data/daily_delivery/latest.json').read_text())['profile_path'];submitted=[]
for label,configfile,oldrecord in [('delivery','baseline_config.json','run_record.json'),('shared','shared_smoke_config.json','shared_smoke_record.json')]:
 config=json.loads((daily/configfile).read_text());job=q.submit(config,dataset_profile=profile,workers=4);submitted.append((label,job,oldrecord));(out/(label+'_submitted.json')).write_text(json.dumps(job,indent=2)+'\n')
q.start();reports=[]
for label,j,oldrecord in submitted:
 start=time.monotonic()
 while True:
  r=q.get(j['id'])
  if r['publication_complete']:break
  if r['state'] in ('FAILED','BLOCKED','CANCELLED'):raise RuntimeError(str(r.get('error') or r['state']))
  if time.monotonic()-start>600:raise RuntimeError('Timed out: '+label)
  time.sleep(.2)
 old_r=json.loads((daily/oldrecord).read_text());assert r['run_id']==old_r['run_id'];old=daily/'runs'/r['run_id'];new=Path(r['result_path']);assert json.loads((old/'stock_results.json').read_text())==json.loads((new/'stock_results.json').read_text());assert json.loads((old/'portfolio_results.json').read_text())==json.loads((new/'portfolio_results.json').read_text())
 if label=='delivery':
  names=sorted(p.name for p in (old/'stocks').glob('*.json.gz'));assert len(names)==500
  for name in names:
   assert json.loads(gzip.decompress((old/'stocks'/name).read_bytes()))==json.loads(gzip.decompress((new/'stocks'/name).read_bytes())),name
 else:assert json.loads(gzip.decompress((old/'shared.json.gz').read_bytes()))==json.loads(gzip.decompress((new/'shared.json.gz').read_bytes()))
 report=dict(engine=label,status='PASS',job_id=r['id'],backend_run_id=r['run_id'],queue_state=r['state'],backend_state=r['backend_state'],tasks=r['total_tasks'],progress_unit=r['progress_unit'],stock_result_rows=len(json.loads((new/'stock_results.json').read_text())),full_detail_ledger_parity=True,quality_summary=r['quality_summary']);reports.append(report);(out/(label+'_completed.json')).write_text(json.dumps(r,indent=2)+'\n');print(label+' numeric/detail parity PASS',flush=True)
(out/'mode_parity_verification.json').write_text(json.dumps(dict(status='PASS',cases=reports),indent=2)+'\n')
