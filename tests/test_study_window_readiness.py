import unittest
from backtests.study_window_readiness import study_windows

class WindowTests(unittest.TestCase):
 def run_case(self,days=('2020-01-01','2020-01-02','2020-01-03'),blank=False,calendar=None,events=(),bases=None):
  rows=[dict(session=d,raw_symbol='X',raw_isin='' if blank else 'INE123',trading_series='EQ',price_basis='raw') for d in days]
  return study_windows('X',rows,dict(symbol='X',candidate_observed_windows=bases or [dict(observed_from=days[0],observed_to=days[-1])],checks={'source_versions_and_conflicts':'PASS'}),dict(symbol='X',**(calendar or {})),dict(symbol='X',events=list(events)))
 def test_blank_labels_retained(self):
  r=self.run_case(blank=True);self.assertEqual(r['blank_native_label_rows'],3);self.assertEqual(r['windows'][0]['capabilities']['native_label'],'REVIEW');self.assertEqual(r['windows'][0]['capabilities']['raw_observation_description'],'PASS')
 def test_event_is_first_row_new_window_not_prior_return(self):
  r=self.run_case(events=[dict(ex_date='2020-01-02',event_id='e',kinds=['bonus'])]);self.assertEqual([w['observations'] for w in r['windows']],[1,2]);self.assertEqual(sum(w['return_observation_pairs'] for w in r['windows']),1)
 def test_question_nonobserved_splits_only_applicable_range(self):
  r=self.run_case(days=('2020-01-01','2020-01-03','2020-01-06'),calendar={'unresolved_calendar_dates':['2020-01-02']});self.assertEqual([w['observations'] for w in r['windows']],[1,2]);self.assertEqual(r['windows'][1]['capabilities']['observed_reference_coverage'],'PASS');self.assertEqual(r['windows'][1]['capabilities']['exhaustive_exchange_calendar'],'REVIEW')
 def test_missing_reference_never_holiday(self):
  r=self.run_case(days=('2020-01-01','2020-01-03'),calendar={'missing_reference_dates':['2020-01-02']});self.assertEqual(len(r['windows']),2);self.assertEqual(r['barriers'][1]['kind'],'MISSING_OBSERVED_REFERENCE')
 def test_overlap_rejected(self):
  with self.assertRaises(ValueError):self.run_case(bases=[dict(observed_from='2020-01-01',observed_to='2020-01-03')]*2)
 def test_unknown_action_coverage_never_pass(self):
  r=self.run_case();w=r['windows'][0];self.assertEqual(w['capabilities']['corporate_action_completeness'],'REVIEW');self.assertEqual(w['study_profiles']['economic_return_study'],'REVIEW');self.assertFalse(w['backtesting_admitted'])
 def test_calendar_conflict_row_excluded(self):
  r=self.run_case(calendar={'calendar_conflict_dates':['2020-01-02']});self.assertEqual(r['structurally_selected_rows'],2);self.assertEqual(len(r['windows']),2)
 def test_dates_outside_range_dont_block(self):
  r=self.run_case(calendar={'unresolved_calendar_dates':['2019-01-01','2021-01-01']});self.assertEqual(len(r['windows']),1)
 def test_bad_date_rejected(self):
  with self.assertRaises(ValueError):self.run_case(days=('2020-1-1',))
 def test_symbol_mismatch(self):
  with self.assertRaises(ValueError):study_windows('A',[],{'symbol':'B'},{},{})
