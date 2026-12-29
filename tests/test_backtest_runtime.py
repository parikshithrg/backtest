from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import tempfile,unittest
from test_universe_runner import packet_fixture
from backtests.backtest_runtime import RuntimeRules,prepare_episode,run_independent
from backtests.exploratory_runner import run_episode
from backtests.baseline_brackets_v2 import SPEC

CFG=dict(fast=20,slow=50,initial_cash='100000',allocation_notional='25000',stop_fraction='.05',target_fraction='.10',start='2000-01-01',end='2026-11-30',regime='NONE',costs=['LIGHT','CENTRAL','HEAVY'],branches=['STOP_FIRST','TARGET_FIRST'])
class RuntimeTests(unittest.TestCase):
 def packet(self):
  with tempfile.TemporaryDirectory() as temp:e=packet_fixture(Path(temp))
  e['episode_id']='X';return dict(symbol='TEST:X',status='RESEARCH',episodes=[e])
 def test_baseline_numeric_parity(self):
  p=self.packet();old=run_episode('TEST:X',p['episodes'][0]);new=run_independent('TEST:X',p,CFG)['episodes'][0]
  for key,r in new['paths'].items():
   for field in ['fills','trades','marks','decisions','events']:
    a=deepcopy(r[field]);b=deepcopy(old['paths'][key][field])
    # Old recorder suppresses non-primary marks, so check retained primary only.
    if field=='marks' and key!='CENTRAL_STOP_FIRST_NATIVE':continue
    if field in ('fills','trades'):
     def clear(x):
      if isinstance(x,dict):
       x.pop('data_origin',None)
       for v in x.values():clear(v)
      elif isinstance(x,list):
       for v in x:clear(v)
     clear(a);clear(b)
    self.assertEqual(a,b)
 def test_requested_start_uses_prior_warmup_no_prior_orders(self):
  p=self.packet();start=p['episodes'][0]['rows'][51]['session'];config=CFG|dict(start=start)
  result=run_independent('TEST:X',p,config)['episodes'][0]
  r=result['paths']['CENTRAL_STOP_FIRST_NATIVE'];self.assertEqual(r['fills'][0]['session'],start);self.assertEqual(r['marks'][0]['session'],start);self.assertEqual(len(r['marks']),19)
 def test_config_concurrency_has_no_spec_global_mutation(self):
  p=self.packet();original=dict(SPEC);c=CFG|dict(initial_cash='50000',allocation_notional='10000',stop_fraction='.02',target_fraction='.04')
  with ThreadPoolExecutor(2) as ex:a,b=list(ex.map(lambda config:run_independent('TEST:X',p,config),[CFG,c]))
  self.assertEqual(SPEC,original);self.assertNotEqual(a['episodes'][0]['paths']['CENTRAL_STOP_FIRST_NATIVE']['fills'][0]['quantity'],b['episodes'][0]['paths']['CENTRAL_STOP_FIRST_NATIVE']['fills'][0]['quantity'])
 def test_end_cutoff_and_no_overlap(self):
  p=self.packet();e=p['episodes'][0];cfg=CFG|dict(end=e['rows'][55]['session'])
  r=run_independent('TEST:X',p,cfg)['episodes'][0];self.assertEqual(r['window'][1],cfg['end'])
  self.assertIsNone(prepare_episode(e,CFG|dict(start='2025-01-01'))[0]);self.assertEqual(run_independent('TEST:X',p,CFG|dict(start='2025-01-01'))['status'],'NO_DATA_IN_WINDOW')
 def test_custom_crossings_and_future_invariance(self):
  p=self.packet();e=p['episodes'][0];cfg=CFG|dict(fast=2,slow=3);b,a=prepare_episode(e,cfg)
  self.assertEqual(a[51],'BUY');modified=deepcopy(e);modified['rows'][-1]['native_values']['close']='90';modified['rows'][-1]['native_values']['low']='90'
  _,other=prepare_episode(modified,cfg);self.assertEqual(a[:-1],other[:-1])
