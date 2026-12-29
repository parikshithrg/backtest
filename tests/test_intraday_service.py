import csv,gzip,hashlib,json,tempfile,unittest
from pathlib import Path
from test_intraday_engine import candles
from backtests.intraday_service import IntradayService,ROOT

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v))
class IntradayServiceTests(unittest.TestCase):
 def fixture(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);root=Path(tmp.name);version=root/'version';stock=version/'stocks/ALPHA';stock.mkdir(parents=True)
  for f in ['config/intraday_cost_anchor_v1.json','config/intraday_policy_v1.json','scripts/backtest.py']+['src/backtests/'+n for n in ['intraday_service.py','intraday_engine.py','intraday_costs.py','kite_quality.py','kite_collection.py']]:
   p=root/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/f).read_bytes())
  rows=candles();file=stock/'5minute_usable.csv.gz'
  with gzip.open(file,'wt',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
  write(stock/'basis_differences.json',[])
  assessment=dict(member={'Series':'EQ'},known_collection_flags=[],global_flags=['FIXTURE_ONLY_NOT_MARKET_EVIDENCE'],source_tasks=[dict(id=1,interval='5minute',sha='a'*64)],artifact_sha256={p.name:sha(p) for p in [file,stock/'basis_differences.json']})
  write(stock/'assessment.json',assessment)
  profile=dict(schema='KITE_ANALYTICAL_DATASET_V1',dataset_id='SYNTHETIC',execution_ready=False,symbols={'ALPHA':dict(assessment='stocks/ALPHA/assessment.json',assessment_sha256=sha(stock/'assessment.json'),usable='stocks/ALPHA/5minute_usable.csv.gz')})
  write(version/'5minute_profile.json',profile);write(version/'manifest.json',{});write(version/'READY.json',dict(manifest_sha256=sha(version/'manifest.json'),profiles={'5minute':sha(version/'5minute_profile.json')}))
  raw=dict(episodes=[dict(rows=[dict(session='2026-12-01',native_values=dict(open='100',high='120.5',low='89.5'),source_sha256='b'*64)])],flags=['RAW_FIXTURE'])
  (root/'raw.json.gz').write_bytes(gzip.compress(json.dumps(raw).encode()));write(root/'raw_profile.json',dict(schema='VERSIONED_BACKTEST_DATASET_V1',price_basis='RAW_EXCHANGE_UNITS',symbols={'ALPHA':dict(path='raw.json.gz',sha256=sha(root/'raw.json.gz'))}))
  return root,IntradayService(root=root,dataset_profile=version/'5minute_profile.json',execution_profile=root/'raw_profile.json')
 def test_full_service_cache_and_result_tamper(self):
  root,s=self.fixture();config=dict(start='2026-12-01',end='2026-12-02',books=['LONG_ONLY'],branches=['STOP_FIRST']);r=s.execute(config,workers=1);self.assertEqual(r['status'],'COMPLETE_CONDITIONAL');rows=s.stock_rows(r['run_id']);self.assertEqual(rows[0]['closed_trades'],1);self.assertEqual(rows[0]['accounting_check'],'PASS');again=s.execute(config,workers=2);self.assertTrue(again['cached']);self.assertEqual(again['run_id'],r['run_id'])
  (s._folder(r['run_id'])/'stock_results.json').write_text('[]')
  with self.assertRaises(ValueError):s.get_run(r['run_id'])
 def test_strict_permission_does_not_waive_absent_evidence(self):
  root,s=self.fixture();r=s.execute(dict(start='2026-12-01',end='2026-12-02',eligibility_policy='STRICT_RECORDED'),workers=1);self.assertEqual(r['status'],'COMPLETE_NO_ADMITTED_SESSIONS');self.assertTrue(all(x['closed_trades']==0 for x in s.stock_rows(r['run_id'])))
 def test_mutable_inputs_or_unknown_symbols_reject(self):
  root,s=self.fixture()
  with self.assertRaises(ValueError):s.validate(dict(symbols=['MISSING']))
  s.anchor['brokerage_fraction']='0'
  with self.assertRaises(ValueError):s.execute(dict(symbols=['ALPHA']),workers=1)
