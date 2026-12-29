from pathlib import Path
from decimal import Decimal as D
import tempfile,unittest
from test_universe_runner import packet_fixture
from backtests.exploratory_runner import prepare_episode,run_episode,audit_path,digest
from backtests.universe_inputs import prepare_packet

class ExploratoryRunnerTests(unittest.TestCase):
 def fixture(self):
  with tempfile.TemporaryDirectory() as tmp:p=packet_fixture(Path(tmp))
  return p|dict(episode_id='SYNTHETIC_1')
 def test_features_actions_preserve_fixed_baseline(self):
  e=self.fixture();a,x=prepare_episode(e);b,y=prepare_packet(e)
  self.assertEqual(a.market,b.market);self.assertEqual(a.features,b.features);self.assertEqual(x,y)
 def test_complete_paths_and_independent_accounting(self):
  e=self.fixture();r=run_episode('TEST:X',e)
  self.assertEqual(len(r['paths']),6);self.assertTrue(all(a['state']=='PASS' for a in r['audits'].values()))
  a=r['paths']['LIGHT_STOP_FIRST_NATIVE'];b=r['paths']['LIGHT_TARGET_FIRST_NATIVE']
  self.assertEqual(a['trades'][0]['net_pnl'],'-1427.44');self.assertEqual(b['trades'][0]['net_pnl'],'2319.31')
  self.assertEqual(len(r['paths']['CENTRAL_STOP_FIRST_NATIVE']['marks']),70)
  self.assertTrue(all('daily_marks_sha256' in p for p in r['paths'].values()))
 def test_invalid_bar_cannot_enter_kernel(self):
  e=self.fixture();e['rows'][55]['native_values']['open']='NaN'
  with self.assertRaises(ValueError):prepare_episode(e)
 def test_replay_detects_cash_corruption(self):
  r=run_episode('TEST:X',self.fixture())['paths']['CENTRAL_STOP_FIRST_NATIVE']
  r['marks'][0]['cash']='99999'
  with self.assertRaises(ValueError):audit_path(r)
 def test_event_cannot_be_silently_outside_window(self):
  e=self.fixture();e['events']=[dict(multiplier=2,effective_on='2000-01-01')]
  with self.assertRaises(ValueError):prepare_episode(e)
