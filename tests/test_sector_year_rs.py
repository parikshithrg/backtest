import sys,unittest
from pathlib import Path
from decimal import Decimal as D,getcontext
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyse_sector_year_rs import rs_values,attach
getcontext().prec=60
class SectorYearRSTests(unittest.TestCase):
 def test_ratio_rs_and_excess_pp_are_distinct(self):
  r=rs_values('100','110','100','105');self.assertEqual(r['rs_class'],'RS_POSITIVE');self.assertEqual(D(r['excess_return_pp']),5);self.assertLess(abs(D(r['relative_strength'])-D(1)/21),D('1e-55'))
 def test_relative_positive_need_not_mean_sector_rose(self):
  r=rs_values('100','90','100','80');self.assertEqual(r['rs_class'],'RS_POSITIVE');self.assertEqual(D(r['relative_strength']),D('.125'));self.assertLess(D(r['sector_return20']),0)
 def test_equal_relative_performance_is_nonpositive(self):
  self.assertEqual(rs_values('100','110','200','220')['rs_class'],'RS_NONPOSITIVE')
 def test_missing_exact_endpoint_unknown(self):
  r=rs_values('100','110',None,'105');self.assertEqual(r['rs_class'],'RS_UNKNOWN');self.assertEqual(r['relative_strength'],'')
 def test_invalid_price_cannot_be_labelled(self):
  with self.assertRaises(ValueError):rs_values('100','110','0','105')
 def test_source_on_or_after_entry_rejected(self):
  for day in ['2024-02-01','2024-02-02']:
   with self.assertRaises(AssertionError):attach({'sector':'X','entry':'2024-02-01'},{'source_session':day},{})
 def test_stock_leader_positive_sector_rs_implies_stock_positive_rs(self):
  r=rs_values('100','110','100','105');r['return_start']='2024-01-01';g=dict(source_session='2024-01-31',return_start='2024-01-01',stock_return='.12',sector_return='.10');t=attach({'sector':'X','entry':'2024-02-01'},g,{'X':{'2024-01-31':r}});self.assertTrue(t['stock_outperforms_nifty']);self.assertEqual(t['rs_class'],'RS_POSITIVE')
 def test_different_return_start_rejected(self):
  r=rs_values('100','110','100','105');r['return_start']='2024-01-02';g=dict(source_session='2024-01-31',return_start='2024-01-01',stock_return='.12',sector_return='.10')
  with self.assertRaises(AssertionError):attach({'sector':'X','entry':'2024-02-01'},g,{'X':{'2024-01-31':r}})
if __name__=='__main__':unittest.main()
