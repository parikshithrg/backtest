import unittest
from decimal import Decimal as D
from scripts.analyse_corrected_delivery_robustness import stats,pair_flags,later_stable,sample_flag

def trades(ps):return [dict(net_pnl=str(p),entry=dict(quantity=1,price='100',stop='95')) for p in ps]
class CorrectedDeliveryRobustnessTests(unittest.TestCase):
 def test_profit_and_sample_counts_are_separate(self):
  r=stats(trades([10,-9]));self.assertTrue(r['closed_profit']);self.assertEqual(r['PF'],'1.111111111111111111111111111');self.assertEqual(r['sample_flag'],'1_TO4')
 def test_single_winner_no_losses_is_tiny_and_not_omission_robust(self):
  r=stats(trades([10]));self.assertEqual(r['PF'],'INF');self.assertTrue(r['no_closed_loss']);self.assertEqual(r['net_after_omitting_best'],'0');self.assertFalse(r['positive_after_omitting_best'])
 def test_largest_winner_arithmetic_can_remove_profit(self):
  a=stats(trades([10,-9]));b=stats(trades([10,8,-2]));self.assertEqual(D(a['net_after_omitting_best']),-9);self.assertFalse(a['positive_after_omitting_best']);self.assertEqual(D(b['net_after_omitting_best']),6);self.assertTrue(b['positive_after_omitting_best'])
 def test_missing_later_cohort_is_not_success_or_loss(self):
  a=pair_flags(stats(trades([10])),stats(trades([9])));b=pair_flags(stats([]),stats([]));self.assertFalse(later_stable([a,b]));self.assertTrue(b['no_heavy_closed_evidence']);self.assertFalse(b['central_profit_lost_under_heavy'])
 def test_boundary_and_open_outcomes_stay_separate(self):
  c=stats(trades([10]),[dict(outcome='UNRESOLVED_BOUNDARY')]);h=stats(trades([9]),[dict(outcome='OPEN_AT_RETAINED_END')]);p=pair_flags(c,h);self.assertTrue(p['profit_both']);self.assertFalse(p['profit_both_without_boundary_claim']);self.assertEqual(c['filled_entries'],2);self.assertEqual(c['unresolved_entries'],1);self.assertEqual(h['open_entries'],1)
 def test_rupee_profit_can_disagree_with_mean_R(self):
  t=trades([10,-1]);t[0]['entry']['quantity']=200;r=stats(t);self.assertTrue(r['closed_profit']);self.assertFalse(r['positive_mean_R']);self.assertTrue(r['net_profit_R_disagreement'])
 def test_higher_slippage_nonprofit_is_flagged_without_tuning(self):
  a=pair_flags(stats(trades([10,-9])),stats(trades([8,-9])));self.assertTrue(a['central_profit_lost_under_heavy']);self.assertFalse(a['profit_both'])
 def test_sample_bins_do_not_silently_qualify_seventeen_trades(self):
  self.assertEqual([sample_flag(n) for n in [0,1,4,5,9,10,17,19,20]],['NO_CLOSED_TRADES','1_TO4','1_TO4','5_TO9','5_TO9','10_TO19','10_TO19','10_TO19','20_PLUS'])
