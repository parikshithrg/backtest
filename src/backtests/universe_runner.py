"""Offline, resumable isolated-stock research batches; shared writes stay serial."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import ast,csv,fcntl,gzip,hashlib,json,sys,multiprocessing
from .data_store import encoded,digest,immutable_write
from .universe_inputs import RECIPE,run_packet,metrics,thaw

CODE_FILES=('universe_runner.py','universe_inputs.py','universe_kernel.py','baseline_brackets_v2.py','baseline_admission.py','execution_scenarios.py','execution_terms.py','historical_execution_terms.py','data_store.py')
EVIDENCE_ROLES=('sources','identity_actions','causal','execution')

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
 return h.hexdigest()

def safe(root,path):
 p=(root/path).resolve()
 if not p.is_relative_to(root):raise ValueError('Input path outside project')
 return p

def code_pins(root):
 pending=list(CODE_FILES);seen=set()
 while pending:
  name=pending.pop()
  if name in seen:continue
  seen.add(name);p=root/'src/backtests'/name
  for node in ast.walk(ast.parse(p.read_text())):
   if isinstance(node,ast.ImportFrom) and node.level==1 and node.module:
    dependency=node.module.replace('.','/')+'.py'
    if (root/'src/backtests'/dependency).is_file():pending.append(dependency)
 pins={str(Path('src/backtests')/name):sha(root/'src/backtests'/name) for name in sorted(seen)}
 pins['scripts/universe_backtest.py']=sha(root/'scripts/universe_backtest.py')
 return pins

def verify_pins(root,pins):
 if not pins:raise ValueError('Nonempty evidence/code pins required')
 for p,h in pins.items():
  if sha(safe(root,p))!=h:raise ValueError('Pinned input changed: '+p)

def packet_from_frozen_reliance(root,receipt):
 """Only repackage exact previously admitted inputs; no eligibility expansion."""
 from .baseline_admission import resolve_release
 from .baseline_brackets_v2 import SPEC
 r=json.loads(receipt.read_text())
 if r.get('state')!='CONDITIONALLY_ADMITTED_BRACKET_BASELINE_V2' or r.get('spec')!=SPEC or r.get('live_orders_admitted') is not False:raise ValueError('Exact prior v2 admission required')
 verify_pins(root,r['pins'])
 bundle=resolve_release(safe(root,r['source_v1_release']),root=root)
 rows=json.loads(safe(root,r['native_ohlc']).read_text())['rows'];events=[]
 for event in bundle.events:
  ratio=event['new_units_per_old_unit']
  if dict(ratio)!={'numerator':2,'denominator':1}:raise ValueError('Prior scope changed')
  events.append(dict(event_id=event['event_id'],effective_on=event['effective_on'],kind='BONUS',multiplier=2))
 return dict(schema='NORMALIZED_RESEARCH_PACKET_V1',kind='historical',symbol='RELIANCE',window=[bundle.market[0].session,bundle.market[-1].session],dataset_origin=bundle.dataset_origin,price_basis='RAW_UNITS',cash_dividends=False,rows=rows,events=events,terms=thaw(bundle.terms),low_variants={'NATIVE':{},'ALTERNATE':{'2017-07-10':'1489.10'}},qualifications=['Conditional original source-bounded pilot scope only','Not strict historically certified information/execution','Current-constituent selection is retrospective'])

def verify_admission(root,entry,packet):
 admission=entry['admission']
 if admission['kind']=='SYNTHETIC_IMPLEMENTATION_CHECK':
  if packet['kind']!='synthetic' or not packet['symbol'].startswith('TEST:'):raise ValueError('Synthetic admission cannot run actual symbols')
  return
 if packet['kind']!='historical':raise ValueError('Historical admission requires historical origin')
 if admission['kind']=='FROZEN_RELIANCE_V2':
  path=safe(root,admission['receipt_path'])
  if sha(path)!=admission['receipt_sha256']:raise ValueError('Prior receipt changed')
  if encoded(packet_from_frozen_reliance(root,path))!=encoded(packet):raise ValueError('Packet differs from admitted native inputs')
  return
 if admission['kind']!='AUDITED_PACKET_V1':raise ValueError('No supported historical admission')
 # Exact reviewed packet bindings are mandatory. Reports attest evidence;
 # checking their bytes does not independently certify that evidence's truth.
 reports=admission['reports']
 if set(reports)!=set(EVIDENCE_ROLES) or len({str(safe(root,v['path'])) for v in reports.values()})!=4:raise ValueError('Four distinct scoped review reports required')
 for role,ref in reports.items():
  p=safe(root,ref['path'])
  if sha(p)!=ref['sha256']:raise ValueError('Admission report changed')
  v=json.loads(p.read_text())
  if v.get('state')!='PASS' or v.get('role')!=role or v.get('decision')!='CONDITIONAL_RESEARCH_ONLY' or v.get('packet_sha256')!=entry['packet_sha256'] or v.get('recipe_sha256')!=digest(encoded(RECIPE)) or v.get('symbol')!=packet['symbol'] or v.get('window')!=packet['window']:raise ValueError('Evidence does not admit exact packet/recipe/scope')
  verify_pins(root,v['input_pins'])
 if not admission.get('qualifications'):raise ValueError('Explicit conditional evidence qualifications required')

def _job(item):
 key,packet=item
 try:
  result=run_packet(packet);return key,dict(state='COMPLETE',result=result,metrics=metrics(result))
 except Exception as exc:return key,dict(state='ERROR',error=type(exc).__name__+': '+str(exc),symbol=packet['symbol'])

def load_cache(path,key):
 v=json.loads(gzip.decompress(path.read_bytes()))
 if v['task_id']!=key or v['payload_sha256']!=digest(encoded(v['payload'])):raise ValueError('Corrupt result cache')
 return v['payload']

def task_key(entry,plan):return digest(encoded(dict(packet_sha256=entry['packet_sha256'],admission=entry['admission'],recipe=plan['recipe'],code_pins=plan['code_pins'],scope=plan['scope'])))

def run_plan(root,plan_path,output,*,workers=1):
 root=Path(root).resolve();plan_path=Path(plan_path).resolve();output=Path(output).resolve()
 if not output.is_relative_to(root):raise ValueError('Output must remain inside project')
 if type(workers) is not int or not 1<=workers<=4:raise ValueError('Workers must be1..4')
 plan=json.loads(plan_path.read_text())
 if plan.get('schema')!='LEAN_UNIVERSE_PLAN_V1' or plan.get('recipe')!=RECIPE:raise ValueError('Exact registered recipe required; no parameter grid')
 if plan['code_pins']!=code_pins(root):raise ValueError('Runner dependencies changed; freeze a new plan/trial')
 verify_pins(root,plan['input_pins'])
 if not plan.get('trial_id') or not plan['entries']:raise ValueError('Registered trial and universe required')
 symbols=[e['symbol'] for e in plan['entries']]
 if len(symbols)!=len(set(symbols)) or symbols!=sorted(symbols):raise ValueError('Unique sorted universe required')
 output.mkdir(parents=True,exist_ok=True)
 with (output/'run.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  identity=digest(encoded(plan));registration=dict(trial_id=plan['trial_id'],plan_sha256=identity,recipe_sha256=digest(encoded(RECIPE)),python_version=sys.version,mode=RECIPE['account_mode'],live_orders_admitted=False)
  registry=root/'data/research_trials'/digest(plan['trial_id'].encode())
  immutable_write(registry/'registration.json',encoded(registration));immutable_write(registry/'plan.json',encoded(plan));immutable_write(output/'plan.json',encoded(plan))
  cached=output/'tasks';cached.mkdir(exist_ok=True);records=[];jobs=[];hits=0
  for e in plan['entries']:
   if e['state']!='ADMITTED':
    if e['state'] not in ('REVIEW','BLOCKED') or not e.get('reasons'):raise ValueError('Explicit exclusions required')
    records.append(dict(symbol=e['symbol'],state=e['state'],reasons=e['reasons'],metrics=[]));continue
   key=task_key(e,plan)
   try:
    packet_path=safe(root,e['packet_path'])
    if sha(packet_path)!=e['packet_sha256']:raise ValueError('Normalized packet changed')
    packet=json.loads(packet_path.read_text())
    if packet['symbol']!=e['symbol']:raise ValueError('Symbol mismatch')
    verify_admission(root,e,packet)
    p=cached/(key+'.json.gz')
    if p.exists():payload=load_cache(p,key);hits+=1;records.append(dict(symbol=e['symbol'],task_id=key,**payload))
    else:jobs.append((key,packet))
   except Exception as exc:records.append(dict(symbol=e['symbol'],state='ERROR',reasons=[type(exc).__name__+': '+str(exc)],metrics=[]))
  def retain(item):
   key,payload=item;envelope=dict(task_id=key,payload_sha256=digest(encoded(payload)),payload=payload)
   # Failed workers remain visible and retryable; never cache a failed run as success.
   if payload['state']=='COMPLETE':immutable_write(cached/(key+'.json.gz'),gzip.compress(encoded(envelope),mtime=0))
   records.append(dict(symbol=payload.get('symbol',payload.get('result',{}).get('symbol')),task_id=key,**payload))
  if workers==1:
   for job in jobs:retain(_job(job))
  else:
   with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork' if 'fork' in multiprocessing.get_all_start_methods() else 'spawn')) as pool:
    for result in pool.map(_job,jobs):retain(result)
  records.sort(key=lambda x:x['symbol']);rows=[row for r in records for row in r.get('metrics',[])];counts=dict(sorted(Counter(r['state'] for r in records).items()))
  # Details are compressed shards; front ends consume compact per-symbol summaries.
  compact=[{k:v for k,v in r.items() if k!='result'} for r in records]
  outcome=dict(schema='LEAN_UNIVERSE_RESULT_V1',trial_id=plan['trial_id'],plan_sha256=identity,scope=plan['scope'],account_mode=RECIPE['account_mode'],stock_count=len(records),states=counts,path_metric_rows=len(rows),stocks=compact,statistical_edge_established=False,pristine_OOS=False,survivorship_bias=plan['survivorship_bias'],live_orders_admitted=False)
  if not counts.get('ERROR'):
   immutable_write(output/'results.json',encoded(outcome))
  else:
   attempt=digest(encoded(outcome));immutable_write(output/'attempts'/(attempt+'.json'),encoded(outcome))
  if rows:
   import io
   buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=sorted(rows[0]));w.writeheader();w.writerows(rows)
   if not counts.get('ERROR'):immutable_write(output/'metrics.csv',buf.getvalue().encode())
  status=dict(state='COMPLETE_WITH_EXCLUSIONS' if not counts.get('ERROR') else 'ATTEMPT_HAS_ERRORS',states=counts,workers=workers,cache_hits=hits,tasks_computed=len(jobs),result_sha256=digest(encoded(outcome)),scoped_universe=len(records))
  immutable_write(output/'attempts'/(digest(encoded(status))+'.json'),encoded(status))
  return outcome,status
