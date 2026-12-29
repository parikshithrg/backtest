from pathlib import Path
from datetime import date,timedelta
import tempfile,json,gzip,unittest
from backtests.refresh_publish import publish_refresh,immutable,sha,build_refreshed_rows
class RefreshPublicationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);records=[]
  for i in range(65):
   d=(date(2026,1,1)+timedelta(days=i)).isoformat();records.append((d,'a'*64,dict(open='10',high='11',low='9',close='10',volume='100000',price_basis='exchange_reported_unadjusted')))
  self.records=records;p=build_refreshed_rows('ALPHA',records,through=records[-1][0]);immutable(self.root/'packet.gz',p,True)
  rows=[dict(session=d,close='100',all_version_closes_agree=True,source_refs=[]) for d,_,_ in records];immutable(self.root/'benchmark.json',dict(rows=rows));immutable(self.root/'benchmark_profile.json',dict(candidate_path='benchmark.json',candidate_sha256=sha(self.root/'benchmark.json'),distinct_dates=65))
  self.base=dict(schema='VERSIONED_BACKTEST_DATASET_V1',dataset_id='BASE',observed_start=records[0][0],observed_end=records[-1][0],benchmark_profile='benchmark_profile.json',symbols={'ALPHA':dict(path='packet.gz',sha256=sha(self.root/'packet.gz'),source_start=records[0][0],source_end=records[-1][0])});immutable(self.root/'base.json',self.base)
 def bundle(self):
  return dict(schema='BACKTEST_REFRESH_BUNDLE_V1',requested_through='2026-03-10',stock_rows=[dict(symbol='ALPHA',session='2026-03-10',source_sha256='b'*64,native_values=dict(open='10',high='11',low='9',close='10',volume='100000'))],actions=[],benchmark_rows=[],receipts=[dict(component='actions',status='SUCCESS')])
 def test_new_version_preserves_base_and_replay_is_identical(self):
  before=sha(self.root/'packet.gz');r=publish_refresh(self.root,'base.json',self.bundle());again=publish_refresh(self.root,'base.json',self.bundle());self.assertEqual(r['dataset_id'],again['dataset_id']);self.assertTrue(again['cached']);self.assertEqual(before,sha(self.root/'packet.gz'));self.assertEqual(r['profile']['observed_end'],'2026-03-10')
 def test_failure_does_not_advance_observation(self):
  b=self.bundle();b['stock_rows']=[];b['receipts']=[dict(component='prices',status='UNAVAILABLE')];r=publish_refresh(self.root,'base.json',b);self.assertFalse(r['summary']['has_changes']);self.assertEqual(r['profile']['observed_end'],self.base['observed_end'])
 def test_conflict_quarantines_and_benchmark_contamination_blocked(self):
  b=self.bundle();b['stock_rows'][0]['session']=self.records[30][0];b['stock_rows'][0]['native_values']['close']='10.5';b['benchmark_rows']=[dict(session=self.records[30][0],close='101',source_refs=[])];r=publish_refresh(self.root,'base.json',b);p=json.loads(gzip.decompress((self.root/r['profile']['symbols']['ALPHA']['path']).read_bytes()));self.assertEqual(p['invalid_or_conflicting_rows'],1);bp=json.loads((self.root/r['profile']['benchmark_profile']).read_text());self.assertIn(self.records[-1][0],bp['blocked_regime_dates'])
 def test_unknown_action_barrier_survives_next_refresh(self):
  b=self.bundle();b['receipts']=[];r=publish_refresh(self.root,'base.json',b);b2=self.bundle();b2['requested_through']='2026-03-11';b2['stock_rows'][0]['session']='2026-03-11';second=publish_refresh(self.root,r['profile_path'],b2);barriers=json.loads((self.root/second['profile']['incremental_barriers_path']).read_text());self.assertEqual(barriers['ALPHA'][0]['reason'],'UNKNOWN_ACTION_COVERAGE')
 def test_dependency_corruption_refused(self):
  r=publish_refresh(self.root,'base.json',self.bundle());(self.root/r['profile']['benchmark_profile']).write_text('{}')
  with self.assertRaises(ValueError):publish_refresh(self.root,'base.json',self.bundle())
 def test_invalid_latest_quote_does_not_advance_usable_date(self):
  b=self.bundle();b['stock_rows'][0]['native_values']['low']='99';r=publish_refresh(self.root,'base.json',b)
  e=r['profile']['symbols']['ALPHA'];self.assertEqual(e['freshness']['latest_observed'],'2026-03-10');self.assertEqual(e['source_usable_end'],self.base['observed_end']);self.assertEqual(e['freshness']['latest_usable'],self.base['observed_end'])
 def test_backwards_refresh_refused(self):
  b=self.bundle();b['requested_through']='2025-12-31'
  with self.assertRaises(ValueError):publish_refresh(self.root,'base.json',b)
