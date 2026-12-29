from pathlib import Path
import tempfile,unittest
from test_universe_runner import packet_fixture
from backtests.regime_runner import apply_entry_filter,run_arm
from backtests.exploratory_runner import prepare_episode,run_episode
class RegimeRunnerTests(unittest.TestCase):
 def test_gate_only_suppresses_entries_not_exits_or_retries(self):
  dates=['a','b','c','d'];actions=('BUY','EXIT',None,'BUY');gates={d:{'state':s} for d,s in zip(dates,['NOT_BULLISH','UNKNOWN','BULLISH','BULLISH'])}
  self.assertEqual(apply_entry_filter(actions,dates,gates,'filtered')[0],(None,'EXIT',None,'BUY'))
  self.assertEqual(apply_entry_filter(actions,dates,gates,'control')[0],actions)
 def test_unknown_not_bearish_and_equality_not_bullish(self):
  gates={'a':{'state':'UNKNOWN'},'b':{'state':'NOT_BULLISH'}}
  self.assertEqual(apply_entry_filter(('BUY','BUY'),['a','b'],gates,'control')[0],(None,'BUY'))
  self.assertEqual(apply_entry_filter(('BUY','BUY'),['a','b'],gates,'filtered')[0],(None,None))
 def test_all_bullish_exact_strategy_equality(self):
  with tempfile.TemporaryDirectory() as tmp:e=packet_fixture(Path(tmp))|dict(episode_id='X')
  b,a=prepare_episode(e);g={r['session']:{'state':'BULLISH','source_session':e['rows'][max(i-1,0)]['session']} for i,r in enumerate(e['rows'])}
  control=run_arm('TEST:X',e,b,a,g,'control');filtered=run_arm('TEST:X',e,b,a,g,'filtered');old=run_episode('TEST:X',e)
  self.assertEqual(control,filtered);self.assertEqual(control['paths'],old['paths']);self.assertEqual([{k:v for k,v in m.items() if k!='kind'} for m in control['metrics']],[{k:v for k,v in m.items() if k!='kind'} for m in old['metrics']])
 def test_bearish_does_not_force_liquidation(self):
  with tempfile.TemporaryDirectory() as tmp:e=packet_fixture(Path(tmp))|dict(episode_id='X')
  for r in e['rows']:r['native_values']['high']='100';r['native_values']['low']=min(r['native_values']['open'],r['native_values']['close'],key=float)
  b,a=prepare_episode(e);g={r['session']:{'state':'BULLISH' if i<=51 else 'NOT_BULLISH','source_session':e['rows'][max(i-1,0)]['session']} for i,r in enumerate(e['rows'])}
  result=run_arm('TEST:X',e,b,a,g,'filtered');self.assertEqual(result['paths']['CENTRAL_STOP_FIRST_NATIVE']['ending_position']['entry']['index'],51)
