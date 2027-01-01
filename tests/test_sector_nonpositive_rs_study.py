from pathlib import Path
import unittest,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.sector_nonpositive_rs_study import filtered_admission

def base(qualified=True):return dict(reference=True,setup=qualified,reason='KNOWN_COVERAGE',source_session='2024-01-31',return_start='2024-01-01')
def calc(end,nifty_end,qualified=True):return filtered_admission(base(qualified),'2024-02-01',{'2024-01-01':'100','2024-01-31':end},{'2024-01-01':'100','2024-01-31':nifty_end})
class NonpositiveRSTests(unittest.TestCase):
 def test_underperformance_qualifies(self):
  r=calc('101','105');self.assertTrue(r['reference']);self.assertTrue(r['setup']);self.assertEqual(r['rs_class'],'RS_NONPOSITIVE')
 def test_positive_rs_rejected_only_by_filtered_book(self):
  r=calc('110','105');self.assertTrue(r['reference']);self.assertFalse(r['setup']);self.assertEqual(r['rs_class'],'RS_POSITIVE')
 def test_exact_equality_qualifies(self):
  r=filtered_admission(base(),'2024-02-01',{'2024-01-01':'100','2024-01-31':'110'},{'2024-01-01':'200','2024-01-31':'220'});self.assertTrue(r['setup']);self.assertEqual(r['rs_class'],'RS_NONPOSITIVE')
 def test_unknown_is_not_nonpositive(self):
  r=filtered_admission(base(),'2024-02-01',{'2024-01-01':'100','2024-01-31':'110'},{'2024-01-01':'100'});self.assertTrue(r['reference']);self.assertFalse(r['setup']);self.assertEqual(r['rs_class'],'RS_UNKNOWN')
 def test_other_gates_not_relaxed(self):
  r=calc('101','105',False);self.assertFalse(r['reference']);self.assertFalse(r['setup'])
 def test_source_strictly_before_entry(self):
  with self.assertRaises(ValueError):filtered_admission(base(),'2024-01-31',{},{} )
 def test_start_must_precede_source(self):
  x=base();x['return_start']='2024-02-01'
  with self.assertRaises(ValueError):filtered_admission(x,'2024-02-01',{},{} )
 def test_absolute_fall_can_still_be_positive_relative_and_rejected(self):
  r=calc('90','80');self.assertFalse(r['setup']);self.assertEqual(r['rs_class'],'RS_POSITIVE')
 def test_nonpositive_price_rejected(self):
  with self.assertRaises(ValueError):calc('0','105')
if __name__=='__main__':unittest.main()
