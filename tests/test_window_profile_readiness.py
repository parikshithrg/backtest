import unittest
from backtests.window_profile_readiness import profile_window, select_profile_windows, PROFILE_REQUIREMENTS

class WindowProfileTests(unittest.TestCase):
 def base(self,**kw):
  d=dict(symbol='X',window_id='x',observed_from='2020-01-01',observed_to='2020-01-03',observations=3,return_observation_pairs=2,raw_isin='INE',capabilities={'raw_observation_description':'PASS','native_label':'PASS','observed_reference_coverage':'PASS'},backtesting_admitted=False)
  d.update(kw);return d
 def test_blank_native_label_does_not_block_raw_description(self):
  w=self.base(raw_isin='',capabilities={'raw_observation_description':'PASS','native_label':'REVIEW'});r=profile_window(w)
  self.assertEqual(r['profiles']['raw_description']['state'],'PASS');self.assertEqual(r['profiles']['native_labelled_recorded_pairs']['state'],'REVIEW')
 def test_recorded_pair_input_not_economic_return(self):
  r=profile_window(self.base());self.assertEqual(r['profiles']['observed_reference_pair_inputs']['state'],'PASS');self.assertEqual(r['profiles']['mechanical_economic_return_inputs']['state'],'REVIEW');self.assertFalse(r['economic_returns_computed']);self.assertFalse(r['backtesting_admitted'])
 def test_no_known_events_not_complete_action_evidence(self):
  r=profile_window(self.base(no_reviewed_boundary_intersection=True));self.assertIn('corporate_action_completeness',r['profiles']['mechanical_economic_return_inputs']['missing_capabilities'])
 def test_retrospective_economic_contract_no_private_holder_or_announcement_gate(self):
  w=self.base();w['capabilities'].update({k:'PASS' for k in PROFILE_REQUIREMENTS['mechanical_economic_return_inputs']});r=profile_window(w)['profiles']
  self.assertEqual(r['mechanical_economic_return_inputs']['state'],'PASS');self.assertFalse(r['mechanical_economic_return_inputs']['real_private_holder_records_required']);self.assertFalse(r['mechanical_economic_return_inputs']['pre_event_announcement_knowledge_required']);self.assertEqual(r['causal_signal_inputs']['state'],'REVIEW')
 def test_causal_profile_needs_decision_time_and_sample_rule(self):
  w=self.base();w['capabilities'].update({k:'PASS' for k in PROFILE_REQUIREMENTS['mechanical_economic_return_inputs']});r=profile_window(w)['profiles']['causal_signal_inputs'];self.assertEqual(set(r['missing_capabilities']),{'decision_information_availability','causal_sample_selection'})
 def test_total_return_requires_distribution_accounting(self):
  w=self.base();w['capabilities'].update({k:'PASS' for k in PROFILE_REQUIREMENTS['mechanical_economic_return_inputs']});self.assertIn('distribution_entitlement_accounting',profile_window(w)['profiles']['total_return_inputs']['missing_capabilities'])
 def test_one_row_not_pair_input(self):
  r=profile_window(self.base(observations=1,return_observation_pairs=0));self.assertEqual(r['profiles']['raw_description']['state'],'PASS');self.assertEqual(r['profiles']['native_labelled_recorded_pairs']['state'],'REVIEW')
 def test_explicit_blocked_evidence_propagates(self):
  self.assertEqual(profile_window(self.base(capabilities={'raw_observation_description':'BLOCKED'}))['profiles']['raw_description']['state'],'BLOCKED')
 def test_invalid_counts(self):
  for n in (True,0,1.5):
   with self.assertRaises(ValueError):profile_window(self.base(observations=n))
 def test_pair_count_mismatch(self):
  with self.assertRaises(ValueError):profile_window(self.base(return_observation_pairs=3))
 def test_input_admission_rejected(self):
  with self.assertRaises(ValueError):profile_window(self.base(execution_admitted=True))
 def test_selector_whole_windows_only(self):
  r=profile_window(self.base());stocks=[{'symbol':'X','windows':[r]}];self.assertEqual(len(select_profile_windows(stocks,'raw_description')),1);self.assertEqual(select_profile_windows(stocks,'raw_description',start='2020-01-02'),[])
 def test_selector_does_not_turn_review_to_pass(self):
  stocks=[{'symbol':'X','windows':[profile_window(self.base())]}];self.assertEqual(select_profile_windows(stocks,'mechanical_economic_return_inputs'),[])
 def test_selector_rejects_unknown_profile_and_symbol_mismatch(self):
  stocks=[{'symbol':'Y','windows':[profile_window(self.base())]}]
  with self.assertRaises(ValueError):select_profile_windows(stocks,'raw_description')
  with self.assertRaises(ValueError):select_profile_windows([], 'fake')
 def test_duplicate_window_rejected(self):
  r=profile_window(self.base());
  with self.assertRaises(ValueError):select_profile_windows([{'symbol':'X','windows':[r,r]}],'raw_description')
 def test_invalid_or_reversed_dates(self):
  with self.assertRaises(ValueError):profile_window(self.base(observed_from='2020-1-1'))
  with self.assertRaises(ValueError):profile_window(self.base(observed_to='2019-12-31'))
