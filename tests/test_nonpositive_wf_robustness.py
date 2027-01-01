import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyse_nonpositive_wf import sensitivity

def t(p,y):return dict(net_pnl=str(p),gross_pnl=str(p),net_R=str(p/100),gross_R=str(p/100),charge_R='0',exit=f'{y}-06-01',exit_reason='intraday_target_limit' if p>0 else 'intraday_stop',exit_group='TARGET' if p>0 else 'STOP',holding_observations=2)
class RobustnessTests(unittest.TestCase):
 def test_single_win_is_not_omission_robust(self):
  r=sensitivity([t(100,2024)]);self.assertFalse(r['profit_after_best_winner_omitted']);self.assertFalse(r['leave_one_year_evaluable']);self.assertFalse(r['all_leave_one_exit_year_out_positive'])
 def test_two_wins_different_years_are_arithmetically_positive_but_tiny(self):
  r=sensitivity([t(100,2023),t(200,2024)]);self.assertTrue(r['profit_after_best_winner_omitted']);self.assertTrue(r['all_leave_one_exit_year_out_positive']);self.assertEqual(r['exit_year_clusters'],2)
 def test_best_winner_and_year_omission_can_erase_profit(self):
  r=sensitivity([t(300,2024),t(-100,2023),t(-100,2023)]);self.assertFalse(r['profit_after_best_winner_omitted']);self.assertFalse(r['all_leave_one_exit_year_out_positive'])
 def test_all_losses_have_no_positive_winner_to_omit(self):
  r=sensitivity([t(-100,2023),t(-200,2024)]);self.assertEqual(r['best_net_winner'],'');self.assertFalse(r['profit_after_best_winner_omitted'])
if __name__=='__main__':unittest.main()
