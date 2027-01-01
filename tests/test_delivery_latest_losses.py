import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyse_delivery_latest_losses import aggregate,group_reason,flag

def trade(net,gross,reason='intraday_stop',duration=2):
 return dict(net_pnl=str(net),gross_pnl=str(gross),net_R=str(net/100),gross_R=str(gross/100),charge_R=str((gross-net)/100),exit_reason=reason,exit_group=group_reason(reason),holding_observations=duration)
class LatestLossTests(unittest.TestCase):
 def test_no_trades_is_missing_not_zero_expectancy(self):
  r=aggregate([]);self.assertEqual(r['closed_trades'],0);self.assertEqual(r['mean_net_R'],'');self.assertEqual(r['PF'],'');self.assertEqual(r['sample_flag'],'NO_CLOSED_TRADES')
 def test_gross_price_loss_separate_from_cost_flip(self):
  r=aggregate([trade(-110,-100),trade(-5,5,'SMA_sticky_exit')]);self.assertEqual(r['gross_losers'],1);self.assertEqual(r['gross_winners_turned_net_losses'],1);self.assertEqual(r['net_losers'],2)
 def test_exit_classes_keep_gap_and_deferred_stop(self):
  r=aggregate([trade(-110,-100,'opening_gap_stop'),trade(-110,-100,'pending_stop_market'),trade(190,200,'intraday_target_limit'),trade(30,40,'SMA_sticky_exit')]);self.assertEqual((r['stops'],r['targets'],r['trend_exits']),(2,1,1));self.assertEqual((r['opening_gap_stops'],r['pending_stop_markets']),(1,1))
 def test_fast_stop_uses_observed_intervals_inclusive(self):
  r=aggregate([trade(-110,-100,duration=5),trade(-110,-100,duration=6),trade(190,200,'intraday_target_limit',1)]);self.assertEqual(r['fast_stops'],1)
 def test_pending_not_assigned_profit_or_denominator(self):
  r=aggregate([trade(190,200,'intraday_target_limit')],[{'outcome':'OPEN_AT_RETAINED_END'},{'outcome':'UNRESOLVED_BOUNDARY'}]);self.assertEqual((r['filled_entries'],r['closed_trades'],r['open_entries'],r['unresolved_entries']),(3,1,1,1));self.assertEqual(r['net_win_pct'],'100')
 def test_positive_mean_R_need_not_be_rupee_profit(self):
  a=trade(100,110,'intraday_target_limit');b=trade(-200,-180);a['net_R']='2';b['net_R']='-1';r=aggregate([a,b]);self.assertGreater(float(r['mean_net_R']),0);self.assertLess(float(r['net_pnl']),0)
 def test_no_loss_tiny_sample_keeps_count(self):
  r=aggregate([trade(190,200,'intraday_target_limit')]);self.assertEqual(r['PF'],'INF');self.assertEqual(r['sample_flag'],'1_TO4');self.assertEqual(r['closed_trades'],1)
 def test_sample_bins_do_not_qualify_sparse_stocks(self):
  self.assertEqual([flag(n) for n in [0,1,4,5,9,10,19,20]],['NO_CLOSED_TRADES','1_TO4','1_TO4','5_TO9','5_TO9','10_TO19','10_TO19','20_PLUS'])
if __name__=='__main__':unittest.main()
