import csv,io,json,unittest
from pathlib import Path
import test_background_jobs as fixtures
import test_intraday_service as intraday_fixtures
from backtests.job_service import JobQueue
from backtests.results_reader import ResultsReader,csv_bytes

class ResultsTests(unittest.TestCase):
 def delivery(self):
  root,q,p,c=fixtures.JobTests.fixture(self);j=q.submit(c,dataset_profile=p);q.work(once=True);return root,q,j,ResultsReader(q)
 def test_pagination_and_metrics_match_backend(self):
  root,q,j,r=self.delivery();t=r.table(j['id'],limit=1);self.assertEqual(t['total'],2);self.assertEqual(t['summary']['stocks'],2);self.assertEqual(t['rows'][0],q.results(j['id'])[0]);second=r.table(j['id'],limit=1,offset=1);self.assertNotEqual(second['rows'][0]['symbol'],t['rows'][0]['symbol']);self.assertEqual(r.table(j['id'],search='stock000')['total'],1)
 def test_trade_normalization_and_closed_pnl_reconcile(self):
  root,q,j,r=self.delivery();t=r.table(j['id']);d=r.detail(j['id'],'STOCK000',t['path']);self.assertEqual(len(d['curve']),d['total_trades']);self.assertEqual(d['curve'][-1]['pnl'],d['row']['closed_net_pnl']);self.assertEqual(d['curve_kind'],'CUMULATIVE_CLOSED_TRADE_NET_PNL_NOT_PORTFOLIO_EQUITY');self.assertTrue(d['warnings']);self.assertEqual(d['trades'][0]['direction'],'LONG');self.assertTrue(d['trades'][0]['entry_costs'])
 def test_cache_rechecks_artifact_mutation(self):
  root,q,j,r=self.delivery();r.table(j['id']);path=Path(q.get(j['id'])['result_path'])/'stocks/STOCK000.json.gz';path.write_bytes(b'corrupt')
  with self.assertRaises(ValueError):r.table(j['id'])
 def test_bounds_path_and_symbol_are_validated(self):
  root,q,j,r=self.delivery()
  for args in [dict(limit=9999),dict(offset=-1),dict(min_pf='NaN'),dict(path='../../'),dict(state='bogus')]:
   with self.assertRaises(ValueError):r.table(j['id'],**args)
  with self.assertRaises(ValueError):r.detail(j['id'],'../../','CENTRAL_STOP_FIRST_NATIVE')
 def test_export_uses_same_filters_and_formula_guard(self):
  root,q,j,r=self.delivery();rows=list(csv.DictReader(io.StringIO(r.export(j['id'],search='stock000').decode('utf-8-sig'))));self.assertEqual(len(rows),1);self.assertEqual(rows[0]['symbol'],'STOCK000');self.assertTrue(rows[0]['data_flags'])
  data=list(csv.DictReader(io.StringIO(csv_bytes([dict(symbol='=1+1',closed_net_pnl='-12.30')]).decode('utf-8-sig'))));self.assertEqual(data[0]['symbol'],"'=1+1");self.assertEqual(data[0]['closed_net_pnl'],'-12.30')
 def test_shared_trade_scope_is_not_portfolio_equity(self):
  root,q,p,c=fixtures.JobTests.fixture(self);c['mode']='SHARED';j=q.submit(c,dataset_profile=p);q.work(once=True);r=ResultsReader(q);table=r.table(j['id']);d=r.detail(j['id'],'STOCK000',table['path']);self.assertEqual(d['account_scope'],'ONE_SHARED_CASH_ACCOUNT');self.assertEqual(d['total_trades'],d['row']['closed_trades'])
 def test_intraday_detail_and_comparison(self):
  root,service=intraday_fixtures.IntradayServiceTests.fixture(self);q=JobQueue(root/'queue',root);c=dict(start='2026-12-01',end='2026-12-02',books=['LONG_ONLY'],branches=['STOP_FIRST']);j=q.submit(c,engine='intraday',dataset_profile=service.version/'5minute_profile.json',execution_profile=service.raw_profile);q.work(once=True);r=ResultsReader(q);d=r.detail(j['id'],'ALPHA','LONG_ONLY_STOP_FIRST');self.assertEqual(d['total_trades'],1);self.assertEqual(d['curve'][-1]['pnl'],d['row']['closed_net_pnl']);self.assertEqual(d['trades'][0]['entry_quantity'],d['trades'][0]['exit_quantity']);self.assertTrue(r.compare(j['id'],j['id'],'ALPHA')['like_for_like'])
 def test_pending_jobs_have_no_result_projection(self):
  root,q,p,c=fixtures.JobTests.fixture(self);j=q.submit(c,dataset_profile=p)
  with self.assertRaises(ValueError):ResultsReader(q).table(j['id'])
