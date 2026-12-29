from copy import deepcopy
import unittest
from backtests.stock_robustness import year_cluster_interval,annual_selection,exceeds_one,summary_rows

def trade(entry,exit,pnl):return dict(entry={'session':entry},exit={'session':exit},net_pnl=str(pnl))
class StockRobustnessTests(unittest.TestCase):
 def test_year_cluster_keeps_zero_years_and_pointwise_state(self):
  t=[trade('2010-01-01','2010-02-01',100),trade('2010-01-02','2010-02-02',-50)]
  r=year_cluster_interval(t,[2010,2011],symbol='X',arm='filtered')
  self.assertEqual(r['year_clusters'],2);self.assertEqual(r['zero_trade_observed_years'],1);self.assertGreater(r['bootstrap_undefined_replicates'],0)
  self.assertEqual(r['bootstrap_pf_q025'],'2');self.assertEqual(r['bootstrap_pf_q975'],'2')
 def test_no_losses_is_infinite_not_zero_or_finite_certainty(self):
  r=year_cluster_interval([trade('2010-01-01','2010-02-01',100)],[2010],symbol='X',arm='filtered')
  self.assertEqual(r['bootstrap_pf_q025'],'INF');self.assertEqual(r['bootstrap_no_loss_replicates'],500)
 def test_deterministic_seed_and_ordered_years(self):
  t=[trade('2010-01-01','2010-02-01',100),trade('2011-01-01','2011-02-01',-100)]
  a=year_cluster_interval(t,[2010,2011,2012],symbol='X',arm='filtered');b=year_cluster_interval(t[::-1],[2012,2011,2010],symbol='X',arm='filtered');self.assertEqual(a,b)
 def test_training_has_no_future_exit_leak(self):
  t=[trade('2010-01-01','2015-01-01',100)]*20+[trade('2015-01-01','2016-02-01',-10000)]
  row=annual_selection(t,symbol='X',arm='filtered')[0];self.assertTrue(row['selected_from_prior_history']);self.assertEqual(row['prior_closed_trades'],20);self.assertEqual(row['later_year_closed_trades'],0)
 def test_future_changes_do_not_change_earlier_membership(self):
  t=[trade('2010-01-01','2015-01-01',100)]*20
  a=annual_selection(t,symbol='X',arm='filtered');b=annual_selection(t+[trade('2025-01-01','2025-12-01',-100000)],symbol='X',arm='filtered')
  self.assertEqual([(r['selection_year'],r['selected_from_prior_history'],r['prior_profit_factor']) for r in a if r['selection_year']<2026],[(r['selection_year'],r['selected_from_prior_history'],r['prior_profit_factor']) for r in b if r['selection_year']<2026])
 def test_no_trade_cannot_be_candidate(self):
  r=annual_selection([],symbol='X',arm='filtered');self.assertFalse(any(x['selected_from_prior_history'] for x in r));self.assertFalse(exceeds_one(''));self.assertTrue(exceeds_one('INF'));self.assertFalse(exceeds_one('1'))
 def test_noncent_bootstrap_input_refused(self):
  with self.assertRaises(ValueError):year_cluster_interval([trade('2010-01-01','2010-02-01','1.001')],[2010],symbol='X',arm='filtered')
if __name__=='__main__':unittest.main()
