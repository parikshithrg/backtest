#!/usr/bin/env python3
"""Release read-only SQLite/checkpoint/publication audit, no queue imports."""
from pathlib import Path
from collections import Counter
import fcntl,hashlib,json,os,sqlite3
ROOT=Path(__file__).resolve().parents[1];QUEUE=ROOT/'data/backtest_jobs';OUT=ROOT/'outputs/release-verification-20261228'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
c=sqlite3.connect((QUEUE/'queue.sqlite3').as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row;assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok';jobs=[dict(r) for r in c.execute('SELECT * FROM jobs ORDER BY created')];reports=[];task_files=published_files=0
for j in jobs:
 assert j['state']=='COMPLETE_WITH_FLAGS' and j['error'] is None
 payload=json.loads(j['payload']);assert digest(payload)==j['id'];assert json.loads((QUEUE/'jobs'/j['id']/'request.json').read_text())==payload
 for p,h in (payload['queue_pins']|payload['backend_manifest']['pins']).items():assert sha(p)==h,p
 tasks=[dict(r) for r in c.execute('SELECT * FROM tasks WHERE job_id=? ORDER BY symbol',(j['id'],))];events=[dict(r) for r in c.execute('SELECT * FROM events WHERE job_id=? ORDER BY seq',(j['id'],))];attempts=[dict(r) for r in c.execute('SELECT * FROM attempts WHERE job_id=? ORDER BY number',(j['id'],))];assert all(a['ended'] for a in attempts)
 commits=[json.loads(e['detail'])['symbol'] for e in events if e['type']=='CHECKPOINT_COMMITTED'];assert len(commits)==len(set(commits))==len(tasks)
 for t in tasks:
  assert t['state']=='COMPLETE';receipt=(QUEUE/t['receipt_path']).resolve();assert receipt.is_relative_to(QUEUE/'jobs'/j['id']) and sha(receipt)==t['receipt_sha'];r=json.loads(receipt.read_text());assert r['job_id']==j['id'] and r['symbol']==t['symbol']
  for relative,h in r['files'].items():
   p=(receipt.parent/relative).resolve();assert p.is_relative_to(receipt.parent) and sha(p)==h;task_files+=1
 result=Path(j['result_path']);assert result.is_relative_to(QUEUE/'results');assert json.loads((result/'manifest.json').read_text())==payload['backend_manifest'];run_id=digest(payload['backend_manifest']);record=json.loads((result/'record.json').read_text());assert record['run_id']==run_id==result.name and record['status']==j['backend_state']
 for relative,h in json.loads((result/'artifacts.json').read_text()).items():
  p=(result/relative).resolve();assert p.is_relative_to(result) and sha(p)==h;published_files+=1
 rows=json.loads((result/'stock_results.json').read_text());quality=json.loads((QUEUE/'jobs'/j['id']/'quality_summary.json').read_text());assert quality['backend_state']==record['status'];assert quality['unresolved_paths']==sum(bool(r.get('unresolved_claim') or r.get('ending_claim_locked')) for r in rows)
 reports.append(dict(job_id=j['id'],engine=payload['engine'],shared=payload['shared'],state=j['state'],backend_run_id=run_id,tasks=len(tasks),commits=len(commits),task_attempt_distribution=dict(Counter(t['attempt'] for t in tasks)),attempt_states=[a['state'] for a in attempts],result_rows=len(rows),unresolved_paths=quality['unresolved_paths']))
with (QUEUE/'worker.lock').open('a') as lock:
 try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:coordinator_exclusively_locked=True
 else:fcntl.flock(lock,fcntl.LOCK_UN);raise AssertionError('Coordinator lock is not held')
health=json.loads((QUEUE/'worker.json').read_text());raw=Path(f'/proc/{health["pid"]}/stat').read_text();parts=raw[raw.rfind(')')+2:].split();assert parts[19]==health['start'] and parts[0]!='Z';assert b'worker' in Path(f'/proc/{health["pid"]}/cmdline').read_bytes().split(b'\0')
preserve=json.loads((ROOT/'outputs/kite-quality-20261227/preservation_pins.json').read_text());daily=json.loads((ROOT/'outputs/daily-delivery-20261227/receipt.json').read_text());preserve[daily['profile']]=daily['profile_sha256'];oldcode=json.loads((ROOT/'outputs/intraday-engine-20261227/input_capsule/manifest.json').read_text())
for r in oldcode['files'].values():preserve[r['source']]=r['sha256']
for p,h in preserve.items():assert sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h,p
snapshot=OUT/'queue_snapshot.sqlite3';dst=sqlite3.connect(snapshot);c.backup(dst);dst.close();c.close()
report=dict(status='PASS',database_integrity='ok',jobs=reports,checkpoint_files_verified=task_files,published_artifact_files_verified=published_files,coordinator_exclusively_locked=True,coordinator_pid=health['pid'],original_source_and_execution_code_pins_preserved=len(preserve),snapshot_sha256=sha(snapshot),scope='PROCESS_RESTART_AND_DURABLE_COMMIT_AUDIT_NOT_PHYSICAL_POWER_LOSS_CERTIFICATION')
(OUT/'storage_audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
