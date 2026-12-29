import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.coverage_audit import coverage_row


class CoverageTests(unittest.TestCase):
    def test_weekends_are_not_invented_as_missing_sessions(self):
        r=coverage_row('TEST',['2020-01-03','2020-01-06'],['2020-01-03','2020-01-06'])
        self.assertEqual(r['missing_within_observed_span'],0)
    def test_observed_reference_gaps_group_consecutive_source_dates(self):
        r=coverage_row('TEST',['2020-01-01','2020-01-06'],['2020-01-01','2020-01-02','2020-01-03','2020-01-06'])
        self.assertEqual(r['missing_within_observed_span'],2)
        self.assertEqual(r['missing_intervals'],[dict(start='2020-01-02',end='2020-01-03',reference_sessions=2)])
        self.assertFalse(r['coverage_certified'])
    def test_pre_master_listing_observations_are_flagged_not_deleted(self):
        r=coverage_row('TEST',['1994-11-03','1995-11-30'],['1994-11-03','1995-11-30'],'1995-11-29')
        self.assertEqual(r['observations_before_current_master_listing'],1)
        self.assertEqual(r['observations'],2)
    def test_start_gap_is_distinct_from_internal_gap(self):
        r=coverage_row('TEST',['2020-01-03'],['2020-01-01','2020-01-02','2020-01-03'],'2020-01-01')
        self.assertEqual(r['reference_sessions_after_master_listing_before_first'],2)
        self.assertEqual(r['missing_within_observed_span'],0)
    def test_no_history_is_unpriced_not_zero_price(self):
        r=coverage_row('DUMMY',[],['2020-01-01'])
        self.assertTrue(r['unpriced']);self.assertIsNone(r['first']);self.assertEqual(r['observations'],0)


if __name__=='__main__':unittest.main()
