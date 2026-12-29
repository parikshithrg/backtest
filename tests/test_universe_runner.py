from pathlib import Path
from datetime import date,timedelta
from decimal import Decimal as D
from fractions import Fraction
from copy import deepcopy
import tempfile,unittest,json,shutil,gzip
from baseline_admission_fixture import make_fixture
from backtests.baseline_admission import crossover
from backtests.data_store import encoded,immutable_write
from backtests.universe_inputs import prepare_packet,crossings,run_packet,metrics,RECIPE
from backtests.universe_runner import code_pins,sha,run_plan,task_key,verify_admission
R=Path(__file__).resolve().parents[1]

def packet_fixture(root,symbol='TEST:ALPHA',n=70):
 make_fixture(root)
 closes=[80]*50+[100]*20
 rows=[]
 for i in range(n):
  cl=closes[i%len(closes)];op=100
  rows.append(dict(session=(date(2019,1,1)+timedelta(days=i)).isoformat(),source_sha256=f'{i+1:064x}',native_values=dict(open=str(op),high=str(max(op,cl,112) if i==51 else max(op,cl)),low=str(min(op,cl,94) if i==51 else min(op,cl)),close=str(cl),volume='1000000')))
 return dict(schema='NORMALIZED_RESEARCH_PACKET_V1',kind='synthetic',symbol=symbol,window=[rows[0]['session'],rows[-1]['session']],dataset_origin='SYNTHETIC_IMPLEMENTATION_FIXTURE',price_basis='RAW_UNITS',cash_dividends=False,rows=rows,events=[],terms=json.loads((root/'terms.json').read_text()),low_variants={'NATIVE':{}})

class UniverseRunnerTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.packet=packet_fixture(self.root)
  for p in code_pins(R):
   target=self.root/p;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/p,target)
 def plan(self,count=1):
  entries=[]
  for i in range(count):
   p=deepcopy(self.packet);p['symbol']=f'TEST:S{i:03}';path=self.root/'packets'/f'{i}.json';immutable_write(path,encoded(p));entries.append(dict(symbol=p['symbol'],state='ADMITTED',packet_path=str(path.relative_to(self.root)),packet_sha256=sha(path),admission=dict(kind='SYNTHETIC_IMPLEMENTATION_CHECK')))
  plan=dict(schema='LEAN_UNIVERSE_PLAN_V1',trial_id='SYNTHETIC_UNIT_TEST',scope='SYNTHETIC_BATCH_ONLY',recipe=RECIPE,code_pins=code_pins(self.root),input_pins={'terms.json':sha(self.root/'terms.json')},entries=entries,survivorship_bias='NOT_ACTUAL_DATA')
  path=self.root/'plan.json';path.write_bytes(encoded(plan));return path,plan
 def test_linear_crossings_match_independent_prefixes(self):
  bundle,actions=prepare_packet(self.packet)
  self.assertEqual(actions,tuple(crossover(bundle.features[:i]) for i in range(len(actions))))
  self.assertFalse(any(actions[:51]));self.assertEqual(actions[51],'BUY')
 def test_manual_both_touch_gap_cost_and_pending_cash(self):
  result=run_packet(self.packet);a=result['results']['LIGHT_STOP_FIRST_NATIVE'];b=result['results']['LIGHT_TARGET_FIRST_NATIVE']
  self.assertEqual(a['trades'][0]['net_pnl'],'-1427.44');self.assertEqual(b['trades'][0]['net_pnl'],'2319.31');self.assertTrue(a['trades'][0]['same_day_exit']);self.assertGreater(D(a['marks'][51]['pending_cash']),0)
  self.assertEqual(len(metrics(result)),6)
 def test_integer_bonus_preserves_units_feature_basis(self):
  p=deepcopy(self.packet);p['events']=[dict(event_id='SPLIT3',effective_on=p['rows'][52]['session'],kind='SPLIT',multiplier=3)]
  b,actions=prepare_packet(p);self.assertEqual(b.features[52].forward_close,Fraction(300));self.assertEqual(b.features[51].forward_close,Fraction(100))
 def test_unsupported_actions_fail_before_simulation(self):
  for kind,mult in [('RIGHTS',2),('SPLIT',1.5),('BONUS',0)]:
   p=deepcopy(self.packet);p['events']=[dict(event_id='X',effective_on=p['rows'][52]['session'],kind=kind,multiplier=mult)]
   with self.assertRaises(ValueError):run_packet(p)
 def test_future_features_not_retroactively_adjusted(self):
  p=deepcopy(self.packet);p['events']=[dict(event_id='B',effective_on=p['rows'][60]['session'],kind='BONUS',multiplier=2)]
  b,a=prepare_packet(p);original,acts=prepare_packet(self.packet);self.assertEqual(b.features[:60],original.features[:60]);self.assertEqual(a[:61],acts[:61])
 def test_invalid_data_and_overlay_refused(self):
  for field,value in [('volume','0'),('open','NaN'),('low','-1')]:
   p=deepcopy(self.packet);p['rows'][-1]['native_values'][field]=value
   with self.assertRaises(ValueError):run_packet(p)
  p=deepcopy(self.packet);p['low_variants']['NATIVE']={'2019-01-01':'50'}
  with self.assertRaises(ValueError):run_packet(p)
 def test_synthetic_permission_cannot_admit_historical(self):
  p=deepcopy(self.packet);p['kind']='historical';p['symbol']='RELIANCE'
  with self.assertRaises(ValueError):verify_admission(self.root,{'admission':{'kind':'SYNTHETIC_IMPLEMENTATION_CHECK'}},p)
 def test_generic_historical_self_assertion_not_enough(self):
  p=deepcopy(self.packet);p['kind']='historical'
  with self.assertRaises(ValueError):verify_admission(self.root,{'admission':{'kind':'AUDITED_PACKET_V1','reports':{}}},p)
 def test_scoped_audited_packet_bindings(self):
  from backtests.data_store import digest
  p=deepcopy(self.packet);p['kind']='historical';p['symbol']='FIXTURE_ONLY';entry=dict(packet_sha256=digest(encoded(p)),admission=dict(kind='AUDITED_PACKET_V1',reports={},qualifications=['Fictional unit-test reviewed packet']))
  for role in ('sources','identity_actions','causal','execution'):
   report=dict(state='PASS',role=role,decision='CONDITIONAL_RESEARCH_ONLY',packet_sha256=entry['packet_sha256'],recipe_sha256=digest(encoded(RECIPE)),symbol=p['symbol'],window=p['window'],input_pins={'terms.json':sha(self.root/'terms.json')});path=self.root/(role+'_review.json');path.write_bytes(encoded(report));entry['admission']['reports'][role]=dict(path=path.name,sha256=sha(path))
  verify_admission(self.root,entry,p)
  wrong=deepcopy(p);wrong['symbol']='OTHER'
  with self.assertRaises(ValueError):verify_admission(self.root,entry,wrong)
  wrong=deepcopy(entry);wrong['packet_sha256']='0'*64
  with self.assertRaises(ValueError):verify_admission(self.root,wrong,p)
 def test_worker_equality_and_resume(self):
  path,plan=self.plan(4);a,stats=run_plan(self.root,path,self.root/'one',workers=1);b,other=run_plan(self.root,path,self.root/'four',workers=4);self.assertEqual(a,b);self.assertEqual(stats['states'],{'COMPLETE':4})
  c,cache=run_plan(self.root,path,self.root/'one',workers=4);self.assertEqual(a,c);self.assertEqual(cache['cache_hits'],4);self.assertEqual(cache['tasks_computed'],0)
  next((self.root/'one/tasks').iterdir()).unlink();d,resume=run_plan(self.root,path,self.root/'one',workers=1);self.assertEqual(a,d);self.assertEqual(resume['cache_hits'],3);self.assertEqual(resume['tasks_computed'],1)
 def test_cache_corruption_does_not_become_success(self):
  path,plan=self.plan();run_plan(self.root,path,self.root/'out');p=next((self.root/'out/tasks').iterdir());p.write_bytes(b'corrupt')
  result,status=run_plan(self.root,path,self.root/'out');self.assertEqual(status['states'],{'ERROR':1});self.assertEqual(result['stocks'][0]['state'],'ERROR')
 def test_changed_data_and_code_refused(self):
  path,plan=self.plan();entry=plan['entries'][0];(self.root/entry['packet_path']).write_text('{}')
  result,status=run_plan(self.root,path,self.root/'out');self.assertEqual(status['states'],{'ERROR':1})
  (self.root/'src/backtests/universe_kernel.py').write_text('# changed')
  with self.assertRaises(ValueError):run_plan(self.root,path,self.root/'other')
 def test_trial_id_conflicting_reuse_refused(self):
  path,plan=self.plan();run_plan(self.root,path,self.root/'one');plan['scope']='CHANGED_SCOPE';path.write_bytes(encoded(plan))
  with self.assertRaises(ValueError):run_plan(self.root,path,self.root/'two')
 def test_exclusions_are_visible_not_zero_profit(self):
  path,plan=self.plan();plan['entries'].append(dict(symbol='TEST:ZZZ',state='REVIEW',reasons=['Missing action evidence']));path.write_bytes(encoded(plan));result,status=run_plan(self.root,path,self.root/'out');self.assertEqual(status['states'],{'COMPLETE':1,'REVIEW':1});self.assertEqual(result['stocks'][1]['metrics'],[])
 def test_task_hash_changes_for_recipe_data_code_or_admission(self):
  path,plan=self.plan();entry=plan['entries'][0];key=task_key(entry,plan);other=deepcopy(entry);other['packet_sha256']='0'*64;self.assertNotEqual(key,task_key(other,plan));other=deepcopy(entry);other['admission']['new_qualification']='X';self.assertNotEqual(key,task_key(other,plan))
 def test_missing_cost_coverage_is_not_zero_cost(self):
  p=deepcopy(self.packet);p['terms']=[]
  with self.assertRaises(ValueError):run_packet(p)
if __name__=='__main__':unittest.main()
