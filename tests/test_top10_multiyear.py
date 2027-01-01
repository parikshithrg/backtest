from pathlib import Path
import importlib.util,unittest
from decimal import Decimal as D
path=Path(__file__).resolve().parents[1]/'scripts/analyse_top10_multiyear.py'
spec=importlib.util.spec_from_file_location('multi',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def row(n,net,gain,loss):return dict(closed_trades=str(n),net_profit_INR=str(net),closed_gains_INR=str(gain),closed_losses_INR=str(loss),observed_source_sessions='200',coverage_state='CONDITIONAL_OBSERVED_COVERAGE')
def periods(early=10,recent=10):return {(p,c):{'closed_trades':2,'net_profit_INR':str(early if p=='EARLIER' else recent)} for p in ['EARLIER','RECENT'] for c in ['CENTRAL','HEAVY']}
class MultiyearDefinitions(unittest.TestCase):
 def test_period_pf_uses_gains_losses_not_average(self):
  x=m.period_metrics([row(2,9,10,1),row(2,-8,1,9)]);self.assertEqual(D(x['profit_factor']),D('1.1'));self.assertEqual(x['closed_trades'],4);self.assertEqual(x['net_profit_INR'],'1')
 def test_missing_not_zero(self):
  r=row('','','','');r['coverage_state']='NO_RETAINED_SOURCE_OBSERVATIONS';x=m.period_metrics([r]);self.assertEqual(x['closed_trades'],'');self.assertEqual(x['net_profit_INR'],'')
 def test_no_trades_not_positive(self):self.assertFalse(m.positive({'closed_trades':0,'net_profit_INR':'100'}))
 def test_break_even_not_positive(self):self.assertEqual(m.year_state(row(2,1,2,1),row(2,0,1,1)),'ZERO_OR_COST_SENSITIVE')
 def test_heavy_loss_rejects_year(self):self.assertEqual(m.year_state(row(2,2,3,1),row(2,-1,1,2)),'ZERO_OR_COST_SENSITIVE')
 def test_one_year_is_not_multiple(self):self.assertFalse(m.classify(periods(),[2024])['multiple_profitable_years_both'])
 def test_two_years_single_recent_not_repeatable(self):
  r=m.classify(periods(),[2020,2024]);self.assertTrue(r['positive_earlier_and_recent_both']);self.assertFalse(r['recent_multi_year_repeatability'])
 def test_two_recent_positive_years(self):self.assertTrue(m.classify(periods(),[2020,2024,2026])['recent_multi_year_repeatability'])
 def test_recent_aggregate_loss_blocks_continuity(self):self.assertFalse(m.classify(periods(recent=-1),[2020,2024,2026])['positive_earlier_and_recent_both'])
 def test_all_three_recent_years(self):self.assertTrue(m.classify(periods(),[2024,2025,2026])['all_2024_2025_2026_positive_both'])
 def test_missing_heavy_period_blocks_continuity(self):
  p=periods();p['RECENT','HEAVY']={'closed_trades':'','net_profit_INR':''};self.assertFalse(m.classify(p,[2020,2024,2026])['positive_earlier_and_recent_both'])
 def test_nineteen_flagged_twenty_not_validation(self):
  self.assertEqual(m.period_metrics([row(19,1,2,1)])['sample_flag'],'SMALL_SAMPLE_LT20');self.assertEqual(m.period_metrics([row(20,1,2,1)])['sample_flag'],'20_PLUS_NOT_VALIDATION')
if __name__=='__main__':unittest.main()
