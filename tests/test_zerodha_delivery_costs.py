from pathlib import Path
from decimal import Decimal as D,localcontext
from types import SimpleNamespace
import json,unittest
from backtests.zerodha_delivery_costs import fill_fee,calculator_quote
from backtests.verified_fee_kernel import simulate
from backtests.product_independent import simulate as legacy
from backtests.backtest_runtime import RuntimeRules
from backtests.execution_scenarios import SCENARIOS
from backtests.execution_terms import context
from backtests.exploratory_runner import audit_path
ROOT=Path(__file__).resolve().parents[1]
def fixture(same_day):
 dates=['2026-12-01','2026-12-02','2026-12-03'];rows=[];market=[]
 for i,day in enumerate(dates):
  op=D(100);cl=D(110) if i==2 else D(100);hi=D(115) if i==2 or same_day and i==1 else D(101)
  rows.append(dict(session=day,native_values=dict(open=str(op),high=str(hi),low='99',close=str(cl),volume='1000000')));market.append(SimpleNamespace(session=day,open=op,close=cl))
 b=SimpleNamespace(market=market,events=[],terms=(),decision_allowed=[False,True,True],dataset_origin='SYNTHETIC')
 rules=RuntimeRules(dict(initial_cash='100000',allocation_notional='25000',stop_fraction='.05',target_fraction='.10'))
 return b,rows,[None,'BUY',None],rules
class ZerodhaDeliveryCostsTests(unittest.TestCase):
 def test_all_six_live_calculator_examples_component_by_component(self):
  data=json.loads((ROOT/'data/fixtures/zerodha_calculator_current_examples.json').read_text())
  for f in data['live_browser_examples']:
   q=calculator_quote(f['buy'],f['sell'],f['q'],intraday=f['kind']=='INTRADAY')
   for k in ['brokerage','STT','exchange','GST','SEBI','stamp','total_excluding_DP']:self.assertEqual(q[k],D(f[k]),(f,k,q[k]))
 def test_dp_is_sell_delivery_only_and_gst_is_not_double_charged(self):
  a=fill_fee('buy',25,'1000');b=fill_fee('sell',25,'1000');c=fill_fee('sell',25,'1000',intraday=True)
  self.assertEqual(a['DP_base'],0);self.assertEqual(b['DP_base']+b['GST_DP'],D('15.34'));self.assertEqual(c['DP_base']+c['GST_DP'],0);self.assertEqual(a['total']+b['total'],D('71.22'))
 def test_intraday_order_cap_and_sell_only_stt(self):
  a=fill_fee('buy',1000,'1000',intraday=True);b=fill_fee('sell',1000,'1000',intraday=True)
  self.assertEqual(a['brokerage'],20);self.assertEqual(a['STT'],0);self.assertEqual(b['STT'],250)
 def test_current_nse_total_contains_ipft_once(self):
  a=fill_fee('buy',100000,'1000');self.assertEqual(a['NSE_transaction']+a['NSE_IPFT'],3070)
 def test_bill_day_and_calculator_aggregate_rounding_difference_is_visible(self):
  q=calculator_quote('1019.6','1019.6',25);a=fill_fee('buy',25,'1019.6');b=fill_fee('sell',25,'1019.6');self.assertEqual(q['total_excluding_DP']+q['DP_extra']-a['total']-b['total'],D('.98'))
 def test_invalid_inputs_fail(self):
  for side,q,price in [('bad',1,100),('buy',0,100),('buy',1,'NaN'),('buy',1,0)]:
   with self.assertRaises(ValueError):fill_fee(side,q,price)
 def test_default_adapter_is_exact_legacy_execution(self):
  b,n,a,r=fixture(False)
  with localcontext(context()):self.assertEqual(simulate(b,n,SCENARIOS[1],'STOP_FIRST','NATIVE',{},a,rules=r),legacy(b,n,SCENARIOS[1],'STOP_FIRST','NATIVE',{},a,rules=r))
 def test_same_day_cnc_reclassifies_buy_sell_and_preserves_accounting(self):
  b,n,a,r=fixture(True)
  with localcontext(context()):
   result=simulate(b,n,SCENARIOS[1],'STOP_FIRST','NATIVE',{},a,rules=r,cost_profile=True);audit_path(result)
   t=result['trades'][0];self.assertTrue(t['same_day_exit']);self.assertEqual(t['entry']['costs']['classification'],'INTRADAY_NETTED');self.assertEqual(t['exit']['costs']['DP_base'],0);self.assertIn('provisional_delivery_costs',t['entry'])
 def test_overnight_sale_has_dp_and_same_legacy_fills(self):
  b,n,a,r=fixture(False)
  with localcontext(context()):
   new=simulate(b,n,SCENARIOS[1],'STOP_FIRST','NATIVE',{},a,rules=r,cost_profile=True);old=legacy(b,n,SCENARIOS[1],'STOP_FIRST','NATIVE',{},a,rules=r);audit_path(new)
   self.assertEqual([(x['session'],x['side'],x['quantity'],x['price']) for x in new['fills']],[(x['session'],x['side'],x['quantity'],x['price']) for x in old['fills']]);self.assertEqual(new['trades'][0]['exit']['costs']['DP_base'],13)
 def test_published_fees_do_not_depend_on_legacy_reserve(self):
  b,n,a,r=fixture(False)
  with localcontext(context()):
   x=simulate(b,n,SCENARIOS[1],'STOP_FIRST','NATIVE',{},a,rules=r,cost_profile=True)
   self.assertTrue(x['legacy_reserve_ignored']);self.assertNotIn('residual_model_reserve',x['fills'][0]['costs'])
