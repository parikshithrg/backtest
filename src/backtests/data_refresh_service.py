"""One-shot incremental refresh, verified publication and active version selection.

No scheduler or background queue. Publication is serialized; source collection
can run in bounded parallel threads. Network failures never advance freshness.
"""
from pathlib import Path
from datetime import datetime,timedelta,date
from zoneinfo import ZoneInfo
import fcntl,json,uuid,re
from .backtest_service import sha,encoded,digest,atomic_json,timestamp
from .backtest_contract import validate_workers
from .refresh_sources import collect,parse_prices,parse_benchmark,_universe
from .bulk_action_evidence import parse_api_rows,group_events
from .refresh_publish import publish_refresh

class DataRefreshService:
 def __init__(self,root=None):
  self.root=Path(root or Path(__file__).resolve().parents[2]).resolve();self.state=self.root/'data/backtest_refresh'
 def base_profile(self,explicit=None):
  if explicit is not None:
   p=(self.root/explicit).resolve()
  elif (self.state/'active.json').exists():
   r=json.loads((self.state/'active.json').read_text());p=(self.root/r['profile_path']).resolve()
   if sha(p)!=r['sha256']:raise ValueError('Active dataset profile changed')
  else:p=self.root/'config/backtests/datasets/frozen_available_v3.json'
  if not p.is_relative_to(self.root):raise ValueError('Dataset profile outside project')
  return p
 def versions(self):
  active=self.base_profile();paths=[self.root/'config/backtests/datasets/frozen_available_v3.json',*sorted((self.state/'datasets').glob('*/profile.json'))];rows=[]
  for p in paths:
   if p.exists():
    v=json.loads(p.read_text());rows.append(dict(dataset_id=v['dataset_id'],profile_path=str(p.relative_to(self.root)),sha256=sha(p),active=p==active,observed_end=v['observed_end'],requested_through=v.get('requested_through'),parent_version=v.get('parent_version'),changed=v.get('refresh_summary',{}).get('has_changes')))
  return rows
 def attempts(self):
  paths=[p for p in (self.state/'attempts').glob('*.json') if re.fullmatch(r'[0-9a-f]{32}\.json',p.name)];rows=[json.loads(p.read_text()) for p in paths];return sorted(rows,key=lambda r:r['started_at_utc'],reverse=True)
 def verify_bundle(self,base,bundle):
  if bundle.get('schema')!='BACKTEST_REFRESH_BUNDLE_V1':raise ValueError('Refresh bundle schema required')
  profile=json.loads(Path(base).read_text());expected={'prices':[],'actions':[],'benchmark':[]};universe=None
  for receipt in bundle['receipts']:
   capture=receipt.get('capture');source=receipt.get('source_path')
   if capture:
    p=Path(source).resolve()
    if not p.is_relative_to(self.root) or sha(p)!=capture['sha256']:raise ValueError('Refresh raw capture changed or outside project')
   if receipt['status'] not in ('SUCCESS','EMPTY_RESPONSE_NOT_COMPLETENESS_PROOF'):continue
   if not capture:raise ValueError('Successful source receipt missing capture')
   body=Path(source).read_bytes();h=capture['sha256'];kind=receipt['component'];start,end=receipt['start'],receipt['end']
   if kind=='prices':
    if universe is None:universe=_universe(self.root,profile)
    parsed=parse_prices(body,h,universe,start)
   elif kind=='benchmark':parsed=parse_benchmark(body,h,start,end)
   elif kind=='actions':parsed=group_events(parse_api_rows(json.loads(body),h,profile['symbols'],start=start,end=end)['accepted'])
   else:raise ValueError('Unsupported refresh component')
   expected[kind].extend(parsed)
  for kind,key in [('prices','stock_rows'),('actions','actions'),('benchmark','benchmark_rows')]:
   if sorted(encoded(r) for r in expected[kind])!=sorted(encoded(r) for r in bundle[key]):raise ValueError('Refresh parsed rows differ from retained native source: '+kind)
  return dict(state='PASS',captures_checked=sum(bool(r.get('capture')) for r in bundle['receipts']),rows_checked={k:len(v) for k,v in expected.items()})
 def refresh(self,through=None,*,workers=4,base_profile=None,bundle=None,activate=True):
  workers=validate_workers(workers)
  if type(activate) is not bool:raise ValueError('Boolean activation setting required')
  base=self.base_profile(base_profile);base_sha=sha(base)
  through=through or (datetime.now(ZoneInfo('Asia/Kolkata')).date()-timedelta(days=1)).isoformat()
  if date.fromisoformat(through).isoformat()!=through:raise ValueError('Canonical refresh-through date required')
  if through<json.loads(base.read_text())['observed_end']:raise ValueError('Refresh cannot move backwards')
  self.state.mkdir(parents=True,exist_ok=True);attempt_id=uuid.uuid4().hex;path=self.state/'attempts'/f'{attempt_id}.json'
  record=dict(attempt_id=attempt_id,status='RUNNING',started_at_utc=timestamp(),base_profile=str(base.relative_to(self.root)),base_sha256=base_sha,requested_through=through,workers=workers,activated=False)
  atomic_json(path,record)
  try:
   bundle=collect(self.root,base,through,workers) if bundle is None else bundle
   if bundle['requested_through']!=through:raise ValueError('Bundle cutoff differs from requested refresh')
   proof=self.verify_bundle(base,bundle);record['source_verification']=proof
   atomic_json(self.state/'attempts'/f'{attempt_id}.bundle.json',bundle)
   with (self.state/'publish.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    if sha(base)!=base_sha:raise ValueError('Base profile changed during collection')
    result=publish_refresh(self.root,base,bundle,self.state/'datasets');profile=result['profile'];p=(self.root/result['profile_path']).resolve();summary=result['summary']
    record.update(profile_path=result['profile_path'],dataset_id=result['dataset_id'],summary=summary,observed_end=profile['observed_end'],benchmark_observed_end=summary['benchmark_observed_through'],cached_publication=result['cached'],publication_created=not result['cached'],new_source_versions_published_this_attempt=0 if result['cached'] else summary['added_rows'])
    if activate and summary['has_changes']:
     current=self.base_profile()
     if current!=p and sha(current)!=base_sha:raise ValueError('Active dataset changed; new snapshot retained but refresh must be rebased before activation')
     atomic_json(self.state/'active.json',dict(profile_path=result['profile_path'],sha256=sha(p),dataset_id=profile['dataset_id'],activated_at_utc=timestamp()));record['activated']=True
   bad=summary['receipt_failures'];record['status']='PUBLISHED_WITH_WARNINGS' if summary['has_changes'] and bad else 'PUBLISHED' if summary['has_changes'] else 'NO_CHANGE_WITH_ERRORS' if bad else 'NO_CHANGE'
   record['finished_at_utc']=timestamp();atomic_json(path,record);return record
  except Exception as exc:
   record.update(status='FAILED',finished_at_utc=timestamp(),error=f'{type(exc).__name__}: {exc}');atomic_json(path,record);raise
