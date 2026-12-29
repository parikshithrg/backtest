"""Durable local job state; calculation workers never write this SQLite store."""
from contextlib import contextmanager,closing
from datetime import datetime,timezone
from pathlib import Path
import json,os,re,sqlite3,uuid,hashlib

STATES=('QUEUED','RUNNING','CANCEL_REQUESTED','CANCELLED','INTERRUPTED','FAILED','BLOCKED','COMPLETE','COMPLETE_WITH_FLAGS')
def now():return datetime.now(timezone.utc).isoformat()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(v):return hashlib.sha256(canonical(v).encode()).hexdigest()
def fsync_dir(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def durable_json(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
 with tmp.open('w') as f:f.write(canonical(value));f.flush();os.fsync(f.fileno())
 os.replace(tmp,path);fsync_dir(path.parent)
def check_id(job_id):
 if not isinstance(job_id,str) or not re.fullmatch('[0-9a-f]{64}',job_id):raise ValueError('Invalid job ID')
 return job_id

class JobStore:
 def __init__(self,root):
  self.root=Path(root).resolve();self.root.mkdir(parents=True,exist_ok=True);self.path=self.root/'queue.sqlite3'
  with closing(self.connect()) as c:
   c.executescript('''
   CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,payload TEXT NOT NULL,state TEXT NOT NULL,created TEXT NOT NULL,updated TEXT NOT NULL,owner TEXT,attempt INTEGER NOT NULL DEFAULT 0,workers INTEGER NOT NULL,heartbeat TEXT,runner_pid INTEGER,runner_start TEXT,backend_state TEXT,error TEXT,result_path TEXT);
   CREATE TABLE IF NOT EXISTS tasks(job_id TEXT NOT NULL,symbol TEXT NOT NULL,state TEXT NOT NULL DEFAULT 'PENDING',attempt INTEGER NOT NULL DEFAULT 0,receipt_path TEXT,receipt_sha TEXT,error TEXT,PRIMARY KEY(job_id,symbol));
   CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT,job_id TEXT NOT NULL,at TEXT NOT NULL,type TEXT NOT NULL,detail TEXT NOT NULL);
   CREATE TABLE IF NOT EXISTS attempts(job_id TEXT NOT NULL,number INTEGER NOT NULL,owner TEXT NOT NULL,started TEXT NOT NULL,ended TEXT,state TEXT,PRIMARY KEY(job_id,number));
   ''')
 def connect(self):
  c=sqlite3.connect(self.path,timeout=30,isolation_level=None);c.row_factory=sqlite3.Row;c.execute('PRAGMA journal_mode=WAL');c.execute('PRAGMA synchronous=FULL');c.execute('PRAGMA busy_timeout=30000');return c
 @contextmanager
 def transaction(self):
  c=self.connect()
  try:c.execute('BEGIN IMMEDIATE');yield c;c.execute('COMMIT')
  except BaseException:
   if c.in_transaction:c.execute('ROLLBACK')
   raise
  finally:c.close()
 def event(self,c,job_id,kind,detail=None):c.execute('INSERT INTO events(job_id,at,type,detail) VALUES(?,?,?,?)',(job_id,now(),kind,canonical(detail or {})))
 def folder(self,job_id):return self.root/'jobs'/check_id(job_id)
 def insert(self,payload,symbols,workers):
  job_id=digest(payload);folder=self.folder(job_id);folder.mkdir(parents=True,exist_ok=True)
  with self.transaction() as c:
   old=c.execute('SELECT id FROM jobs WHERE id=?',(job_id,)).fetchone()
   if not old:
    durable_json(folder/'request.json',payload);stamp=now();c.execute('INSERT INTO jobs(id,payload,state,created,updated,workers) VALUES(?,?,?,?,?,?)',(job_id,canonical(payload),'QUEUED',stamp,stamp,workers));c.executemany('INSERT INTO tasks(job_id,symbol) VALUES(?,?)',[(job_id,s) for s in symbols]);self.event(c,job_id,'SUBMITTED',dict(total_tasks=len(symbols),workers=workers))
  return self.get(job_id)|dict(deduplicated=bool(old))
 def get(self,job_id):
  check_id(job_id)
  with closing(self.connect()) as c:
   r=c.execute('SELECT * FROM jobs WHERE id=?',(job_id,)).fetchone()
   if r is None:raise ValueError('Job not found')
   tasks=[dict(x) for x in c.execute('SELECT * FROM tasks WHERE job_id=? ORDER BY symbol',(job_id,))];events=[dict(x) for x in c.execute('SELECT * FROM events WHERE job_id=? ORDER BY seq',(job_id,))];attempts=[dict(x) for x in c.execute('SELECT * FROM attempts WHERE job_id=? ORDER BY number',(job_id,))]
  r=dict(r);payload=json.loads(r.pop('payload'));r['engine']=payload['engine'];r['run_id']=digest(payload['backend_manifest']);r['warnings']=payload['warnings'];r['spec']=payload['backend_manifest']['spec'];r['tasks']=tasks;r['attempts']=attempts
  for e in events:e['detail']=json.loads(e['detail'])
  r['events']=events;r['completed_tasks']=sum(x['state']=='COMPLETE' for x in tasks);r['total_tasks']=len(tasks);r['progress_pct']=round(100*r['completed_tasks']/len(tasks),2) if tasks else 0;r['progress_unit']='PORTFOLIO' if payload['shared'] else 'STOCK';r['publication_complete']=r['state'] in ('COMPLETE','COMPLETE_WITH_FLAGS')
  r['phase']='PUBLISHING' if r['state']=='RUNNING' and r['completed_tasks']==r['total_tasks'] else r['state'];r['active_symbols']=[t['symbol'] for t in tasks if t['state']=='RUNNING']
  quality=self.folder(job_id)/'quality_summary.json'
  if quality.exists():r['quality_summary']=json.loads(quality.read_text())
  return r
 def payload(self,job_id):
  with closing(self.connect()) as c:r=c.execute('SELECT payload FROM jobs WHERE id=?',(check_id(job_id),)).fetchone()
  if r is None:raise ValueError('Job not found')
  p=json.loads(r[0]);path=self.folder(job_id)/'request.json'
  if digest(p)!=job_id or json.loads(path.read_text())!=p:raise ValueError('Queued request integrity mismatch')
  return p
 def list(self):
  with closing(self.connect()) as c:ids=[r[0] for r in c.execute('SELECT id FROM jobs ORDER BY created DESC LIMIT 50')]
  return [self.get(i) for i in ids]
 def claim(self):
  with self.transaction() as c:
   r=c.execute("SELECT * FROM jobs WHERE state='QUEUED' ORDER BY created,id LIMIT 1").fetchone()
   if not r:return None
   owner=uuid.uuid4().hex;n=r['attempt']+1;stamp=now();c.execute("UPDATE jobs SET state='RUNNING',owner=?,attempt=?,updated=?,heartbeat=?,error=NULL,runner_pid=NULL,runner_start=NULL WHERE id=?",(owner,n,stamp,stamp,r['id']));c.execute('INSERT INTO attempts(job_id,number,owner,started,state) VALUES(?,?,?,?,?)',(r['id'],n,owner,stamp,'RUNNING'));self.event(c,r['id'],'CLAIMED',dict(owner=owner,attempt=n))
   return dict(id=r['id'],owner=owner,attempt=n,workers=r['workers'])
 def fence(self,c,job_id,owner,*,allow_cancel=False):
  r=c.execute('SELECT * FROM jobs WHERE id=?',(job_id,)).fetchone()
  if r is None or r['owner']!=owner or r['state'] not in (('RUNNING','CANCEL_REQUESTED') if allow_cancel else ('RUNNING',)):raise RuntimeError('Job ownership lost or cancellation requested')
  return r
 def finish(self,job_id,owner,state,*,error=None,backend_state=None,result_path=None):
  if state not in STATES:raise ValueError('Invalid terminal state')
  with self.transaction() as c:
   self.fence(c,job_id,owner,allow_cancel=True);stamp=now();c.execute('UPDATE jobs SET state=?,updated=?,error=?,backend_state=?,result_path=? WHERE id=?',(state,stamp,error,backend_state,result_path,job_id));c.execute('UPDATE attempts SET ended=?,state=? WHERE job_id=? AND owner=?',(stamp,state,job_id,owner));self.event(c,job_id,state,dict(error=error,backend_state=backend_state))
 def cancel(self,job_id):
  with self.transaction() as c:
   r=c.execute('SELECT * FROM jobs WHERE id=?',(check_id(job_id),)).fetchone()
   if not r:raise ValueError('Job not found')
   state='CANCELLED' if r['state'] in ('QUEUED','INTERRUPTED','FAILED','BLOCKED') else 'CANCEL_REQUESTED' if r['state']=='RUNNING' else r['state']
   if state!=r['state']:c.execute('UPDATE jobs SET state=?,updated=? WHERE id=?',(state,now(),job_id));self.event(c,job_id,'CANCEL_REQUEST',dict(state=state))
  return self.get(job_id)
