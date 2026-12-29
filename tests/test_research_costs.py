import unittest
from decimal import Decimal as D
from backtests.research_costs import evaluate,locked_mapping
from backtests.mean_reversion import prepared_episodes,adapter_config
from test_mean_reversion import packet,policy
class CostStressTests(unittest.TestCase):
    def test_frozen_permissions_block_entry_not_just_filter_trade(self):
        p=packet();pol=policy();pr,_=prepared_episodes(p,pol);pr=[(ep,b,a,{}) for ep,b,a in pr]
        rows,claims,eps=evaluate('ALPHA',p,pr,adapter_config(pol),'RSI2_PULLBACK','SELECTED',{'2019':False},'HEAVY')
        self.assertEqual(rows[0]['closed_trades'],0);self.assertEqual(eps[0]['paths']['HEAVY_STOP_FIRST_NATIVE']['fills'],[])
    def test_heavy_is_actual_execution_and_worsens_known_fixture(self):
        p=packet();pol=policy();pr,_=prepared_episodes(p,pol);pr=[(ep,b,a,{}) for ep,b,a in pr]
        c,_,ce=evaluate('ALPHA',p,pr,adapter_config(pol),'RSI2_PULLBACK','SHADOW',None,'CENTRAL');h,_,he=evaluate('ALPHA',p,pr,adapter_config(pol),'RSI2_PULLBACK','SHADOW',None,'HEAVY')
        ct=ce[0]['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades'][0];ht=he[0]['paths']['HEAVY_STOP_FIRST_NATIVE']['trades'][0]
        self.assertGreater(D(ht['entry']['price']),D(ct['entry']['price']));self.assertLess(D(ht['exit']['price']),D(ct['exit']['price']));self.assertLess(D(ht['net_pnl']),D(ct['net_pnl']))
    def test_selection_mapping_has_no_later_performance_dependency(self):
        self.assertEqual(locked_mapping([{'year':2020,'selected':True,'actual_policy_closed_net_pnl':'-999'},{'year':2021,'selected':False,'actual_policy_closed_net_pnl':'999'}]),{'2020':True,'2021':False})
