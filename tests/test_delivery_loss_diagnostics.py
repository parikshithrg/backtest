import unittest
from decimal import Decimal as D
from scripts.analyse_delivery_losses import stats,excursion,period_of,duration_bin,lead_bin,distance_bin,gap_bin

def closed(**kw):
 r=dict(outcome='STOP',net_R=D('-.2'),gross_R=D('.1'),charge_R=D('.3'),net_pnl=D(-10),gross_pnl=D(5),model_charges=D(15),quote_to_fill_shortfall_R=D('.05'),held_intervals=2,gross_win_flipped_to_net_loss=True,zero_gross_to_net_loss=False,same_day_exit=False,gross_loss_gt1R=False,mfe_pre_exit_R=D('.5'),cross_cohort_exit=False)
 r.update(kw);return r
class DeliveryLossDiagnosticTests(unittest.TestCase):
 def test_censored_entries_are_not_converted_to_losses_or_dropped(self):
  r=stats([closed(),dict(outcome='UNRESOLVED_BOUNDARY',net_R=None)])
  self.assertEqual((r['filled_entries'],r['closed_trades'],r['losses'],r['unresolved_entries']),(2,1,1,1));self.assertEqual(r['mean_net_R'],D('-.2'));self.assertEqual(r['model_charges'],15)
 def test_cost_flipped_win_is_separate_from_price_loss(self):
  r=stats([closed(),closed(net_pnl=D(-20),gross_pnl=D(-5),net_R=D('-.4'),gross_R=D('-.1'),gross_win_flipped_to_net_loss=False)])
  self.assertEqual(r['cost_flipped_gross_wins'],1);self.assertEqual(r['gross_pnl']-r['model_charges'],r['net_pnl']);self.assertEqual(r['mean_net_R'],D('-.3'))
 def test_entry_cohort_uses_entry_date_not_exit_date(self):
  cohorts={'EARLY':['2000-01-01','2015-12-31'],'LATER':['2016-01-01','2019-12-31']}
  self.assertEqual(period_of('2015-12-31',cohorts),'EARLY');self.assertEqual(period_of('2016-01-01',cohorts),'LATER')
 def test_excursion_excludes_exit_day_unknown_intrabar_order(self):
  t=dict(entry=dict(session='2020-01-01',quantity=1,price='100',stop='95'),exit=dict(session='2020-01-02'));ep=dict(events=[],rows=[dict(session='2020-01-01',native_values=dict(high='102',low='99')),dict(session='2020-01-02',native_values=dict(high='300',low='50'))]);r=excursion(t,ep)
  self.assertEqual(r['mfe_pre_exit_R'],D('.4'));self.assertEqual(r['mae_pre_exit_R'],D('.2'));t['exit']['session']='2020-01-01';self.assertIsNone(excursion(t,ep)['mfe_pre_exit_R'])
 def test_integer_bonus_does_not_create_false_adverse_excursion(self):
  t=dict(entry=dict(session='2020-01-01',quantity=1,price='100',stop='95'),exit=dict(session='2020-01-03'));ep=dict(events=[dict(effective_on='2020-01-02',multiplier=2)],rows=[dict(session='2020-01-01',native_values=dict(high='100',low='100')),dict(session='2020-01-02',native_values=dict(high='52',low='49')),dict(session='2020-01-03',native_values=dict(high='99',low='1'))]);r=excursion(t,ep);self.assertEqual(r['mfe_pre_exit_R'],D('.8'));self.assertEqual(r['mae_pre_exit_R'],D('.4'))
 def test_predeclared_diagnostic_bin_boundaries(self):
  self.assertEqual([duration_bin(x) for x in [0,5,6,20,21,None]],['0-5','0-5','6-20','6-20','21+','CENSORED']);self.assertEqual(lead_bin(D(5)),'0_TO_5_PP');self.assertEqual(lead_bin(D(0)),'NOT_LEADER');self.assertEqual(distance_bin(D(2)),'LE2_PCT');self.assertEqual(gap_bin(D(-1)),'MINUS1_TO1_PCT')
