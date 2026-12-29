import unittest
try:
 import numpy as np
except ImportError:
 np=None
from backtests.research_chance import adjust,year_blocks,null_p
class ChanceTests(unittest.TestCase):
 def test_holm_bh(self):
  h,b=adjust([.01,.04,.03,1]);self.assertEqual(h,[.04,.09,.09,1]);self.assertEqual(b,[.04,.05333333333333334,.05333333333333334,1])
 def test_untested_denominator(self):
  h,_=adjust([.01]+[1.]*9);self.assertAlmostEqual(h[0],.1)
 @unittest.skipIf(np is None,'Optional numerical runtime unavailable')
 def test_null_zero(self):
  self.assertEqual(null_p(np.array([0.,0.]),np.array([[2,0],[0,2]])),1.)
 @unittest.skipIf(np is None,'Optional numerical runtime unavailable')
 def test_null_positive(self):
  self.assertEqual(null_p(np.array([1.,1.]),np.array([[2,0],[0,2]])),1/3)
 @unittest.skipIf(np is None,'Optional numerical runtime unavailable')
 def test_zero_year_and_exit_clock(self):
  t={'entry':{'session':'2018-12-31','price':'100','stop':'95','quantity':2},'exit':{'session':'2019-01-02'},'net_pnl':'5'}
  totals,counts=year_blocks([t],2018,2020);self.assertEqual(totals.tolist(),[0,.5,0]);self.assertEqual(counts.tolist(),[0,1,0])
 @unittest.skipIf(np is None,'Optional numerical runtime unavailable')
 def test_negative_risk_rejected(self):
  t={'entry':{'price':'100','stop':'100','quantity':2},'exit':{'session':'2019-01-02'},'net_pnl':'5'}
  with self.assertRaises(ValueError):year_blocks([t],2018,2020)
