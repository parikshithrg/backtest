from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import tempfile,unittest
from test_universe_runner import packet_fixture
from test_backtest_runtime import CFG
from backtests.daily_delivery import join_packet,MODE
from backtests.backtest_runtime import prepare_episode,run_independent
from backtests.product_shared import build_instruments

class DailyDeliveryTests(unittest.TestCase):
 def fixture(self):
  with tempfile.TemporaryDirectory() as tmp:ep=packet_fixture(Path(tmp))
  ep['episode_id']='FIXTURE';ep['events']=[];ep['low_variants']={'NATIVE':{}}
  packet=dict(symbol='FIXTURE',status='RESEARCH',flags=['ORIGINAL_REVIEW'],episodes=[ep])
  research=[dict(timestamp=r['session']+'T00:00:00+05:30',close=str(Fraction(r['native_values']['close'])/2),window_id='W1',source_task_id='7',source_row_number=i) for i,r in enumerate(ep['rows'])]
  # Fraction's rational serialization isn't a decimal source field.
  from decimal import Decimal
  for r,raw in zip(research,ep['rows']):r['close']=str(Decimal(raw['native_values']['close'])/2)
  return packet,research,{'7':dict(interval='day',sha='a'*64)}
 def test_adjusted_scale_does_not_change_raw_fills_sizing_costs(self):
  raw,rows,tasks=self.fixture();original=deepcopy(raw);joined=join_packet(raw,rows,tasks)
  self.assertEqual(raw,original)
  a=run_independent('FIXTURE',raw,CFG)['episodes'][0]['paths'];b=run_independent('FIXTURE',joined,CFG)['episodes'][0]['paths']
  for k in a:
   for field in ['fills','trades','marks']:self.assertEqual(a[k][field],b[k][field])
  self.assertTrue(a['CENTRAL_STOP_FIRST_NATIVE']['fills'])
 def test_no_second_application_of_unit_adjustment(self):
  raw,rows,tasks=self.fixture();raw['episodes'][0]['events']=[dict(effective_on=rows[30]['timestamp'][:10],multiplier=2,event_id='UNIT')]
  joined=join_packet(raw,rows,tasks);bundle,_=prepare_episode(joined['episodes'][0],CFG)
  self.assertEqual(bundle.features[31].forward_close,Fraction(rows[31]['close']))
 def test_missing_research_resets_and_raw_rows_unchanged(self):
  raw,rows,tasks=self.fixture();missing=rows.pop(30)['timestamp'][:10];joined=join_packet(raw,rows,tasks)
  self.assertEqual([len(e['rows']) for e in joined['episodes']],[30,39])
  self.assertEqual(joined['daily_research_join']['raw_rows_without_research'],1)
  self.assertEqual(joined['barriers'][0]['session'],missing)
  lookup={r['session']:r for r in raw['episodes'][0]['rows']}
  for ep in joined['episodes']:
   for r in ep['rows']:self.assertEqual({k:v for k,v in r.items() if k!='research_price'},lookup[r['session']])
 def test_raw_missing_and_research_window_change_both_reset(self):
  raw,rows,tasks=self.fixture();raw['episodes'][0]['rows'].pop(30)
  for r in rows[50:]:r['window_id']='W2'
  result=join_packet(raw,rows,tasks)
  self.assertEqual([len(e['rows']) for e in result['episodes']],[30,19,20])
 def test_prefix_and_next_session_signal(self):
  raw,rows,tasks=self.fixture();joined=join_packet(raw,rows,tasks);ep=joined['episodes'][0];bundle,actions=prepare_episode(ep,CFG)
  self.assertEqual(actions[51],'BUY');self.assertIsNone(actions[50])
  other=deepcopy(ep);other['rows'][55]['research_price']['close']='1';_,changed=prepare_episode(other,CFG)
  self.assertEqual(actions[:56],changed[:56])
  short=deepcopy(ep);short['rows']=short['rows'][:55];_,prefix=prepare_episode(short,CFG)
  self.assertEqual(actions[:55],prefix)
 def test_no_fallback_or_bad_provenance(self):
  raw,rows,tasks=self.fixture();joined=join_packet(raw,rows,tasks);ep=joined['episodes'][0]
  for case in ['missing','date','mode']:
   broken=deepcopy(ep)
   if case=='missing':del broken['rows'][0]['research_price']
   elif case=='date':broken['rows'][0]['research_price']['session']='2000-01-01'
   else:broken['feature_price_mode']='UNKNOWN'
   with self.assertRaises((ValueError,KeyError)):prepare_episode(broken,CFG)
  with self.assertRaises(ValueError):join_packet(raw,rows+rows[:1],tasks)
  with self.assertRaises(ValueError):join_packet(raw,rows,{})
 def test_shared_uses_same_features_and_raw_prices(self):
  raw,rows,tasks=self.fixture();joined=join_packet(raw,rows,tasks)
  instruments=build_instruments({'FIXTURE':joined},CFG,None)
  _,actions=prepare_episode(joined['episodes'][0],CFG)
  actual=list(instruments['FIXTURE']['observations'].values())
  self.assertEqual(actual[51]['action'],actions[51]);self.assertEqual(actual[51]['values'],raw['episodes'][0]['rows'][51]['native_values'])
 def test_reference_only_asset_stays_excluded(self):
  raw,rows,tasks=self.fixture();raw.update(status='UNSUPPORTED_ASSET_SCOPE',episodes=[])
  out=join_packet(raw,rows,tasks);self.assertEqual(out['status'],'UNSUPPORTED_ASSET_SCOPE');self.assertEqual(out['episodes'],[])
