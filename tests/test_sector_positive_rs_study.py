from pathlib import Path
from decimal import Decimal as D,localcontext
from types import SimpleNamespace
import unittest,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.sector_positive_rs_study import filtered_admission
from backtests.verified_fee_kernel import simulate
from backtests.backtest_runtime import RuntimeRules
from backtests.execution_scenarios import SCENARIOS
from backtests.execution_terms import context
from backtests.exploratory_runner import audit_path

def base(qualified=True):return dict(reference=True,setup=qualified,reason='KNOWN_COVERAGE',source_session='2024-01-31',return_start='2024-01-01')
class SectorPositiveRSTests(unittest.TestCase):
 def test_positive_rs_permits_existing_setup(self):
  r=filtered_admission(base(),'2024-02-01',{'2024-01-01':'100','2024-01-31':'110'},{'2024-01-01':'100','2024-01-31':'105'});self.assertTrue(r['reference']);self.assertTrue(r['setup']);self.assertEqual(r['rs_class'],'RS_POSITIVE')
 def test_nonpositive_rs_blocks_only_new_book(self):
  r=filtered_admission(base(),'2024-02-01',{'2024-01-01':'100','2024-01-31':'101'},{'2024-01-01':'100','2024-01-31':'105'});self.assertTrue(r['reference']);self.assertFalse(r['setup'])
 def test_exact_equal_growth_is_not_positive(self):
  r=filtered_admission(base(),'2024-02-01',{'2024-01-01':'100','2024-01-31':'110'},{'2024-01-01':'200','2024-01-31':'220'});self.assertEqual(r['rs_class'],'RS_NONPOSITIVE');self.assertFalse(r['setup'])
 def test_unknown_endpoint_keeps_baseline_and_blocks_filter(self):
  r=filtered_admission(base(),'2024-02-01',{'2024-01-01':'100','2024-01-31':'110'},{'2024-01-01':'100'});self.assertTrue(r['reference']);self.assertFalse(r['setup']);self.assertEqual(r['rs_class'],'RS_UNKNOWN')
 def test_positive_rs_does_not_relax_other_gates(self):
  r=filtered_admission(base(False),'2024-02-01',{'2024-01-01':'100','2024-01-31':'110'},{'2024-01-01':'100','2024-01-31':'105'});self.assertFalse(r['reference']);self.assertFalse(r['setup'])
 def test_pre_entry_source_and_prior_return_start_required(self):
  with self.assertRaises(ValueError):filtered_admission(base(),'2024-01-31',{},{} )
  x=base();x['return_start']='2024-02-01'
  with self.assertRaises(ValueError):filtered_admission(x,'2024-02-01',{},{} )
 def test_sector_can_fall_but_outperform_more_negative_nifty(self):
  r=filtered_admission(base(),'2024-02-01',{'2024-01-01':'100','2024-01-31':'90'},{'2024-01-01':'100','2024-01-31':'80'});self.assertTrue(r['setup'])
 def test_actual_execution_can_accept_trade_absent_from_postfiltered_ledger(self):
  dates=['2026-12-01','2026-12-02','2026-12-03','2026-12-04'];rows=[];market=[]
  for i,day in enumerate(dates):
   rows.append(dict(session=day,native_values=dict(open='100',high='111' if i==3 else '101',low='99',close='100',volume='1000000')));market.append(SimpleNamespace(session=day,open=D(100),close=D(100)))
  bundle=SimpleNamespace(market=market,events=[],terms=(),decision_allowed=[False,True,True,True],dataset_origin='SYNTHETIC_KNOWN_ANSWER_ONLY');rules=RuntimeRules(dict(initial_cash='100000',allocation_notional='25000',stop_fraction='.05',target_fraction='.10'));scenario=next(s for s in SCENARIOS if s['id']=='CENTRAL')
  with localcontext(context()):
   a=simulate(bundle,rows,scenario,'STOP_FIRST','NATIVE',{},[None,'BUY','BUY',None],rules=rules,cost_profile=True);b=simulate(bundle,rows,scenario,'STOP_FIRST','NATIVE',{},[None,None,'BUY',None],rules=rules,cost_profile=True)
  audit_path(a);audit_path(b);self.assertEqual(len(a['trades']),1);self.assertEqual(len(b['trades']),1);self.assertEqual(a['trades'][0]['entry']['session'],dates[1]);self.assertEqual(b['trades'][0]['entry']['session'],dates[2]);self.assertFalse(any(t['entry']['session']==dates[2] for t in a['trades']))
if __name__=='__main__':unittest.main()
