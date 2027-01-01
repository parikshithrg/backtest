from pathlib import Path
from datetime import date,timedelta
from decimal import Decimal as D
from copy import deepcopy
import ast,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import run_rs_shared_2024 as recent
import run_nonpositive_shared as original
from backtests.product_shared import build_instruments
from backtests.execution_scenarios import ObservedSessions
from verified_shared_fee_adapter import simulate_instruments
from test_shared_capital import instrument
from test_product_shared import config

def dated_instrument(buy=20,exit=65):
 v=instrument(buy_index=buy,exit_index=exit);old=list(v['observations'].values());days=ObservedSessions([(date(2023,12,1)+timedelta(days=i)).isoformat() for i in range(len(old))]);v['observations']={}
 for i,row in enumerate(old):row.update(session=days[i],dates=days);v['observations'][days[i]]=row
 return v,days
def packet():
 start=date(2024,1,1)-timedelta(days=50);rows=[]
 for i,cl in enumerate([80]*50+[100]*20):
  rows.append(dict(session=(start+timedelta(days=i)).isoformat(),source_sha256='SYNTHETIC',native_values=dict(open=str(cl),high=str(cl+1),low=str(cl-1),close=str(cl),volume='1000000')))
 return dict(symbol='TEST',episodes=[dict(episode_id='TEST_EP',window=[rows[0]['session'],rows[-1]['session']],rows=rows,events=[],low_variants={'NATIVE':{}})],barriers=[],flags=['SYNTHETIC_ONLY'])

class RecentFlatAccount(unittest.TestCase):
 def test_exact_runner_derivation(self):
  oldtext=(ROOT/'scripts/run_nonpositive_shared.py').read_text();newtext=(ROOT/'scripts/run_rs_shared_2024.py').read_text();derivation=json.loads((ROOT/'outputs/nonpositive-rs-shared-2024-v1/runner_derivation.json').read_text())
  for fn,transforms in [('task',derivation['task_transforms']),('main',[derivation['main_transform']])]:
   oldnode=next(n for n in ast.parse(oldtext).body if isinstance(n,ast.FunctionDef) and n.name==fn);newnode=next(n for n in ast.parse(newtext).body if isinstance(n,ast.FunctionDef) and n.name==fn);body=ast.get_source_segment(newtext,newnode)
   for t in reversed(transforms):self.assertEqual(body.count(t['new']),1);body=body.replace(t['new'],t['old'])
   self.assertEqual(ast.dump(ast.parse(body).body[0],include_attributes=False),ast.dump(oldnode,include_attributes=False))
 def test_decision_and_fee_helpers_unchanged(self):
  self.assertIs(recent.decision,original.decision);self.assertIs(recent.score,original.score);self.assertIs(recent.simulate_instruments,original.simulate_instruments)
 def test_original_indicator_prefix_is_retained(self):
  p=packet();a=build_instruments({'TEST':deepcopy(p)},config(regime='NONE',start='2000-01-01',end='2026-12-24'),None)['TEST']['observations'];b=build_instruments({'TEST':deepcopy(p)},config(regime='NONE',start='2024-01-01',end='2026-12-24'),None)['TEST']['observations']
  self.assertEqual(b['2024-01-02']['action'],'BUY')
  for d,row in b.items():
   if d>='2024-01-01':self.assertEqual(row['action'],a[d]['action'])
 def test_no_inherited_pre2024_position(self):
  v,days=dated_instrument();r=simulate_instruments({'A':v},'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE',start='2024-01-01',end=days[-1]),cost_profile=True)
  self.assertFalse(r['fills']);self.assertFalse(r['ending_positions']);self.assertEqual(r['marks'][0]['cash'],'100000');self.assertEqual(r['marks'][-1]['equity'],'100000')
 def test_new_entry_uses_existing_capital_only(self):
  v,days=dated_instrument(buy=32);r=simulate_instruments({'A':v},'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE',start='2024-01-01',end=days[-1]),cost_profile=True)
  self.assertEqual(r['fills'][0]['session'],'2024-01-02');self.assertEqual(r['marks'][0]['equity'],'100000');self.assertEqual(D(r['ending_equity']),D('100000')+sum((D(t['net_pnl']) for t in r['trades']),D(0)));self.assertFalse(r['capital_reset'])
 def test_old_boundary_does_not_create_inherited_lock(self):
  v,days=dated_instrument();v['boundaries']={days[25]};r=simulate_instruments({'A':v},'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE',start='2024-01-01',end=days[-1]),cost_profile=True);self.assertFalse(r['locked_claims'])
 def test_new_boundary_still_locks(self):
  v,days=dated_instrument(buy=32);v['boundaries']={days[35]};r=simulate_instruments({'A':v},'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE',start='2024-01-01',end=days[-1]),cost_profile=True);self.assertEqual(len(r['locked_claims']),1);self.assertEqual(r['marks'][-1]['locked_claims'],1)
 def test_only_initial_date_changes_economic_config(self):
  old=json.loads((ROOT/'outputs/nonpositive-rs-shared-capital-v1/analysis_plan.json').read_text());new=json.loads((ROOT/'outputs/nonpositive-rs-shared-2024-v1/analysis_plan.json').read_text())
  for k,v in old['shared'].items():self.assertEqual(new['shared'][k],'2024-01-01' if k=='start' else v)
  self.assertEqual(new['criteria_order'],old['criteria_order'])

if __name__=='__main__':unittest.main()
