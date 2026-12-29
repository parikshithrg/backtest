import unittest
from backtests.special_event_gates import reconstruction_inventory as gate

class SpecialEventTests(unittest.TestCase):
 def test_covered_lot(self):
  r=gate(200,'2020-03-16',covered_cohort_verified=True);self.assertEqual(r['locked_units']['numerator'],150);self.assertFalse(r['execution_admitted'])
 def test_no_threshold_inference(self):
  for q in (99,100,101,1000):self.assertEqual(gate(q,'2021-03-13')['state'],'REVIEW_HOLDER_COHORT_AND_THRESHOLD')
 def test_fractional_not_rounded(self):
  r=gate(101,'2021-03-13',covered_cohort_verified=True);self.assertEqual(r['locked_units'],dict(numerator=303,denominator=4));self.assertTrue(r['fractional_settlement_required'])
 def test_before_scheme(self):self.assertEqual(gate(200,'2020-03-12')['state'],'OUTSIDE_RECONSTRUCTION_PERIOD')
 def test_release_actual_start(self):
  self.assertEqual(gate(200,'2023-03-12')['state'],'REVIEW_HOLDER_COHORT_AND_THRESHOLD');r=gate(200,'2023-03-13');self.assertEqual(r['locked_units']['numerator'],0);self.assertFalse(r['unrelated_holding_restrictions_cleared'])
 def test_release_doesnt_create_historical_knowledge(self):self.assertFalse(gate(200,'2023-03-13')['contemporaneous_knowledge_certified'])
 def test_not_split(self):self.assertIsNone(gate(200,'2021-01-01')['ordinary_split_factor'])
 def test_invalid_units(self):
  for q in (True,-1,1.5):
   with self.assertRaises(ValueError):gate(q,'2021-01-01')
 def test_bad_date(self):
  with self.assertRaises(ValueError):gate(200,'2021-1-1')
