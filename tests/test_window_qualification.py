from copy import deepcopy
import unittest
from backtests.window_qualification import combine_window
class WindowQualificationTests(unittest.TestCase):
 def fixture(self):
  q=dict(window_id='w',symbol='TEST',observed_from='2011-01-01',observed_to='2012-01-01',observations=100)
  ident=dict(q,native_vector_sha256='a',observed_native_label_state='PASS_SOURCE_OBSERVED_IDENTITY_INPUTS',mandatory_claim_completeness='REVIEW',economic_legal_continuity='REVIEW',historical_information_availability='REVIEW')
  event=dict(q,unresolved_recorded_event_ids=[],same_date_unit_sequence_review=[],direct_integer_events=1,issuer_compound_terms=0)
  exe=dict(window_id='w',symbol='TEST',window=['2011-01-01','2012-01-01'],observations=100,source_row_manifest_sha256='a',raw_OHLC_volume_component='PASS',exact_source_window_binding='PASS',fixed_model_reference_date_coverage='PASS',conditional_observed_clock_component='PASS')
  bench=dict(q,past_only_Nifty50_prefix_available=True);return [q,ident,event,exe,bench]
 def test_component_passes_do_not_issue_admission(self):
  x=combine_window(*self.fixture());self.assertFalse(x['execution_admitted']);self.assertIn('mandatory_claim_coverage',x['unresolved_components']);self.assertEqual(x['components']['recorded_event_terms'],'PASS')
 def test_unknown_or_policy_event_keeps_review(self):
  f=self.fixture();f[2]['unresolved_recorded_event_ids']=['unknown'];x=combine_window(*f);self.assertEqual(x['components']['recorded_event_terms'],'REVIEW')
 def test_exact_scope_hash_and_count_bindings(self):
  for index,key,value in [(1,'symbol','OTHER'),(2,'observed_to','2013-01-01'),(3,'source_row_manifest_sha256','wrong'),(3,'observations',99)]:
   f=self.fixture();f[index][key]=value
   with self.assertRaises(ValueError):combine_window(*f)
 def test_same_day_sequence_review_not_silently_ignored(self):
  f=self.fixture();f[2]['same_date_unit_sequence_review']=['2011-05-01'];x=combine_window(*f);self.assertEqual(x['components']['recorded_event_terms'],'REVIEW')
 def test_dependency_key_deterministic_and_evidence_sensitive(self):
  f=self.fixture();a=combine_window(*f);self.assertEqual(a['component_cache_key'],combine_window(*deepcopy(f))['component_cache_key']);f[2]['direct_integer_events']=2;self.assertNotEqual(a['component_cache_key'],combine_window(*f)['component_cache_key'])
if __name__=='__main__':unittest.main()
