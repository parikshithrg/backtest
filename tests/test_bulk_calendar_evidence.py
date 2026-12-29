import unittest
from backtests.bulk_calendar_evidence import build_reference_calendar,compare_stock_coverage

class BulkCalendarTests(unittest.TestCase):
 def test_closed_observed_contradiction_is_not_silently_deleted(self):
  r=build_reference_calendar(['2020-01-02'],[],{'2020-01-02':dict(status='CLOSED')},[])
  self.assertEqual(r['calendar_closed_observation_conflicts'],['2020-01-02']);self.assertIn('2020-01-02',r['reference_dates'])
  s=compare_stock_coverage('T',['2020-01-02'],r);self.assertEqual(s['barrier_dates'],['2020-01-02']);self.assertEqual(s['calendar_status'],'REVIEW')
 def test_explicit_special_open_is_scheduled_reference_not_observation(self):
  r=build_reference_calendar(['2020-01-02','2020-01-06'],[],{'2020-01-04':dict(status='SPECIAL_OPEN')},[])
  self.assertEqual(r['scheduled_special_open_without_observation'],['2020-01-04']);s=compare_stock_coverage('T',['2020-01-02','2020-01-06'],r);self.assertEqual(s['additional_reference_absence_dates'],['2020-01-04']);self.assertFalse(s['capabilities']['complete_exchange_calendar_certified'])
 def test_partition_missing_references_and_preserve_ledger_cases_outside_window(self):
  r=build_reference_calendar(['2020-01-02','2020-01-03','2020-01-06','2020-01-07','2020-01-08'],[],{},[])
  s=compare_stock_coverage('T',['2020-01-02','2020-01-08'],r,['2020-01-01','2020-01-03'],['2020-01-06'])
  self.assertEqual(s['missing_reference_count'],3);self.assertEqual(s['missing_known_active_count'],1);self.assertEqual(s['missing_explained_count'],1);self.assertEqual(s['additional_reference_absence_dates'],['2020-01-07']);self.assertEqual(s['active_cases_outside_observed_range'],['2020-01-01']);self.assertEqual(s['active_cases_total'],2)
 def test_unobserved_weekday_not_inferred_open_or_holiday(self):
  r=build_reference_calendar(['2020-01-02','2020-01-06'],[],{},[])
  self.assertNotIn('2020-01-03',r['reference_dates']);self.assertNotIn('2020-01-03',r['closure_dates']);self.assertFalse(r['absence_is_holiday'])
 def test_unresolved_date_is_barrier_without_fake_reference(self):
  r=build_reference_calendar(['2020-01-02','2020-01-06'],[],{},['2020-01-03']);s=compare_stock_coverage('T',['2020-01-02','2020-01-06'],r)
  self.assertEqual(s['barrier_dates'],['2020-01-03']);self.assertEqual(s['missing_reference_count'],0)
 def test_contradictory_case_dispositions_rejected(self):
  r=build_reference_calendar(['2020-01-02'],[],{},[])
  with self.assertRaises(ValueError):compare_stock_coverage('T',['2020-01-02'],r,['2020-01-03'],['2020-01-03'])
