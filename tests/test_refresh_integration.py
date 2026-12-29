from pathlib import Path
from datetime import date,timedelta
from copy import deepcopy
import io,json,gzip,zipfile,tempfile,unittest
from backtests.refresh_publish import build_refreshed_rows,immutable,sha
from backtests.refresh_sources import parse_prices,parse_benchmark
from backtests.bulk_action_evidence import parse_api_rows,group_events
from backtests.data_refresh_service import DataRefreshService
from backtests.backtest_service import BacktestService
from backtests.versioned_benchmark import load_benchmark
from backtests.backtest_contract import normalize_spec,spec_hash

class RefreshIntegrationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);records=[]
  for i in range(65):
   day=(date(2026,9,27)+timedelta(days=i)).isoformat();records.append((day,'a'*64,dict(open='10',high='11',low='9',close='10',volume='100000',price_basis='exchange_reported_unadjusted')))
  packet=build_refreshed_rows('ALPHA',records,through='2026-11-30');immutable(self.root/'packet.gz',packet,True)
  candidate=dict(schema='SOURCE_BOUND_NIFTY50_CLOSE_CANDIDATES_V1',rows=[dict(session=d,close='100',all_version_closes_agree=True,source_refs=[]) for d,_,_ in records]);immutable(self.root/'benchmark.json',candidate)
  immutable(self.root/'benchmark_profile.json',dict(candidate_path='benchmark.json',candidate_sha256=sha(self.root/'benchmark.json'),distinct_dates=65,observed_from=records[0][0],observed_to='2026-11-30',price_basis='OFFICIAL_PRICE_INDEX_NOT_TOTAL_RETURN'))
  self.profile=self.root/'config/backtests/datasets/frozen_available_v3.json';immutable(self.profile,dict(schema='VERSIONED_BACKTEST_DATASET_V1',dataset_id='TEST_BASE',scope='SYNTHETIC',observed_start=records[0][0],observed_end='2026-11-30',benchmark_profile='benchmark_profile.json',symbols={'ALPHA':dict(path='packet.gz',sha256=sha(self.root/'packet.gz'),source_start=records[0][0],source_end='2026-11-30')}))
  immutable(self.root/'outputs/universe-readiness-20261215/snapshot/stocks.json',[dict(metadata=dict(symbol='ALPHA',isin='X',series='EQ'))]);self.service=DataRefreshService(self.root)
 def bundle(self):
  through='2026-12-01';receipts=[]
  def receipt(component,body):
   path=self.root/(component+'.raw');path.write_bytes(body);h=sha(path);receipts.append(dict(component=component,start=through,end=through,status='SUCCESS',source_path=str(path),capture=dict(sha256=h)));return h
  z=io.BytesIO()
  with zipfile.ZipFile(z,'w') as f:f.writestr('quotes.csv','TckrSymb,TradDt,OpnPric,HghPric,LwPric,ClsPric,TtlTradgVol,ISIN,SctySrs\nALPHA,2026-12-01,10,11,9,10,100000,X,EQ\n')
  body=z.getvalue();h=receipt('prices',body);stock=parse_prices(body,h,[dict(symbol='ALPHA',isin='X')],through)
  body=json.dumps([dict(symbol='ALPHA',exDate=through,recDate=through,series='EQ',isin='X',subject='Dividend Rs 1 per share')]).encode();h=receipt('actions',body);actions=group_events(parse_api_rows(json.loads(body),h,{'ALPHA'},start=through,end=through)['accepted'])
  body=json.dumps(dict(data=[dict(EOD_INDEX_NAME='NIFTY 50',EOD_TIMESTAMP='01-DEC-2026',EOD_CLOSE_INDEX_VAL=101)])).encode();h=receipt('benchmark',body);benchmark=parse_benchmark(body,h,through,through)
  return dict(schema='BACKTEST_REFRESH_BUNDLE_V1',requested_through=through,stock_rows=stock,actions=actions,benchmark_rows=benchmark,receipts=receipts)
 def test_refresh_activates_new_dates_benchmark_and_old_run_readable(self):
  old=BacktestService(self.root).execute(dict(symbols=['ALPHA'],costs=['CENTRAL'],branches=['STOP_FIRST']),workers=1)
  r=self.service.refresh('2026-12-01',bundle=self.bundle());self.assertTrue(r['activated']);self.assertEqual(r['status'],'PUBLISHED')
  backend=BacktestService(self.root);v=backend.validate(dict(symbols=['ALPHA'],end='2026-12-01'));self.assertEqual(v['spec']['end'],'2026-12-01')
  self.assertEqual(load_benchmark(self.root,backend._benchmark_path())['summary']['source_through'],'2026-12-01')
  new=backend.execute(dict(symbols=['ALPHA'],costs=['CENTRAL'],branches=['STOP_FIRST']),workers=1);self.assertNotEqual(old['run_id'],new['run_id']);self.assertEqual(backend.get_run(old['run_id'])['status'],'COMPLETE');self.assertEqual(len(self.service.attempts()),1)
 def test_no_new_data_failure_never_activates_or_advances(self):
  b=dict(schema='BACKTEST_REFRESH_BUNDLE_V1',requested_through='2026-12-01',stock_rows=[],actions=[],benchmark_rows=[],receipts=[dict(component='prices',status='UNAVAILABLE',error='HTTP403')])
  r=self.service.refresh('2026-12-01',bundle=b);self.assertEqual(r['status'],'NO_CHANGE_WITH_ERRORS');self.assertFalse(r['activated']);self.assertEqual(BacktestService(self.root).profile['observed_end'],'2026-11-30')
 def test_modified_parsed_rows_refused_before_publication(self):
  b=self.bundle();b['stock_rows'][0]['native_values']['close']='10.5'
  with self.assertRaises(ValueError):self.service.refresh('2026-12-01',bundle=b)
  self.assertEqual(self.service.attempts()[0]['status'],'FAILED');self.assertFalse((self.root/'data/backtest_refresh/active.json').exists())
 def test_bundle_replay_idempotent_keeps_dates_unique(self):
  b=self.bundle();a=self.service.refresh('2026-12-01',bundle=b);again=self.service.refresh('2026-12-01',base_profile=self.profile,bundle=b)
  self.assertTrue(again['cached_publication']);self.assertEqual(a['dataset_id'],again['dataset_id']);self.assertEqual(len(self.service.versions()),2)
  p=json.loads((self.root/a['profile_path']).read_text());packet=json.loads(gzip.decompress((self.root/p['symbols']['ALPHA']['path']).read_bytes()));dates=[row['session'] for ep in packet['episodes'] for row in ep['rows']];self.assertEqual(len(dates),len(set(dates)))
 def test_versioned_contract_hash_accepts_bound_but_not_unbound_future(self):
  s=normalize_spec(dict(end='2026-12-24'),available_end='2026-12-24');self.assertEqual(spec_hash(s,available_end='2026-12-24'),spec_hash(s,available_end='2026-12-24'))
  with self.assertRaises(ValueError):normalize_spec(dict(end='2026-12-24'))
 def test_conflict_marker_blocks_regime_window(self):
  p=json.loads((self.root/'benchmark_profile.json').read_text());p['blocked_regime_dates']=['2026-11-30'];immutable(self.root/'blocked.json',p);b=load_benchmark(self.root,'blocked.json');self.assertEqual(b['by_session']['2026-11-30']['reason'],'CONFLICTED_BENCHMARK_WINDOW')
 def test_active_pointer_tampering_refused(self):
  self.service.refresh('2026-12-01',bundle=self.bundle());p=self.root/'data/backtest_refresh/active.json';v=json.loads(p.read_text());v['sha256']='0'*64;p.write_text(json.dumps(v))
  with self.assertRaises(ValueError):BacktestService(self.root)
