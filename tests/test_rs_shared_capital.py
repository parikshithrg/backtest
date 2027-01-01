from pathlib import Path
from copy import deepcopy
from decimal import Decimal as D
from types import SimpleNamespace
import sys,ast,json,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from verified_shared_fee_adapter import simulate_instruments as verified_shared
from run_nonpositive_shared import decision
from backtests.product_shared import simulate_instruments as original
from backtests.verified_fee_kernel import simulate as independent
from backtests.backtest_runtime import RuntimeRules
from backtests.baseline_admission import MarketBar
from backtests.execution_scenarios import SCENARIOS
from backtests.baseline_brackets_v2 import serial
from backtests.zerodha_delivery_costs import fill_fee
from test_shared_capital import instrument
from test_product_shared import config

def good_cases():
 return [dict(book=b,cost=c,priority=p,locked_claims=0,final_stale_active_marks=0,full_reference_account_change='10000',recent_reference_account_change='1000',recent_closed_trades=25,recent_active_closed_years=3) for b in ['NONPOSITIVE_RS','SECTOR200_LEADER'] for c in ['CENTRAL','HEAVY'] for p in ['SYMBOL_ASC','SYMBOL_DESC']]
def good_pairs():return [dict(recent_incremental_reference_change='100',candidate_drawdown_pct='5',comparator_drawdown_pct='6') for _ in range(4)]

class SharedCriteria(unittest.TestCase):
 def test_continue_is_protocol_only(self):self.assertEqual(decision(good_cases(),good_pairs()),'CONTINUE_TO_FUTURE_PROTOCOL_DESIGN_ONLY')
 def test_unresolved_is_not_economic_pass_or_fail(self):
  cs=good_cases();cs[4]['locked_claims']=1;self.assertEqual(decision(cs,good_pairs()),'PAUSE_UNPRICEABLE_NOT_DEPLOYABLE')
 def test_stale_active_final_mark_pauses(self):
  cs=good_cases();cs[0]['final_stale_active_marks']=1;self.assertEqual(decision(cs,good_pairs()),'PAUSE_UNPRICEABLE_NOT_DEPLOYABLE')
 def test_negative_recent_retires(self):
  cs=good_cases();cs[0]['recent_reference_account_change']='-1';self.assertEqual(decision(cs,good_pairs()),'RETIRE_SETUP_CANDIDATE')
 def test_negative_full_retires(self):
  cs=good_cases();cs[0]['full_reference_account_change']='-1';self.assertEqual(decision(cs,good_pairs()),'RETIRE_SETUP_CANDIDATE')
 def test_zero_increment_retires_gate(self):
  ps=good_pairs();ps[0]['recent_incremental_reference_change']='0';self.assertEqual(decision(good_cases(),ps),'RETIRE_RS_GATE')
 def test_worse_drawdown_retires_gate(self):
  ps=good_pairs();ps[0]['candidate_drawdown_pct']='7';self.assertEqual(decision(good_cases(),ps),'RETIRE_RS_GATE')
 def test_small_sample_is_inconclusive(self):
  cs=good_cases();cs[0]['recent_closed_trades']=19;self.assertEqual(decision(cs,good_pairs()),'PAUSE_SAMPLE_LIMITED')
 def test_one_recent_year_is_inconclusive(self):
  cs=good_cases();cs[0]['recent_active_closed_years']=1;self.assertEqual(decision(cs,good_pairs()),'PAUSE_SAMPLE_LIMITED')

class SharedFeeAdapter(unittest.TestCase):
 def test_only_declared_fee_changes(self):
  d=json.loads((ROOT/'outputs/nonpositive-rs-shared-capital-v1/adapter_derivation.json').read_text());a=ast.parse((ROOT/'scripts/verified_shared_fee_adapter.py').read_text());f=next(n for n in a.body if isinstance(n,ast.FunctionDef));adapt=ast.get_source_segment((ROOT/'scripts/verified_shared_fee_adapter.py').read_text(),f)
  for t in reversed(d['transforms']):self.assertEqual(adapt.count(t['new']),1);adapt=adapt.replace(t['new'],t['old'])
  orig=ast.parse((ROOT/d['source_file']).read_text());fn=next(n for n in orig.body if isinstance(n,ast.FunctionDef) and n.name=='simulate_instruments');self.assertEqual(ast.dump(ast.parse(adapt).body[0],include_attributes=False),ast.dump(fn,include_attributes=False))
 def test_legacy_mode_exact_all_costs_priorities(self):
  stocks={s:instrument(exit_index=55) for s in 'ABCDE'}
  for cost in ['CENTRAL','HEAVY']:
   for p in ['SYMBOL_ASC','SYMBOL_DESC']:
    c=config(regime='NONE');self.assertEqual(verified_shared(deepcopy(stocks),'control',cost,'STOP_FIRST',p,config=c),original(deepcopy(stocks),'control',cost,'STOP_FIRST',p,config=c))
 def single_parity(self,same_day=False,cost='CENTRAL'):
  v=instrument(exit_index=55);days=sorted(v['observations'])
  if same_day:v['observations'][days[51]]['values']['high']='120'
  native=[dict(session=d,native_values=r['values']) for d,r in v['observations'].items()];market=tuple(MarketBar(r['session'],D(r['native_values']['open']),D(r['native_values']['close']),int(r['native_values']['volume']),'SYNTHETIC') for r in native);bundle=SimpleNamespace(market=market,events=(),terms=(),decision_allowed=(True,)*len(market),dataset_origin='SYNTHETIC_FIXTURE');actions=tuple(r['action'] for r in v['observations'].values());c=config(regime='NONE');s=next(x for x in SCENARIOS if x['id']==cost)
  one=serial(independent(bundle,native,s,'STOP_FIRST','NATIVE',{},actions,rules=RuntimeRules(c),cost_profile=True));shared=verified_shared({'A':v},'control',cost,'STOP_FIRST','SYMBOL_ASC',config=c,cost_profile=True)
  self.assertEqual(len(one['trades']),len(shared['trades']))
  for a,b in zip(one['trades'],shared['trades']):
   for k in ['net_pnl','gross_pnl','model_costs','entry_notional','holding_observations']:self.assertEqual(a[k],b[k])
   for side in ['entry','exit']:
    for k in ['quantity','price','costs','session']:self.assertEqual(a[side][k],b[side][k])
  for a,b in zip(one['marks'],shared['marks']):
   for k in ['session','cash','spendable','equity']:self.assertEqual(a[k],b[k])
  return shared
 def test_independent_parity_delivery_central(self):self.single_parity()
 def test_independent_parity_delivery_heavy(self):self.single_parity(cost='HEAVY')
 def test_same_day_fee_and_cash_parity(self):
  r=self.single_parity(True);t=r['trades'][0];self.assertTrue(t['same_day_exit']);self.assertEqual(t['entry']['costs']['classification'],'INTRADAY_NETTED');self.assertIn('same_day_fee_reclassification_on',t['entry'])
 def test_same_day_fee_and_cash_parity_heavy(self):self.single_parity(True,'HEAVY')
 def test_no_global_cost_function_mutation(self):
  import backtests.product_shared as module
  before=module.stress_cost;verified_shared({'A':instrument(exit_index=55)},'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE'),cost_profile=True);self.assertIs(module.stress_cost,before)
 def test_four_slot_cash_invariant(self):
  r=verified_shared({s:instrument() for s in 'ABCDE'},'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE'),cost_profile=True);self.assertTrue(all(D(m['spendable'])>=0 and m['occupied_slots']<=4 for m in r['marks']));self.assertTrue(any(x['reason']=='MAX_SHARED_POSITIONS' for x in r['rejections']))
 def test_boundary_claim_is_not_freed(self):
  v=instrument();days=sorted(v['observations']);v['boundaries']={days[55]};r=verified_shared({'A':v},'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE'),cost_profile=True);self.assertEqual(len(r['locked_claims']),1);self.assertEqual(r['marks'][-1]['occupied_slots'],1);self.assertEqual(r['marks'][-1]['locked_claims'],1);self.assertEqual(r['locked_claims'][0]['cash_released'],'0')

if __name__=='__main__':unittest.main()
