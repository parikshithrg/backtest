import unittest
from backtests.boundary_direct_evidence import explicit_terms,reconcile_case
class DirectBoundaryTests(unittest.TestCase):
 def case(self):return dict(symbol='TEST',old_isin='INE002A01018',new_isin='INE208C01025',previous_native_date='2021-10-07',new_native_date='2021-10-08')
 def row(self,d,subject='Face Value Split From Rs.10/- To Rs.2/-',kinds=('split',),symbol='TEST'):
  return dict(ex_date=d,kinds=list(kinds),source_sha256='a'*64,source_row_number=1,raw_api_row=dict(symbol=symbol,isin=None,subject=subject))
 def test_exact_left_preserved_separately_without_shift(self):
  x=reconcile_case(self.case(),[self.row('2021-10-07')]);self.assertEqual(x['status'],'EXACT_PREVIOUS_NATIVE_DATE_UNIT_EVENT_CANDIDATE');self.assertFalse(x['exact_interval_unit_candidates']);self.assertFalse(x['ex_dates_shifted'])
 def test_inside_and_nearby_are_distinct(self):
  self.assertEqual(reconcile_case(self.case(),[self.row('2021-10-08')])['status'],'DIRECT_INTERVAL_UNIT_EVENT_CANDIDATE');x=reconcile_case(self.case(),[self.row('2021-10-06')]);self.assertEqual(x['status'],'NEARBY_UNIT_EVENT_REVIEW_ONLY');self.assertFalse(x['supported_candidate_has_explicit_terms'])
 def test_dividend_and_spl_dividend_never_close_unit_boundary(self):
  for subject in ['Dividend Rs2/-','Spl Dividend Rs5 To Rs3']:
   x=reconcile_case(self.case(),[self.row('2021-10-07',subject,('dividend',))]);self.assertEqual(x['status'],'NO_DIRECT_UNIT_EVENT_CANDIDATE')
 def test_exact_identity_no_name_guessing(self):
  self.assertEqual(reconcile_case(self.case(),[self.row('2021-10-07',symbol='OTHER')])['status'],'NO_DIRECT_UNIT_EVENT_CANDIDATE')
 def test_explicit_fraction_and_abbreviation(self):
  for s in ['Face Value Split (Sub-Division) - From Rs5/- Per Share To Rs2/- Per Share','Fv Splt Frm Rs5 To Rs2']:
   self.assertEqual(explicit_terms(s)[0]['declared_new_units_per_old_unit'],dict(numerator=5,denominator=2))
 def test_combined_terms_do_not_invent_total_factor(self):
  x=reconcile_case(self.case(),[self.row('2021-10-07','Bonus 1:1 / Face Value Split From Rs10 To Rs2',('bonus','split'))]);self.assertTrue(x['combined_terms_need_sequence_review']);self.assertNotIn('total_factor',x)
 def test_conflicting_terms_not_resolved(self):
  x=reconcile_case(self.case(),[self.row('2021-10-07'),self.row('2021-10-07','Face Value Split From Rs10 To Rs5')]);self.assertTrue(x['conflicting_explicit_term_variants'])
 def test_faceval_or_naked_ratio_not_terms(self):
  self.assertEqual(explicit_terms('Face Value Rs10; Dividend 1:1'),[]);self.assertEqual(explicit_terms('Bonus 1:0'),[])
 def test_reversed_boundary_rejected(self):
  c=self.case();c['new_native_date']='2021-10-06'
  with self.assertRaises(ValueError):reconcile_case(c,[])

 def test_orthogonal_separate_bonus_and_split_are_not_conflicting(self):
  x=reconcile_case(self.case(),[self.row('2021-10-07'),self.row('2021-10-07','Bonus 1:1',('bonus',))]);self.assertFalse(x['conflicting_explicit_term_variants']);self.assertTrue(x['combined_terms_need_sequence_review'])
