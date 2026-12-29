from pathlib import Path
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import gzip,json,os,signal,subprocess,sys,tempfile,time,unittest
from test_universe_runner import packet_fixture
from backtests.backtest_service import BacktestService,gzip_write,sha
from backtests.job_service import JobQueue,ROOT
from backtests.job_runtime import verified_checkpoints,IntegrityBlocked,compute_task,checkpoint,assemble
from backtests.job_store import JobStore,digest

class JobTests(unittest.TestCase):
 def fixture(self,count=2):
  temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);root=Path(temp.name);ep=packet_fixture(root);entries={}
  for i in range(count):
   s=f'STOCK{i:03d}';p=dict(symbol=s,status='RESEARCH',flags=['FIXTURE_ONLY_REVIEW'],episodes=[ep|dict(episode_id=s,events=[],low_variants={'NATIVE':{}})])
   path=root/(s+'.json.gz');gzip_write(path,p);entries[s]=dict(path=path.name,sha256=sha(path))
  path=root/'profile.json';path.write_text(json.dumps(dict(schema='VERSIONED_BACKTEST_DATASET_V1',dataset_id='FIXTURE',scope='SYNTHETIC_ONLY',observed_start='2019-01-01',observed_end='2019-03-11',symbols=entries)))
  queue=JobQueue(root/'queue',root);config=dict(start='2019-01-01',end='2019-03-11',costs=['CENTRAL'],branches=['STOP_FIRST'])
  return root,queue,path,config
 def test_independent_background_parity_and_duplicate_submit(self):
  root,q,profile,cfg=self.fixture();job=q.submit(cfg,dataset_profile=profile,workers=2);other=q.submit(cfg,dataset_profile=profile,workers=1);self.assertTrue(other['deduplicated']);self.assertEqual(job['id'],other['id']);q.work(once=True);result=q.get(job['id']);self.assertEqual(result['state'],'COMPLETE_WITH_FLAGS',result.get('error'));self.assertEqual(result['completed_tasks'],2);self.assertTrue(result['publication_complete'])
  sync=BacktestService(root,run_root=root/'sync',dataset_profile=profile);r=sync.execute(cfg,workers=1);self.assertEqual(r['run_id'],result['run_id']);self.assertEqual(sync.stock_rows(r['run_id']),q.results(job['id']));self.assertEqual(len(verified_checkpoints(q.store,job['id'])),2)
 def test_shared_portfolio_is_one_atomic_task_and_matches(self):
  root,q,profile,cfg=self.fixture();cfg['mode']='SHARED';job=q.submit(cfg,dataset_profile=profile);self.assertEqual(job['progress_unit'],'PORTFOLIO');self.assertEqual(job['total_tasks'],1);q.work(once=True);r=q.get(job['id']);self.assertEqual(r['state'],'COMPLETE_WITH_FLAGS',r.get('error'));sync=BacktestService(root,run_root=root/'sync',dataset_profile=profile);s=sync.execute(cfg,workers=1);self.assertEqual(q.results(job['id']),sync.stock_rows(s['run_id']))
 def test_cancel_queued_and_resume_keeps_identity(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);r=q.cancel(j['id']);self.assertEqual(r['state'],'CANCELLED');self.assertEqual(q.resume(j['id'])['state'],'QUEUED');q.work(once=True);self.assertTrue(q.get(j['id'])['publication_complete']);self.assertEqual(q.cancel(j['id'])['state'],'COMPLETE_WITH_FLAGS')
 def test_tampered_source_blocks_and_does_not_publish(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);(root/'STOCK000.json.gz').write_bytes(b'bad');q.work(once=True);r=q.get(j['id']);self.assertEqual(r['state'],'BLOCKED',r.get('error'));self.assertFalse(r['publication_complete']);self.assertEqual(r['completed_tasks'],0)
 def test_checkpoint_corruption_blocks_resume(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);claim=q.store.claim();payload=q.store.payload(j['id']);stage=q.store.folder(j['id'])/'attempts/0001/staging/STOCK000';r=compute_task(payload,'STOCK000',stage);target=checkpoint(q.store,j['id'],claim['owner'],'STOCK000',stage,r['files']);q.store.finish(j['id'],claim['owner'],'CANCELLED');(target/'stocks/STOCK000.json.gz').write_bytes(b'bad');r=q.resume(j['id']);self.assertEqual(r['state'],'BLOCKED');self.assertFalse(r['publication_complete'])
 def test_recovered_verified_checkpoint_not_recomputed(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);claim=q.store.claim();payload=q.store.payload(j['id']);stage=q.store.folder(j['id'])/'attempts/0001/staging/STOCK000';r=compute_task(payload,'STOCK000',stage);checkpoint(q.store,j['id'],claim['owner'],'STOCK000',stage,r['files']);before=q.get(j['id'])['tasks'][0]['receipt_sha'];q.store.finish(j['id'],claim['owner'],'INTERRUPTED');q.work(once=True);after=q.get(j['id']);self.assertTrue(after['publication_complete'],after.get('error'));self.assertEqual(after['tasks'][0]['receipt_sha'],before);self.assertEqual(after['tasks'][0]['attempt'],0);self.assertEqual(after['attempt'],2)
 def test_stale_owner_cannot_commit(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);a=q.store.claim();q.store.finish(j['id'],a['owner'],'INTERRUPTED');q.resume(j['id']);b=q.store.claim();self.assertNotEqual(a['owner'],b['owner'])
  with q.store.transaction() as conn:
   with self.assertRaises(RuntimeError):q.store.fence(conn,j['id'],a['owner'])
 def test_simultaneous_submits_are_one_job(self):
  root,q,p,c=self.fixture()
  with ThreadPoolExecutor(4) as pool:jobs=list(pool.map(lambda _:q.submit(c,dataset_profile=p),range(4)))
  self.assertEqual(len({j['id'] for j in jobs}),1);self.assertEqual(len(q.list()),1)
 def test_job_request_tamper_and_outside_profile_reject(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);(q.store.folder(j['id'])/'request.json').write_text('{}');q.work(once=True);self.assertEqual(q.get(j['id'])['state'],'BLOCKED')
  with self.assertRaises(ValueError):q.submit(c,dataset_profile='/etc/passwd')
  with self.assertRaises(ValueError):q.get('../../etc/passwd')
 def test_results_unavailable_before_publication(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p)
  with self.assertRaises(ValueError):q.results(j['id'])
 def test_intraday_background_numeric_parity_and_flags(self):
  import test_intraday_service as fixtures
  root,s=fixtures.IntradayServiceTests.fixture(self);q=JobQueue(root/'queue',root);c=dict(start='2026-12-01',end='2026-12-02',books=['LONG_ONLY'],branches=['STOP_FIRST']);j=q.submit(c,engine='intraday',dataset_profile=s.version/'5minute_profile.json',execution_profile=s.raw_profile);q.work(once=True);r=q.get(j['id']);self.assertEqual(r['state'],'COMPLETE_WITH_FLAGS',r.get('error'));baseline=s.execute(c,workers=1);self.assertEqual(q.results(j['id']),s.stock_rows(baseline['run_id']));self.assertEqual(r['run_id'],baseline['run_id'])
 def test_cancel_fences_uncommitted_completed_work(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);claim=q.store.claim();payload=q.store.payload(j['id']);stage=q.store.folder(j['id'])/'stage';r=compute_task(payload,'STOCK000',stage);q.cancel(j['id'])
  with self.assertRaises(RuntimeError):checkpoint(q.store,j['id'],claim['owner'],'STOCK000',stage,r['files'])
  self.assertEqual(q.get(j['id'])['completed_tasks'],0)
 def test_interrupted_publication_adopts_existing_verified_result(self):
  root,q,p,c=self.fixture();j=q.submit(c,dataset_profile=p);claim=q.store.claim();payload=q.store.payload(j['id'])
  for t in j['tasks']:
   stage=q.store.folder(j['id'])/'staging'/t['symbol'];r=compute_task(payload,t['symbol'],stage);checkpoint(q.store,j['id'],claim['owner'],t['symbol'],stage,r['files'])
  r,target,_=assemble(q.store,j['id'],claim['owner'],payload);before=sha(target/'stock_results.json');q.store.finish(j['id'],claim['owner'],'INTERRUPTED');q.work(once=True);result=q.get(j['id']);self.assertTrue(result['publication_complete'],result.get('error'));self.assertEqual(sha(target/'stock_results.json'),before);self.assertTrue(next(e for e in result['events'] if e['type']=='PUBLISHED')['detail']['adopted_after_interruption'])
 def test_single_background_coordinator_and_clean_stop(self):
  root,q,p,c=self.fixture();first=q.start()
  def cleanup():
   q.stop()
   for _ in range(50):
    if not q.worker_status()['running']:break
    time.sleep(.05)
  self.addCleanup(cleanup);second=q.start();self.assertEqual(first['pid'],second['pid']);self.assertTrue(second['already_running']);cleanup();self.assertFalse(q.worker_status()['running'])
 def test_exclusions_remain_flagged_and_are_not_processing_failures(self):
  root,q,p,c=self.fixture();packet=dict(symbol='TRUST',status='UNSUPPORTED_ASSET_SCOPE',flags=['TRUST_REVIEW'],episodes=[]);gzip_write(root/'TRUST.json.gz',packet);profile=json.loads(p.read_text());profile['symbols']['TRUST']=dict(path='TRUST.json.gz',sha256=sha(root/'TRUST.json.gz'));p.write_text(json.dumps(profile));j=q.submit(c,dataset_profile=p);q.work(once=True);r=q.get(j['id']);self.assertEqual(r['state'],'COMPLETE_WITH_FLAGS');self.assertEqual(r['backend_state'],'COMPLETE_WITH_EXCLUSIONS');trust=next(x for x in q.results(j['id']) if x['symbol']=='TRUST');self.assertEqual(trust['data_flags'],['TRUST_REVIEW']);self.assertEqual(trust['status'],'UNSUPPORTED_ASSET_SCOPE')
