import copy,json,tempfile,unittest
from pathlib import Path
from fractions import Fraction
from backtests.baseline_admission import CONTRACT,FeatureBar,crossover,resolve_release
from backtests.conditional_baseline import run_first_baseline,_ConditionalDeliveryLedger as ConditionalDeliveryLedger
from backtests.execution_scenarios import SCENARIOS
from baseline_admission_fixture import make_fixture

class BaselineAdmissionTests(unittest.TestCase):
 def setUp(self):self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name);self.release=make_fixture(self.root)
 def features(self,values):return tuple(FeatureBar(str(i),Fraction(str(v))) for i,v in enumerate(values))
 def bundle(self):return resolve_release(self.release,root=self.root,allow_fixture=True)
 def test_true_cross_warmup_and_equality(self):
  self.assertIsNone(crossover(self.features([100]*49+[120])));self.assertEqual(crossover(self.features([100]*50+[120])),'BUY');self.assertEqual(crossover(self.features([100]*50+[80])),'EXIT');self.assertIsNone(crossover(self.features([100]*51)))
 def test_above_level_is_not_new_cross(self):
  self.assertIsNone(crossover(self.features(list(range(100,151)))))
 def test_feature_only_immutable_prefix(self):
  b=self.bundle();self.assertIsInstance(b.features,tuple)
  with self.assertRaises(Exception):b.features[0].forward_close=Fraction(2)
  self.assertFalse(hasattr(b.features[0],'open'))
  with self.assertRaises(ValueError):crossover(list(b.features))
 def test_valid_fixture_receipt_and_all_scenarios(self):
  r=run_first_baseline(self.release,root=self.root,allow_fixture=True);self.assertEqual(set(r['results']),{'LIGHT','CENTRAL','HEAVY'});self.assertTrue(r['all_scenarios_reported']);self.assertFalse(r['optimization_performed'])
  for scenario,p in r['results'].items():
   self.assertEqual(p['fills'][0]['session'],'2019-02-21');self.assertEqual(p['fills'][0]['quantity'],1);self.assertTrue(p['fills'][0]['synthetic_only']);self.assertFalse(p['forced_liquidation'])
 def test_sticky_exit_survives_bullish_reversal_while_pending(self):
  r=run_first_baseline(self.release,root=self.root,allow_fixture=True)
  for s in SCENARIOS:
   p=r['results'][s['id']];self.assertEqual(p['fills'][1]['side'],'sell');self.assertEqual(p['fills'][1]['session'],p['marks'][51+s['credit_delay']]['session'])
   self.assertTrue(any(d['action']=='BUY' and d['exit_intent'] for d in p['decisions']))
 def test_first_cross_ready_needs_current_and_prior_prepared(self):
  b=self.bundle();self.assertFalse(b.decision_allowed[50]);self.assertTrue(b.decision_allowed[51]);self.assertEqual(sum(b.decision_allowed),len(b.market)-51)
 def test_current_and_future_data_cannot_change_earlier_feature_signals(self):
  values=[100]*50+[120,1,200]+[100]*15;prefix=self.features(values);future=self.features(values[:55]+[900]*13)
  for i in range(56):self.assertEqual(crossover(prefix[:i]),crossover(future[:i]))
 def test_fixture_not_production_and_no_arbitrary_callback(self):
  with self.assertRaises(ValueError):resolve_release(self.release,root=self.root)
  with self.assertRaises(TypeError):run_first_baseline(self.release,root=self.root,allow_fixture=True,signal=lambda x:'BUY')
 def test_changed_data_code_and_missing_receipt_refused(self):
  for filename in ['native.json','src/backtests/conditional_baseline.py','capsule.json','audit.json','source-audit.json']:
   with self.subTest(filename=filename):
    p=self.root/filename;old=p.read_bytes();p.write_bytes(old+b' ')
    with self.assertRaises(ValueError):self.bundle()
    p.write_bytes(old)
  with self.assertRaises(FileNotFoundError):resolve_release(self.root/'missing.json',root=self.root,allow_fixture=True)
 def test_path_escape_refused(self):
  p=self.root/'release.json';v=json.loads(p.read_text());v['audit_path']='/etc/passwd';p.write_text(json.dumps(v))
  with self.assertRaises(ValueError):self.bundle()
 def test_direct_noncapability_ledger_refused(self):
  with self.assertRaises(ValueError):ConditionalDeliveryLedger({},SCENARIOS[0])
 def test_open_pending_end_is_marked_not_forced_sold(self):
  make_fixture(self.root,['100']*50+['120']+['120']*3)
  r=run_first_baseline(self.release,root=self.root,allow_fixture=True)
  for p in r['results'].values():self.assertEqual(len(p['fills']),1);self.assertGreater(p['marks'][-1]['economic_units'],0);self.assertFalse(p['forced_liquidation'])
 def test_no_last_close_trade_without_next_bar(self):
  make_fixture(self.root,['100']*51+['120']);r=run_first_baseline(self.release,root=self.root,allow_fixture=True)
  self.assertTrue(all(not p['fills'] for p in r['results'].values()))
 def test_immutable_bonus_terms_and_pending_units_in_conditional_port(self):
  from datetime import date,timedelta
  dates=[(date(2019,1,1)+timedelta(days=i)).isoformat() for i in range(68)]
  e=dict(event_id='fixture-bonus',effective_on=dates[53],new_units_per_old_unit=dict(numerator=2,denominator=1))
  make_fixture(self.root,events=[e]);bundle=self.bundle();ledger=ConditionalDeliveryLedger(bundle,SCENARIOS[0])
  for i in range(52):ledger.advance(i)
  ledger.buy(100,1,prior_volume=100000,prior_session=dates[50]);ledger.advance(52);ledger.advance(53,bonuses=bundle.events)
  self.assertEqual(ledger.units(),2);ledger.advance(54)
  self.assertEqual(ledger.sellable(),1);self.assertEqual(ledger.exit(100,prior_volume=100000,prior_session=dates[53])['reason'],'PENDING_STOCK_OR_BONUS_UNITS')
  ledger.advance(55);ledger.advance(56);self.assertEqual(ledger.sellable(),2)
  sold=ledger.exit(100,prior_volume=100000,prior_session=dates[55]);self.assertEqual(sold['quantity'],2);self.assertEqual(sold['data_origin'],'synthetic_admission_fixture')

 def test_dataclass_replacement_cannot_forge_capability(self):
  from dataclasses import replace
  b=self.bundle();forged=replace(b,contract=dict(b.contract,requested_entry_quantity=2))
  with self.assertRaises(ValueError):ConditionalDeliveryLedger(forged,SCENARIOS[0])
 def test_pinned_failed_audit_is_not_a_pass(self):
  import hashlib
  p=self.root/'guard-audit.json';p.write_text(json.dumps({'state':'FAIL'}))
  h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
  a=self.root/'audit.json';v=json.loads(a.read_text());v['audit_report_hashes']['guard-audit.json']=h(p);a.write_text(json.dumps(v))
  release=json.loads(self.release.read_text());release['audit_sha256']=h(a);self.release.write_text(json.dumps(release))
  with self.assertRaises(ValueError):self.bundle()
 def test_parent_contract_defaults_and_origin(self):
  b=self.bundle();self.assertEqual(b.contract['initial_model_cash'],'100000');self.assertEqual(b.contract['requested_entry_quantity'],1);self.assertEqual(b.dataset_origin,'synthetic_admission_fixture');self.assertFalse(CONTRACT['cash_dividends_included'])

if __name__=='__main__':unittest.main()
