"""Frozen, offline, bounded parallel data audits. Never runs a trading strategy."""
import csv,fcntl,hashlib,json,os,shutil,sqlite3,time,multiprocessing
from concurrent.futures import ThreadPoolExecutor,ProcessPoolExecutor,as_completed
from pathlib import Path
from .data_store import digest,encoded,immutable_write,atomic_json
from .readiness_plan import collection_gate,validate_policy


def file_hash(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
 return h.hexdigest()


def copy_verified(source,target,sha,expected_bytes=None):
 """Freeze external bytes while hashing once; never silently trust a path."""
 source=Path(source);target=Path(target);target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists():
  if file_hash(target)!=sha:raise ValueError('Frozen file changed: '+str(target))
  return target.stat().st_size
 h=hashlib.sha256();n=0;temp=target.with_suffix('.copying')
 try:
  with source.open('rb') as src,temp.open('xb') as out:
   for part in iter(lambda:src.read(1024*1024),b''):out.write(part);h.update(part);n+=len(part)
  if h.hexdigest()!=sha or (expected_bytes is not None and n!=expected_bytes):raise ValueError('Source bytes differ from registered hash/length')
  os.replace(temp,target);target.chmod(0o444);return n
 finally:
  temp.unlink(missing_ok=True)


def _freeze_source(item):
 sha,path,metadata,folder=item;cap=json.loads(metadata);target=Path(folder)/sha[:2]/sha
 try:
  if cap.get('sha256')!=sha:raise ValueError('Source metadata SHA mismatch')
  if cap.get('capture_id') and digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))!=cap['capture_id']:raise ValueError('Capture metadata hash mismatch')
  size=copy_verified(path,target,sha,cap.get('bytes'))
  return sha,dict(passed=True,sha256=sha,bytes=size,frozen_path=str(target),original_path=path,capture_metadata=cap)
 except Exception as exc:return sha,dict(passed=False,sha256=sha,original_path=path,error=str(exc))


def freeze_snapshot(root,output,policy,inventory,*,expected_stocks=500):
 root=Path(root).resolve();output=Path(output).resolve();folder=output/'snapshot';manifest_path=folder/'manifest.json'
 if manifest_path.exists():raise ValueError('Use audit_existing for a frozen snapshot; never replace it')
 validate_policy(policy);progress=json.loads((root/'collection_progress.json').read_text())
 if collection_gate(progress)!='READY_TO_FREEZE_SNAPSHOT':raise ValueError('Collection scope not accepted')
 folder.mkdir(parents=True,exist_ok=True)
 inventory=json.loads(json.dumps(inventory))
 for symbol,ctx in inventory.get('contexts',{}).items():
  ctx['native_evidence_hashes']=sorted({h for f in inventory.get('files',[]) if symbol in f.get('symbols',[]) or 'calendar' in f.get('kind','') for h in f.get('declared_native_source_sha256',[])})
 immutable_write(folder/'progress.json',encoded(progress));immutable_write(folder/'policy.json',encoded(policy));immutable_write(folder/'evidence_inventory.json',encoded(inventory))
 with (root/'collector.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  live=sqlite3.connect((root/'market.sqlite3').as_uri()+'?mode=ro',uri=True);dest=sqlite3.connect(folder/'market.sqlite3')
  try:live.backup(dest,pages=8192);dest.commit()
  finally:dest.close();live.close()
 db=folder/'market.sqlite3';db.chmod(0o444);c=sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)
 try:
  if c.execute('pragma quick_check').fetchone()[0]!='ok':raise ValueError('Frozen SQLite integrity check failed')
  stocks=[];source_ids=set()
  for sid,meta in c.execute("select id,metadata from series where id like 'NSE:%' order by id"):
   m=json.loads(meta)
   if m.get('asset_class')!='equity':continue
   h=hashlib.sha256();n=0;dates=[];refs=set()
   for row in c.execute('select session,sha,value,payload_hash,payload from observations where series_id=? and session>=? order by session,sha',(sid,policy['stock_start'])):
    h.update(encoded(row));n+=1;dates.append(row[0]);refs.add(row[1])
   if not n:continue
   source_ids.update(refs);stocks.append(dict(series_id=sid,symbol=sid[4:],metadata=m,observed_from=dates[0],observed_to=dates[-1],source_versions=n,observed_sessions=len(set(dates)),observation_manifest_sha256=h.hexdigest(),source_hashes=sorted(refs)))
  if len(stocks)!=expected_stocks:raise ValueError('Unexpected ordinary stock universe: '+str(len(stocks)))
  if set(inventory.get('contexts',{}))!={s['symbol'] for s in stocks}:raise ValueError('Frozen universe and evidence contexts differ')
  snapshots=[dict(id=i,kind=k,metadata=json.loads(m)) for i,k,m in c.execute('select id,kind,metadata from snapshots order by id')]
  jobs=[];missing_proof={}
  source_ids.update(inventory.get('shared',{}).get('native_source_sha256',[]))
  for sha in sorted(source_ids):
   row=c.execute('select path,metadata from sources where sha=?',(sha,)).fetchone()
   if row is None:
    location=inventory.get('shared',{}).get('native_source_locations',{}).get(sha)
    if isinstance(location,dict):location=location.get('path')
    if location and Path(location).is_file():row=(location,json.dumps(dict(sha256=sha,bytes=Path(location).stat().st_size,provenance_basis='Native evidence reference resolved from preserved separate source store; not a registered quote source')))
    else:
     missing_proof[sha]=dict(passed=False,sha256=sha,error='Referenced native evidence bytes unavailable; not certified');continue
   jobs.append((sha,row[0],row[1],str(folder/'sources')))
 finally:c.close()
 with ThreadPoolExecutor(max_workers=policy['workers']) as pool:source_proof=dict(pool.map(_freeze_source,jobs))
 source_proof.update(missing_proof)
 evidence_files=[]
 for item in inventory.get('files',[]):
  sha=item['sha256'];p=folder/'evidence'/sha[:2]/sha;copy_verified(item['path'],p,sha,item.get('bytes'));evidence_files.append({**item,'frozen_path':str(p)})
 proof=dict(schema='frozen-shared-source-proof-v1',sources=source_proof,passed=sum(x['passed'] for x in source_proof.values()),failed=sum(not x['passed'] for x in source_proof.values()),evidence_files=evidence_files)
 immutable_write(folder/'shared_verification.json',encoded(proof));immutable_write(folder/'stocks.json',encoded(stocks));immutable_write(folder/'membership_snapshots.json',encoded(snapshots))
 manifest=dict(schema='frozen-universe-readiness-snapshot-v1',database_path=str(db),database_sha256=file_hash(db),policy_hash=digest(encoded(policy)),progress_hash=digest(encoded(progress)),evidence_inventory_hash=digest(encoded(inventory)),stock_manifest_hash=digest(encoded(stocks)),shared_proof_hash=digest(encoded(proof)),membership_snapshots_hash=digest(encoded(snapshots)),stock_count=len(stocks),observed_cutoff=max(s['observed_to'] for s in stocks),working_start=policy['stock_start'],network_requests=0,full_history_certified=False,backtesting_admitted=False)
 manifest['snapshot_id']=digest(encoded(manifest));immutable_write(manifest_path,encoded(manifest));return manifest


def dependency_key(stock,context,proof,policy,code_hash):
 dependencies=set(stock['source_hashes'])|set(context.get('native_evidence_hashes',[]))
 sources={sha:{k:v for k,v in proof.get(sha,dict(passed=False,error='Missing native dependency')).items() if k not in ('original_path','frozen_path')} for sha in sorted(dependencies)}
 return digest(encoded(dict(stock=stock,context=context,source_verification=sources,policy=policy,code_hash=code_hash)))


def _stock_job(job):
 from .readiness_checks import audit_stock
 stock,context,proof,policy,code_hash,db,cache_folder=job
 key=dependency_key(stock,context,proof,policy,code_hash);cache=Path(cache_folder)/(key+'.json')
 if cache.exists():
  data=json.loads(cache.read_text())
  if data.get('dependency_key')!=key or data.get('result_hash')!=digest(encoded(data['result'])):raise ValueError('Audit cache changed')
  return dict(symbol=stock['symbol'],dependency_key=key,cache_hit=True,result=data['result'])
 context=dict(context);context['source_integrity']={sha:proof[sha]['passed'] for sha in stock['source_hashes']};context['source_integrity_verified']=all(context['source_integrity'].values())
 context.setdefault('unresolved_cases',context.get('active_cases',[]));context.setdefault('explained_cases',[])
 context.setdefault('identity_verified',False);context.setdefault('corporate_actions_verified',False);context.setdefault('calendar_verified',False)
 c=sqlite3.connect(Path(db).as_uri()+'?mode=ro&immutable=1',uri=True)
 try:
  records=(dict(session=d,sha=sha,value=value,payload=p,payload_hash=h) for d,sha,value,p,h in c.execute('select session,sha,value,payload,payload_hash from observations where series_id=? and session>=? order by session,sha',(stock['series_id'],policy['stock_start'])))
  result=audit_stock(stock['symbol'],records,context)
 finally:c.close()
 data=dict(dependency_key=key,result_hash=digest(encoded(result)),result=result);immutable_write(cache,encoded(data));return dict(symbol=stock['symbol'],dependency_key=key,cache_hit=False,result=result)


def verify_frozen_source(item):
 sha,record=item;record=dict(record)
 if record.get('passed'):
  path=record.get('frozen_path')
  if not path or not Path(path).is_file() or file_hash(path)!=sha:
   record.update(passed=False,error='Frozen native source changed or missing')
 return sha,record


def audit_existing(output,cache_folder,*,workers=4,result_name='audit'):
 output=Path(output).resolve();folder=output/'snapshot';load=lambda p:json.loads(p.read_text());manifest=load(folder/'manifest.json');policy=load(folder/'policy.json');stocks=load(folder/'stocks.json');inventory=load(folder/'evidence_inventory.json');shared=load(folder/'shared_verification.json')
 if workers<1 or workers>4:raise ValueError('Workers must be 1..4')
 validate_policy(policy)
 # Frozen manifests and DB are checked once, outside per-stock workers.
 if file_hash(manifest['database_path'])!=manifest['database_sha256']:raise ValueError('Frozen database changed')
 for key,obj in [('policy_hash',policy),('stock_manifest_hash',stocks),('evidence_inventory_hash',inventory),('shared_proof_hash',shared),('progress_hash',load(folder/'progress.json')),('membership_snapshots_hash',load(folder/'membership_snapshots.json'))]:
  if digest(encoded(obj))!=manifest[key]:raise ValueError('Frozen manifest changed: '+key)
 with ThreadPoolExecutor(max_workers=workers) as pool:effective_sources=dict(pool.map(verify_frozen_source,shared['sources'].items()))
 for item in shared.get('evidence_files',[]):
  if not Path(item['frozen_path']).is_file() or file_hash(item['frozen_path'])!=item['sha256']:raise ValueError('Frozen evidence dependency changed')
 code_files=[Path(__file__),Path(__file__).with_name('readiness_checks.py'),Path(__file__).with_name('readiness_evidence.py')];code_hash=digest(encoded({p.name:file_hash(p) for p in code_files}))
 jobs=[(s,inventory['contexts'].get(s['symbol'],{}),effective_sources,policy,code_hash,manifest['database_path'],str(Path(cache_folder).resolve())) for s in stocks]
 results=[];started=time.monotonic()
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
  futures=[pool.submit(_stock_job,j) for j in jobs]
  for f in as_completed(futures):
   results.append(f.result())
   if len(results)%50==0:print(json.dumps(dict(phase='parallel_stock_audit',completed=len(results),total=len(jobs))),flush=True)
 results.sort(key=lambda x:x['symbol'])
 states={};checks={};findings=[]
 for item in results:
  r=item['result'];state=r.get('audit_state','REVIEW');states[state]=states.get(state,0)+1
  for name,value in r.get('checks',{}).items():
   status=value.get('state',value.get('status','REVIEW')) if isinstance(value,dict) else value;checks.setdefault(name,{});checks[name][status]=checks[name].get(status,0)+1
  for finding in r.get('findings',[]):findings.append(dict(symbol=item['symbol'],**finding) if isinstance(finding,dict) else dict(symbol=item['symbol'],code=finding))
 summary=dict(schema='parallel-universe-readiness-result-v1',snapshot_id=manifest['snapshot_id'],audit_code_hash=code_hash,stock_count=len(results),workers=workers,elapsed_seconds=round(time.monotonic()-started,3),cache_hits=sum(x['cache_hit'] for x in results),states=states,checks=checks,source_files_verified=sum(x['passed'] for x in effective_sources.values()),source_files_failed=sum(not x['passed'] for x in effective_sources.values()),findings=len(findings),backtesting_admitted=False,strategies_run=0)
 out=output/result_name
 immutable_write(out/'results.json',encoded(results));immutable_write(out/'summary.json',encoded(summary));immutable_write(out/'findings.json',encoded(findings))
 fields=['symbol','audit_state','observed_from','observed_to','sessions','candidate_windows','verified_windows','blocker_codes']
 from io import StringIO
 stream=StringIO();w=csv.DictWriter(stream,fieldnames=fields);w.writeheader()
 for item in results:
  r=item['result'];counts=r.get('counts',{});w.writerow(dict(symbol=item['symbol'],audit_state=r.get('audit_state','REVIEW'),observed_from=r.get('observed_from',''),observed_to=r.get('observed_to',''),sessions=r.get('sessions',counts.get('sessions','')),candidate_windows=len(r.get('candidate_observed_windows',[])),verified_windows=len(r.get('verified_usable_windows',[])),blocker_codes=json.dumps(r.get('blocker_codes',[]))))
 immutable_write(out/'stocks.csv',stream.getvalue().encode());return summary
