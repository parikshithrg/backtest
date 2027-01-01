import importlib.util
from pathlib import Path
from types import SimpleNamespace
from fractions import Fraction
from decimal import Decimal as D
import unittest

path=Path(__file__).resolve().parents[1]/'scripts/run_top10_marketcap.py'
spec=importlib.util.spec_from_file_location('top10',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def features(values):return [SimpleNamespace(forward_close=Fraction(v)) for v in values]
def bars(closes):return [dict(hi=D(11) if i<3 else D(max(11,v)),lo=D(9) if i<3 else D(min(9,v)),cl=D(v)) for i,v in enumerate(closes)]

class Top10Signals(unittest.TestCase):
 def test_channel_lagged_entry(self):
  a=m.close_channel(features([10]*20+[11,11]));self.assertEqual(a[21],'BUY');self.assertIsNone(a[20])
 def test_channel_strict_equality(self):
  self.assertFalse(any(m.close_channel(features([10]*30))))
 def test_channel_exit(self):
  a=m.close_channel(features([10]*20+[9,9]));self.assertEqual(a[21],'EXIT')
 def test_channel_future_invariance(self):
  a=m.close_channel(features([10]*20+[11,12,1,100]));b=m.close_channel(features([10]*20+[11,12,999,999]));self.assertEqual(a[:23],b[:23])
 def test_opening_range_long_next_bar(self):
  a=m.opening_range(bars([10,10,10,12,12]));self.assertEqual(a[4],'LONG');self.assertTrue(all(x is None for x in a[:4]))
 def test_opening_range_short_next_bar(self):
  self.assertEqual(m.opening_range(bars([10,10,10,8,8]))[4],'SHORT')
 def test_opening_range_no_repeated_level_entry(self):
  a=m.opening_range(bars([10,10,10,12,13,13]));self.assertEqual(a[4],'LONG');self.assertIsNone(a[5])
 def test_opening_range_fixed_not_expanding(self):
  a=m.opening_range(bars([10,10,10,12,10,12,12]));self.assertEqual(a[4],'LONG');self.assertEqual(a[6],'LONG')
 def test_opening_range_future_invariance(self):
  a=m.opening_range(bars([10,10,10,12,9,8]));b=m.opening_range(bars([10,10,10,12,900,800]));self.assertEqual(a[:5],b[:5])
 def test_jio_not_aliased_to_jiofin(self):
  p=m.load(m.OUT/'analysis_plan.json');primary=p['ranking']['rows'][:10];self.assertEqual(len(primary),10);self.assertNotIn('JIOFIN',[r['symbol'] for r in primary]);self.assertEqual(p['ranking']['rows'][10]['scope'],'SUPPLEMENTAL_NEXT_AVAILABLE_NOT_REPLACEMENT')

if __name__=='__main__':unittest.main()
