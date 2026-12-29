from pathlib import Path
from datetime import date,timedelta
from dataclasses import replace
from decimal import Decimal as D
from fractions import Fraction
import tempfile,unittest,copy
from baseline_admission_fixture import make_fixture
from backtests.baseline_admission import resolve_release,FeatureBar
from backtests.execution_scenarios import SCENARIOS
from backtests.baseline_brackets_v2 import SPEC,levels,requested_quantity,stress_cost,_simulate

class BracketV2Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name);self.release=make_fixture(self.root,['80']*50+['100','1','200']+['100']*15)
  self.bundle=resolve_release(self.release,root=self.root,allow_fixture=True)
  self.bundle=replace(self.bundle,market=tuple(replace(b,volume=1000000) for b in self.bundle.market))
 def native(self,op='100',hi='100',lo='100'):
  return [dict(session=b.session,source_sha256=b.source_sha256,native_values=dict(open=str(b.open),close=str(b.close),high=str(max(b.open,b.close)),low=str(min(b.open,b.close)),volume=str(b.volume))) for b in self.bundle.market]
 def case(self,entrybar=(100,112,94,100),branch='STOP_FIRST',s=0,override=None):
  native=self.native();market=list(self.bundle.market);op,hi,lo,cl=map(D,map(str,entrybar));market[51]=replace(market[51],open=op,close=cl);native[51]['native_values'].update(open=str(op),high=str(hi),low=str(lo),close=str(cl))
  bundle=replace(self.bundle,market=tuple(market))
  return _simulate(bundle,native,SCENARIOS[s],branch,'NATIVE',override_session='never')
 def test_frozen_scope(self):
  self.assertEqual(SPEC['allocation_notional'],'25000');self.assertTrue(SPEC['intraday_exits']);self.assertFalse(SPEC['optimization'])
 def test_sizing_causal_slippage_aware_and_budget(self):
  self.assertEqual(requested_quantity(100,1,SCENARIOS[0]),249)
  self.assertEqual(requested_quantity(100,2,SCENARIOS[0]),499)
  r=self.case();self.assertLessEqual(r['fills'][0]['quantity']*r['fills'][0]['price'],D(25000));self.assertEqual(r['fills'][0]['sizing_reference_close'],D(100))
 def test_both_touch_complete_two_paths_manual_answers(self):
  a=self.case(branch='STOP_FIRST');b=self.case(branch='TARGET_FIRST')
  self.assertEqual(a['trades'][0]['net_pnl'],D('-1427.44'));self.assertEqual(b['trades'][0]['net_pnl'],D('2319.31'));self.assertTrue(a['trades'][0]['same_day_exit']);self.assertEqual(a['trades'][0]['holding_observations'],0)
  self.assertIn(a['trades'][0]['exit']['session'],a['ambiguous_sessions'])
 def test_gap_entry_rejected_not_resized(self):
  r=self.case((105,120,100,105));self.assertFalse(any(f['side']=='buy' and f['index']==51 for f in r['fills']));self.assertIn('OPENING_GAP_ALLOCATION_CAP',[d['reason'] for d in r['decisions']])
 def test_gap_down_does_not_upspec_quantity(self):
  r=self.case((50,53,49,50));self.assertEqual(r['fills'][0]['quantity'],249);self.assertEqual(r['fills'][0]['price'],D('50.05'))
 def test_entry_not_cancelled_using_future_extremes(self):
  a=self.case((100,101,99,100));b=self.case((100,112,94,100));self.assertEqual(a['fills'][0],b['fills'][0])
 def test_target_no_favorable_gap_improvement(self):
  native=self.native();native[51]['native_values'].update(high='101',low='99',close='100');market=list(self.bundle.market);market[51]=replace(market[51],close=D(100));market[52]=replace(market[52],open=D(120),close=D(120));native[52]['native_values'].update(open='120',high='121',low='119',close='120')
  r=_simulate(replace(self.bundle,market=tuple(market)),native,SCENARIOS[0],'STOP_FIRST','NATIVE',override_session='never')
  self.assertEqual(r['trades'][0]['exit']['price'],r['trades'][0]['entry']['target']);self.assertEqual(r['trades'][0]['exit']['reason'],'opening_gap_target_limit')
 def test_gap_stop_exceeds_nominal_loss(self):
  native=self.native();native[51]['native_values'].update(high='101',low='99',close='100');market=list(self.bundle.market);market[51]=replace(market[51],close=D(100));market[52]=replace(market[52],open=D(90),close=D(90));native[52]['native_values'].update(open='90',high='94',low='89',close='90')
  r=_simulate(replace(self.bundle,market=tuple(market)),native,SCENARIOS[0],'STOP_FIRST','NATIVE',override_session='never');self.assertEqual(r['trades'][0]['exit']['price'],D('89.95'));self.assertLess(r['trades'][0]['net_return'],D('-.10'))
 def test_bonus_rescales_units_levels_and_keeps_costbasis(self):
  native=self.native();market=list(self.bundle.market);native[51]['native_values'].update(high='101',low='99',close='100');market[51]=replace(market[51],close=D(100))
  e=dict(event_id='fixture-bonus',effective_on=market[52].session,new_units_per_old_unit=dict(numerator=2,denominator=1))
  market[52]=replace(market[52],open=D(50),close=D(50));native[52]['native_values'].update(open='50',high='51',low='49',close='50')
  r=_simulate(replace(self.bundle,market=tuple(market),events=(e,)),native,SCENARIOS[0],'STOP_FIRST','NATIVE',override_session='never')
  trade=r['trades'][0];self.assertEqual(trade['exit']['quantity'],498);self.assertEqual(trade['entry_notional'],D('24912.45'));self.assertIn('fixture-bonus',trade['bonus_events']);self.assertNotEqual(trade['exit']['reason'],'opening_gap_stop')
 def test_intraday_costs_are_not_mislabeled_actual_stt(self):
  f=self.case()['fills'][0]['costs'];self.assertFalse(f['actual_intraday_or_delivery_costs_certified']);self.assertFalse(f['zero_brokerage_assumed']);self.assertIn('tax_equivalent_model_reserve',f)
 def test_sale_cash_not_immediately_spendable(self):
  r=self.case();m=r['marks'][51];self.assertGreater(m['cash'],m['spendable']);self.assertTrue(r['cash_release_history']);self.assertEqual(r['cash_release_history'][0]['due_index'],54)
 def test_no_same_session_reentry(self):
  r=self.case();self.assertEqual(sum(f['side']=='buy' and f['index']==51 for f in r['fills']),1)
 def test_target_unfilled_then_stop_latches_until_capacity_returns(self):
  native=self.native();market=list(self.bundle.market)
  for i in [51,52,53]:market[i]=replace(market[i],open=D(100),close=D(100));native[i]['native_values'].update(open='100',close='100',high='101',low='99')
  native[51]['native_values']['volume']='1000';native[52]['native_values'].update(high='112',low='94')
  features=list(self.bundle.features)
  for i in [51,52,53]:features[i]=FeatureBar(features[i].session,Fraction(120))
  b=replace(self.bundle,market=tuple(market),features=tuple(features));r=_simulate(b,native,SCENARIOS[0],'TARGET_FIRST','NATIVE',override_session='never')
  self.assertEqual(r['trades'][0]['exit']['index'],53);self.assertEqual(r['trades'][0]['exit']['reason'],'pending_stop_market')
 def test_zero_volume_fails_dataset_before_strategy(self):
  native=self.native();native[51]['native_values']['volume']='0'
  with self.assertRaises(ValueError):_simulate(self.bundle,native,SCENARIOS[0],'STOP_FIRST','NATIVE',override_session='never')
 def test_hostile_decimal_context_arithmetic(self):
  from decimal import localcontext,Inexact,Rounded
  expected=stress_cost(self.bundle.terms,'2019-01-01',249,D('100.05'),SCENARIOS[0])
  with localcontext() as c:
   c.prec=2;c.Emin=0;c.Emax=0;c.traps[Inexact]=True;c.traps[Rounded]=True
   self.assertEqual(stress_cost(self.bundle.terms,'2019-01-01',249,D('100.05'),SCENARIOS[0]),expected);self.assertEqual(requested_quantity(100,1,SCENARIOS[0]),249)
 def test_low_overlay_changes_wholepath_not_native(self):
  native=self.native();native[51]['native_values'].update(high='101',low='99',close='100');market=list(self.bundle.market);market[51]=replace(market[51],close=D(100));market[52]=replace(market[52],close=D(100));native[52]['native_values'].update(open='100',high='101',low='94',close='100')
  # Remove bearish cross from synthetic signal prefix only, keeping source OPEN/CLOSE.
  features=list(self.bundle.features);features[51]=FeatureBar(features[51].session,Fraction(120));features[52]=FeatureBar(features[52].session,Fraction(120))
  b=replace(self.bundle,market=tuple(market),features=tuple(features));before=copy.deepcopy(native)
  a=_simulate(b,native,SCENARIOS[0],'STOP_FIRST','NATIVE',override_session=market[52].session,override_low='94');c=_simulate(b,native,SCENARIOS[0],'STOP_FIRST','ALTERNATE',override_session=market[52].session,override_low='96')
  self.assertEqual(native,before);self.assertNotEqual(a['fills'],c['fills'])

if __name__=='__main__':unittest.main()
