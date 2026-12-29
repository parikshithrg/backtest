import unittest

from backtests.bulk_calendar_evidence import build_reference_calendar
from backtests.daily_return_clock import build_date_clocks


class DailyReturnClockTests(unittest.TestCase):
    def clocks(self, days, reference=None, **kwargs):
        ref = reference or build_reference_calendar(days, [], {}, [])
        return build_date_clocks([dict(session=d) for d in days], ref, days[0], days[-1], series_id='NSE:T', **kwargs)

    def test_weekend_observation_is_retained_and_elapsed_days_telescope(self):
        s, rows, pairs = self.clocks(['2020-01-03', '2020-01-04', '2020-01-06'])
        self.assertEqual([r['observed_close_ordinal'] for r in rows], [0, 1, 2])
        self.assertEqual([p['elapsed_calendar_days'] for p in pairs], [1, 2])
        self.assertEqual(s['elapsed_calendar_days'], 3)
        self.assertEqual(s['observed_weekend_dates'], ['2020-01-04'])
        self.assertEqual(s['readiness']['observed_close_ordinal'], 'READY')
        self.assertEqual(s['readiness']['certified_exchange_session'], 'REVIEW')
        self.assertTrue(all(p['certified_exchange_session_steps'] is None for p in pairs))

    def test_unknown_calendar_date_affects_exact_pair_without_fake_row(self):
        days = ['2008-11-26', '2008-11-28', '2008-12-01']
        ref = build_reference_calendar(days, [], {}, ['2008-11-27'])
        s, rows, pairs = self.clocks(days, ref)
        self.assertEqual(len(rows), 3)
        self.assertEqual(pairs[0]['unresolved_calendar_dates'], ['2008-11-27'])
        self.assertEqual(pairs[1]['unresolved_calendar_dates'], [])
        self.assertEqual(s['source_bounded_reference_coverage'], 'PASS')
        self.assertEqual(s['unresolved_calendar_dates'], ['2008-11-27'])

    def test_missing_scheduled_special_is_reference_absence_not_observation(self):
        days = ['2020-01-03', '2020-01-06']
        ref = build_reference_calendar(days, [], {'2020-01-04': dict(status='SPECIAL_OPEN')}, [])
        s, rows, pairs = self.clocks(days, ref, active_cases=['2020-01-04'])
        self.assertEqual(s['missing_reference_dates'], ['2020-01-04'])
        self.assertEqual(len(rows), 2)
        self.assertEqual(pairs[0]['source_observed_reference_steps'], 1)
        self.assertEqual(pairs[0]['scheduled_or_observed_reference_steps'], 2)
        self.assertEqual(pairs[0]['active_gap_dates'], ['2020-01-04'])

    def test_closed_observed_conflict_not_silently_removed(self):
        days = ['2020-01-03', '2020-01-06']
        ref = build_reference_calendar(days, [], {'2020-01-06': dict(status='CLOSED')}, [])
        s, rows, pairs = self.clocks(days, ref)
        self.assertEqual(len(rows), 2)
        self.assertEqual(s['source_bounded_reference_coverage'], 'REVIEW')
        self.assertEqual(pairs[0]['calendar_conflict_dates'], ['2020-01-06'])

    def test_duplicate_or_unsorted_dates_and_absent_fixed_endpoints_rejected(self):
        ref = build_reference_calendar(['2020-01-03', '2020-01-06'], [], {}, [])
        for days in [['2020-01-03', '2020-01-03', '2020-01-06'], ['2020-01-06', '2020-01-03']]:
            with self.assertRaises(ValueError):
                build_date_clocks([dict(session=d) for d in days], ref, '2020-01-03', '2020-01-06', series_id='NSE:T')
        with self.assertRaises(ValueError):
            build_date_clocks([dict(session='2020-01-03')], ref, '2020-01-03', '2020-01-06', series_id='NSE:T')

    def test_flags_preserved_without_return_values(self):
        s, rows, pairs = self.clocks(['2020-01-03', '2020-01-06'], structural_findings=[dict(session='2020-01-06', code='LARGE_OBSERVED_RETURN_REVIEW', return_fraction='99')])
        self.assertEqual(s['structural_flags'], [dict(session='2020-01-06', code='LARGE_OBSERVED_RETURN_REVIEW')])
        self.assertIsNone(s['annualization_basis'])
        self.assertFalse(s['return_values_computed'])

    def test_extra_actual_observation_kept(self):
        days = ['2020-01-03', '2020-01-04', '2020-01-06']
        ref = build_reference_calendar(['2020-01-03', '2020-01-06'], [], {}, [])
        s, rows, _ = self.clocks(days, ref)
        self.assertEqual(len(rows), 3)
        self.assertEqual(s['extra_observed_dates'], ['2020-01-04'])

    def test_overlapping_ledger_dispositions_rejected(self):
        with self.assertRaises(ValueError):
            self.clocks(['2020-01-03', '2020-01-06'], active_cases=['2020-01-04'], explained_cases=['2020-01-04'])
