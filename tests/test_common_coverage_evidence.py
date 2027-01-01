from pathlib import Path
import sys,unittest
from decimal import Decimal as D,getcontext
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from consolidate_common_coverage import metrics,sample,parity

def trade(p,r,g,fees,s='A'):
 return dict(symbol=s,net_pnl=str(p),net_R=str(r),gross_R=str(g),charge_R=str(fees),gross_pnl=str(D(p)+10),holding_observations=3,exit_reason='target' if p>0 else 'stop')
class EvidenceTests(unittest.TestCase):
 def setUp(self):getcontext().prec=60;self.ts=[trade(100,1,D('1.1'),D('.1')),trade(-50,D('-.5'),D('-.4'),D('.1'))]
 def test_exact_net_pf_and_cost_arithmetic(self):
  x=metrics(self.ts,den=4);self.assertEqual(D(x['PF']),2);self.assertEqual(D(x['closed_net_pnl']),50);self.assertEqual(D(x['mean_net_R']),D('.25'));self.assertEqual(D(x['net_R_per_common_slot']),D('.125'));self.assertEqual(D(x['sum_gross_R_after_modeled_fills'])-D(x['sum_fee_R']),D(x['sum_net_R']))
 def test_zero_trade_slots_count_in_comparison_denominator(self):
  self.assertEqual(D(metrics(self.ts,den=2)['net_R_per_common_slot']),2*D(metrics(self.ts,den=4)['net_R_per_common_slot']))
 def test_no_closed_trades_not_fabricated_pf_or_expectancy(self):
  x=metrics([],den=3);self.assertEqual(x['PF'],'');self.assertEqual(x['mean_net_R'],'');self.assertEqual(x['net_R_per_common_slot'],'0')
 def test_no_known_coverage_not_zero_return(self):self.assertEqual(metrics([])['net_R_per_common_slot'],'')
 def test_aggregate_does_not_publish_pooled_pf(self):self.assertNotIn('PF',metrics(self.ts,den=4,individual=False))
 def test_open_and_claim_remain_distinct(self):
  x=metrics([],ps=[dict(outcome='OPEN_AT_RETAINED_END'),dict(outcome='UNRESOLVED_BOUNDARY')],den=1);self.assertEqual((x['open_entries'],x['unresolved_entries']),(1,1));self.assertEqual(x['closed_trades'],0)
 def test_no_loss_pf_is_explicit_infinite_not_finite_edge(self):self.assertEqual(metrics(self.ts[:1])['PF'],'INF')
 def test_stock_weighting_differs_from_trade_weighting(self):
  ts=[trade(100,1,1,0),trade(100,1,1,0),trade(-100,-1,-1,0,'B')];x=metrics(ts);self.assertEqual(D(x['equal_active_stock_mean_R']),0);self.assertEqual(D(x['mean_net_R']),D(1)/3)
 def test_replay_parity_rejects_different_coverage_or_financial_path(self):
  a=[dict(episode_id='e',window=['2020-01-01','2020-12-31'],paths={'CENTRAL':dict(daily_marks_sha256='a',trades=[],fills=[])})];b=[dict(episode_id='e',window=['2020-01-01','2020-12-31'],paths={'CENTRAL':dict(daily_marks_sha256='b',trades=[],fills=[])})]
  self.assertEqual(parity(a,a,'CENTRAL'),1)
  with self.assertRaises(AssertionError):parity(a,b,'CENTRAL')
 def test_sample_label_is_not_qualification(self):self.assertIn('NOT_AUTOMATIC_QUALIFICATION',sample(20));self.assertEqual(sample(0),'NONE');self.assertEqual(sample(3),'1_TO4')
if __name__=='__main__':unittest.main()
