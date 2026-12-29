import unittest
from copy import deepcopy
from backtests.research_shared import selected_on
from backtests.product_shared import simulate_instruments
from test_shared_capital import instrument
from test_product_shared import config
class ResearchSharedTests(unittest.TestCase):
 def test_annual_admission_uses_exact_year(self):
  rows=[dict(year=2016,selected=True),dict(year=2017,selected=False)]
  self.assertTrue(selected_on(rows,'2016'));self.assertFalse(selected_on(rows,'2017'));self.assertFalse(selected_on(rows,'2015'))
 def test_shared_priority_changes_competing_admission_without_new_cash(self):
  stocks={s:instrument() for s in 'AB'};c=config(regime='NONE',max_positions=1)
  a=simulate_instruments(deepcopy(stocks),'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=c)
  b=simulate_instruments(deepcopy(stocks),'control','CENTRAL','STOP_FIRST','SYMBOL_DESC',config=c)
  self.assertEqual(a['fills'][0]['symbol'],'A');self.assertEqual(b['fills'][0]['symbol'],'B')
  self.assertEqual(a['initial_cash'],'100000');self.assertTrue(all(m['occupied_slots']<=1 for m in a['marks']))
