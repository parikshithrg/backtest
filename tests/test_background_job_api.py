import unittest
import test_site_service as site_tests
from backtests.job_store import check_id

class StubQueue:
 def __init__(self):self.starts=0;self.state='QUEUED';self.id='a'*64
 def start(self):self.starts+=1;return dict(running=True)
 def worker_status(self):return dict(running=True)
 def submit(self,config,**kwargs):return self.get(self.id)
 def get(self,j):check_id(j);return dict(id=j,state=self.state,tasks=[],events=[],attempts=[],warnings=['DATA_REVIEW'],completed_tasks=0,total_tasks=1)
 def list(self):return [self.get(self.id)]
 def cancel(self,j):check_id(j);self.state='CANCELLED';return self.get(j)
 def resume(self,j,workers=None):check_id(j);return self.get(j)
 def results(self,j,**filters):check_id(j);return [dict(symbol='ALPHA',data_flags=['PRICE_BASIS_REVIEW'],unresolved_claim={'reason':'NO_FILL'})]

class JobAPITests(unittest.TestCase):
 handler=site_tests.SiteTests.handler
 def setUp(self):
  site_tests.SiteTests.setUp(self);self.queue=StubQueue();self.service._backtest_jobs=self.queue;self.headers={'X-Backtests-Token':self.service.token,'Origin':'http://127.0.0.1:8521'}
 def test_submit_is_accepted_and_starts_background_coordinator(self):
  r=self.handler('/api/backtest-jobs','POST',dict(engine='intraday',config={}),self.headers);self.assertEqual(r['status'],202);self.assertEqual(self.queue.starts,1);self.assertEqual(r['payload']['job']['warnings'],['DATA_REVIEW'])
 def test_read_status_and_results_preserve_flags_and_bounds(self):
  r=self.handler('/api/backtest-jobs');self.assertEqual(r['status'],200);self.assertNotIn('tasks',r['payload']['jobs'][0]);self.assertEqual(self.handler('/api/backtest-jobs/'+self.queue.id)['status'],200)
  r=self.handler('/api/backtest-jobs/'+self.queue.id+'/results?limit=1');self.assertEqual(r['payload']['rows'][0]['data_flags'],['PRICE_BASIS_REVIEW']);self.assertIsNotNone(r['payload']['rows'][0]['unresolved_claim'])
  self.assertEqual(self.handler('/api/backtest-jobs/'+self.queue.id+'/results?limit=9999')['status'],400)
 def test_write_routes_keep_token_origin_and_payload_guards(self):
  self.assertEqual(self.handler('/api/backtest-jobs','POST',{})['status'],403)
  self.assertEqual(self.handler('/api/backtest-jobs','POST',{},dict(self.headers,Origin='https://bad.example'))['status'],403)
  self.assertEqual(self.handler('/api/backtest-jobs','POST',{'command':'rm -rf'},self.headers)['status'],400)
  self.assertEqual(self.handler('/api/backtest-jobs/'+self.queue.id+'/cancel','POST',{'oops':True},self.headers)['status'],400)
 def test_cancel_and_blocked_resume_do_not_start_worker(self):
  r=self.handler('/api/backtest-jobs/'+self.queue.id+'/cancel','POST',{},self.headers);self.assertEqual(r['payload']['state'],'CANCELLED');self.queue.state='BLOCKED'
  r=self.handler('/api/backtest-jobs/'+self.queue.id+'/resume','POST',{},self.headers);self.assertEqual(r['payload']['job']['state'],'BLOCKED');self.assertEqual(self.queue.starts,0)
