import unittest
from backtests.window_event_gates import annotate_window

class WindowEventGatesTests(unittest.TestCase):
    def setUp(self):
        self.w=dict(observed_from='2020-03-10',observed_to='2020-03-20')
        self.e=dict(case_id='X',symbol='X',dated_facts=[dict(date='2020-03-16',role='published_ex_date')],declared_terms_state='REVIEW',accounting_gates=['credit_unknown'])
    def test_intersecting_date_retains_role(self):
        r=annotate_window(self.w,[self.e]);self.assertEqual(r['reviewed_boundary_cases'][0]['local_dated_facts'][0]['role'],'published_ex_date');self.assertFalse(r['backtesting_admitted'])
    def test_outside_does_not_become_local_defect(self):
        e=dict(self.e,dated_facts=[dict(date='2019-03-16',role='ex')]);r=annotate_window(self.w,[e]);self.assertEqual(r['reviewed_boundary_case_count'],0);self.assertFalse(r['complete_corporate_action_coverage_certified'])
    def test_native_span_without_event_day(self):
        e=dict(self.e,dated_facts=[],native_boundary_span=dict(from_='unused'))
        e['native_boundary_span']={'from':'2020-03-01','to':'2020-03-12'}
        self.assertTrue(annotate_window(self.w,[e])['reviewed_boundary_cases'][0]['native_boundary_span_intersects'])
    def test_verified_entitlement_is_not_execution(self):
        e=dict(self.e,declared_terms_state='VERIFIED',canonical_entitlement={'numerator':4,'denominator':1});r=annotate_window(self.w,[e]);self.assertFalse(r['execution_admitted']);self.assertEqual(r['reviewed_boundary_cases'][0]['canonical_entitlement']['numerator'],4)
    def test_duplicate_cases_rejected(self):
        with self.assertRaises(ValueError):annotate_window(self.w,[self.e,self.e])
    def test_bad_interval_rejected(self):
        with self.assertRaises(ValueError):annotate_window(dict(self.w,observed_to='2020-03-01'),[])
    def test_bad_event_day_rejected(self):
        with self.assertRaises(ValueError):annotate_window(self.w,[dict(self.e,dated_facts=[dict(date='03/16/2020',role='ex')])])
    def test_reversed_boundary_rejected(self):
        with self.assertRaises(ValueError):annotate_window(self.w,[dict(self.e,native_boundary_span={'from':'2020-03-17','to':'2020-03-11'})])

    def test_persistent_holder_restriction_intersects(self):
        e=dict(self.e,dated_facts=[],restriction_spans=[{'from':'2019-01-01','to':'2021-01-01','gate':'holder_unknown'}])
        r=annotate_window(self.w,[e]);self.assertEqual(r['reviewed_boundary_case_count'],1);self.assertEqual(r['reviewed_boundary_cases'][0]['local_dated_facts'],[])
    def test_released_restriction_outside(self):
        e=dict(self.e,dated_facts=[],restriction_spans=[{'from':'2019-01-01','to':'2020-03-09'}])
        self.assertEqual(annotate_window(self.w,[e])['reviewed_boundary_case_count'],0)

    def test_accounting_scope_and_source_defect_reach_window(self):
        e=dict(self.e,latest_accounting_review={'scope':'reported depository only'},source_qualifications={'annual_notation_conflict_retained':True})
        r=annotate_window(self.w,[e])['reviewed_boundary_cases'][0]
        self.assertEqual(r['latest_accounting_review'],e['latest_accounting_review']);self.assertTrue(r['source_qualifications']['annual_notation_conflict_retained'])
