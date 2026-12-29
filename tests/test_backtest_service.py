from pathlib import Path
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import gzip,json,tempfile,unittest
from test_universe_runner import packet_fixture
from backtests.backtest_service import BacktestService,sha,gzip_write

class BacktestServiceTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
  packet=packet_fixture(self.root);entries={}
  for symbol in ['ALPHA','BETA']:
   p=dict(symbol=symbol,status='RESEARCH',flags=['FIXTURE_ONLY'],source_start='2019-01-01',source_end=packet['window'][-1],episodes=[packet|dict(episode_id=symbol,events=[],low_variants={'NATIVE':{}})])
   path=self.root/(symbol+'.json.gz');gzip_write(path,p);entries[symbol]=dict(path=path.name,sha256=sha(path))
  p=dict(symbol='TRUST',status='UNSUPPORTED_ASSET_SCOPE',flags=['OUTSIDE_SCOPE'],episodes=[]);path=self.root/'TRUST.json.gz';gzip_write(path,p);entries['TRUST']=dict(path=path.name,sha256=sha(path))
  profile=dict(schema='VERSIONED_BACKTEST_DATASET_V1',dataset_id='SYNTHETIC_SERVICE_FIXTURE',scope='SYNTHETIC',observed_start='2019-01-01',observed_end='2019-03-11',symbols=entries)
  self.profile=self.root/'profile.json';self.profile.write_text(json.dumps(profile));self.service=BacktestService(self.root,dataset_profile=self.profile)
  self.config=dict(symbols=['ALPHA'],start='2019-01-01',end='2019-03-11',costs=['CENTRAL'],branches=['STOP_FIRST'])
 def test_one_interface_runs_independent_and_shared(self):
  a=self.service.execute(self.config,workers=1);b=self.service.execute(self.config|dict(mode='SHARED'),workers=1)
  self.assertEqual(a['status'],'COMPLETE');self.assertEqual(b['status'],'COMPLETE')
  x=self.service.stock_rows(a['run_id'])[0];y=self.service.stock_rows(b['run_id'])[0]
  self.assertEqual(x['closed_trades'],y['closed_trades']);self.assertEqual(x['closed_net_pnl'],y['closed_net_pnl']);self.assertEqual(x['individual_stock_profit_factor'],y['individual_stock_profit_factor'])
 def test_semantic_cache_workers_and_record_listing(self):
  a=self.service.execute(self.config,workers=1);b=self.service.execute(self.config|dict(symbols=['alpha']),workers=4)
  self.assertEqual(a['run_id'],b['run_id']);self.assertTrue(b['cached']);self.assertEqual(len(self.service.list_runs()),1)
 def test_version_change_produces_new_identity_old_results_readable(self):
  a=self.service.execute(self.config,workers=1);profile=json.loads(self.profile.read_text());profile['dataset_id']='NEW_SNAPSHOT';self.profile.write_text(json.dumps(profile))
  fresh=BacktestService(self.root,dataset_profile=self.profile);b=fresh.execute(self.config,workers=1)
  self.assertNotEqual(a['run_id'],b['run_id']);self.assertEqual(fresh.get_run(a['run_id'])['status'],'COMPLETE')
 def test_output_corruption_not_returned_as_cached_success(self):
  a=self.service.execute(self.config,workers=1);folder=self.service._directory(a['run_id']);(folder/'stock_results.json').write_text('[]')
  with self.assertRaises(ValueError):self.service.execute(self.config,workers=1)
 def test_changed_source_refused_and_unknown_symbol_not_silently_skipped(self):
  (self.root/'ALPHA.json.gz').write_bytes(b'bad')
  with self.assertRaises(ValueError):self.service.execute(self.config,workers=1)
  with self.assertRaises(ValueError):self.service.validate(self.config|dict(symbols=['MISSING']))
 def test_explicit_exclusions_and_no_overlap_pf_not_invented(self):
  a=self.service.execute(self.config|dict(symbols=['ALPHA','TRUST']),workers=2);rows=self.service.stock_rows(a['run_id']);excluded=next(r for r in rows if r['symbol']=='TRUST')
  self.assertEqual(a['status'],'COMPLETE_WITH_EXCLUSIONS');self.assertEqual(excluded['individual_stock_profit_factor'],'');self.assertEqual(excluded['pf_state'],'UNAVAILABLE')
  b=self.service.execute(self.config|dict(start='2018-01-01',end='2018-02-01'),workers=1);self.assertEqual(self.service.stock_rows(b['run_id'])[0]['status'],'NO_DATA_IN_WINDOW')
 def test_result_filters_and_validation(self):
  a=self.service.execute(self.config,workers=1);self.assertEqual(self.service.stock_rows(a['run_id'],min_trades=20),[])
  self.assertEqual(len(self.service.stock_rows(a['run_id'],sort_by='individual_stock_profit_factor',descending=True)),1)
  for args in [dict(min_pf='NaN'),dict(sort_by='missing'),dict(min_trades=True)]:
   with self.assertRaises(ValueError):self.service.stock_rows(a['run_id'],**args)
 def test_tick_incompatible_parameters_report_error_not_fake_zero_pf(self):
  result=self.service.execute(self.config|dict(stop_fraction='0.000001'),workers=1)
  self.assertEqual(result['status'],'PARTIAL');row=self.service.stock_rows(result['run_id'])[0]
  self.assertEqual(row['status'],'ERROR');self.assertEqual(row['pf_state'],'UNAVAILABLE');self.assertIn('Tick-valid',row['error'])
 def test_bad_identity_rejected_not_relabelled(self):
  p=self.root/'ALPHA.json.gz';v=json.loads(gzip.decompress(p.read_bytes()));v['symbol']='BETA';gzip_write(p,v);profile=json.loads(self.profile.read_text());profile['symbols']['ALPHA']['sha256']=sha(p);self.profile.write_text(json.dumps(profile));service=BacktestService(self.root,dataset_profile=self.profile)
  with self.assertRaises(ValueError):service.execute(self.config,workers=1)
if __name__=='__main__':unittest.main()
