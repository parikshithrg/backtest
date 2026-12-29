import unittest
from backtests.matched_boundary_terms import classify_terms

class MatchedBoundaryTermsTest(unittest.TestCase):
 def setUp(self):self.case=dict(symbol='ABC',old_isin='OLD',new_isin='NEW',previous_native_date='2020-01-01',new_native_date='2020-01-02')
 def event(self,subject,**kw):return dict(raw_api_row=dict(symbol='ABC',exDate='02-Jan-2020',subject=subject,**kw),native_row_verified=True)
 def test_literal_split(self):
  r=classify_terms(self.case,[self.event('Face Value Split - From Rs 10/- Per Share To Re 1/- Per Share')]);self.assertEqual(r['declared_split_units_per_old_unit'],dict(numerator=10,denominator=1));self.assertFalse(r['backtesting_admitted']);self.assertEqual(r['primary_implementation_check'],'REVIEW')
 def test_compound_not_assumed(self):
  r=classify_terms(self.case,[self.event('Face Value Split - From Rs 2/- Per Share To Re 1/- Per Share'),self.event('Bonus 4:1')]);self.assertEqual(r['state'],'REVIEW_COMPOUND_BONUS_DENOMINATION');self.assertIsNone(r['canonical_combined_units_per_old_unit'])
 def test_conflict_retained(self):
  r=classify_terms(self.case,[self.event('Face Value Split - From Rs 10/- Per Share To Rs 2/- Per Share'),self.event('Face Value Split - From Rs 10/- Per Share To Rs 5/- Per Share')]);self.assertEqual(r['state'],'REVIEW_CONFLICTING_DECLARED_TERMS')
 def test_fractional_split(self):
  r=classify_terms(self.case,[self.event('Face Value Split - From Rs 5/- Per Share To Rs 2/- Per Share')]);self.assertTrue(r['whole_old_unit_fraction_possible']);self.assertEqual(r['declared_split_units_per_old_unit'],dict(numerator=5,denominator=2))
 def test_native_unverified_rejected(self):
  e=self.event('Bonus 1:1');e['native_row_verified']=False
  with self.assertRaises(ValueError):classify_terms(self.case,[e])
 def test_ex_date_not_shifted(self):
  e=self.event('Bonus 1:1');e['raw_api_row']['exDate']='01-Jan-2020'
  with self.assertRaises(ValueError):classify_terms(self.case,[e])
 def test_current_faceval_not_terms(self):
  r=classify_terms(self.case,[self.event('Face Value Split',faceVal='1')]);self.assertEqual(r['state'],'REVIEW_UNPARSED_UNIT_TERMS');self.assertIsNone(r['declared_split_units_per_old_unit'])
 def test_issuer_exact(self):
  e=self.event('Bonus 1:1');e['raw_api_row']['symbol']='OTHER'
  with self.assertRaises(ValueError):classify_terms(self.case,[e])
