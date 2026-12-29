import unittest
from backtests.unit_boundary_reconciliation import boundary_id,resolve_boundary,resolution_key

class BoundaryResolutionTests(unittest.TestCase):
 def fixtures(self):
  c=dict(symbol='TEST',old_isin='OLD',new_isin='NEW',previous_native_date='2020-01-02',new_native_date='2020-01-03');key=boundary_id(c)
  return c,dict(case_id=key),dict(case_id=key,native_boundary_context_matches=True),dict(case_id=key)
 def test_left_endpoint_event_does_not_move_native_identifier_date(self):
  c,d,a,s=self.fixtures();d['exact_previous_native_date_unit_candidates']=[dict(ex_date='2020-01-02',explicit_terms=[dict(kind='split',terms_as_printed='split from 10 to 2')])];r=resolve_boundary(c,d,a,s)
  self.assertTrue(r['source_event_evidence_located']);self.assertEqual(r['source_event_dates'],['2020-01-02']);self.assertEqual(r['first_new_native_isin_date'],'2020-01-03');self.assertFalse(r['ratio_factors_applied']);self.assertIn('normalized_term_fragment',r['unit_event_candidates'][0]['explicit_terms'][0])
 def test_nearby_event_is_never_promoted_or_shifted(self):
  c,d,a,s=self.fixtures();d['nearby_unit_candidates_review_only']=[dict(ex_date='2020-01-01',explicit_terms=[dict(kind='split')])];r=resolve_boundary(c,d,a,s);self.assertFalse(r['source_event_evidence_located']);self.assertEqual(r['source_event_dates'],[])
 def test_primary_non_split_identifier_notice_has_no_factor(self):
  c,d,a,s=self.fixtures();s['primary_boundary_evidence']=dict(new_isin='NEW',dealing_effective_on='2020-01-03',source_sha256='a'*64,split_factor=None);r=resolve_boundary(c,d,a,s);self.assertTrue(r['source_event_evidence_located']);self.assertEqual(r['source_event_dates'],[]);self.assertFalse(r['backtesting_admitted'])
 def test_wrong_native_context_or_isin_is_rejected(self):
  c,d,a,s=self.fixtures();a['native_boundary_context_matches']=False
  with self.assertRaises(ValueError):resolve_boundary(c,d,a,s)
  a['native_boundary_context_matches']=True;s['primary_boundary_evidence']=dict(new_isin='OTHER')
  with self.assertRaises(ValueError):resolve_boundary(c,d,a,s)
 def test_conflicting_terms_do_not_become_resolution(self):
  c,d,a,s=self.fixtures();d.update(conflicting_explicit_term_variants=True,exact_previous_native_date_unit_candidates=[dict(ex_date='2020-01-02',explicit_terms=[dict(kind='split')])]);self.assertFalse(resolve_boundary(c,d,a,s)['source_event_evidence_located'])
 def test_compound_order_review_survives_event_match(self):
  c,d,a,s=self.fixtures();d.update(combined_terms_need_sequence_review=True,exact_previous_native_date_unit_candidates=[dict(ex_date='2020-01-02',explicit_terms=[dict(kind='split'),dict(kind='bonus')])]);r=resolve_boundary(c,d,a,s);self.assertTrue(r['compound_terms_sequence_review']);self.assertFalse(r['economic_continuity_certified'])
 def test_wrong_date_in_candidate_is_rejected(self):
  c,d,a,s=self.fixtures();d['exact_previous_native_date_unit_candidates']=[dict(ex_date='2020-01-01')]
  with self.assertRaises(ValueError):resolve_boundary(c,d,a,s)
 def test_dependency_key_changes_for_date_or_evidence(self):
  c,d,a,s=self.fixtures();key=resolution_key(c,d,a,s,'v1');self.assertNotEqual(key,resolution_key(c,d,a,s,'v2'));s['extra_source']='b';self.assertNotEqual(key,resolution_key(c,d,a,s,'v1'))
