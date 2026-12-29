import io
from pathlib import Path
import sys
import unittest
import zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from backtests.gap_evidence import requested_gaps, row_candidates, classify, inspect_archive


class GapEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.members = [dict(symbol='NEW', isin='ISIN1', series='EQ'),
                        dict(symbol='OTHER', isin='ISIN2', series='EQ')]
        self.links = [dict(old='OLD', current='NEW', valid_from='2000-01-01', valid_before='2010-01-01')]

    def test_interval_expansion_does_not_invent_weekends(self):
        gaps = requested_gaps([dict(symbol='NEW', missing_intervals=[dict(start='2020-01-03', end='2020-01-06')])],
                              ['2020-01-03', '2020-01-06'])
        self.assertEqual(set(gaps), {('NEW','2020-01-03'), ('NEW','2020-01-06')})

    def test_dated_alias_has_exclusive_end_boundary(self):
        row = dict(SYMBOL='OLD', SERIES='EQ', CLOSE='12')
        self.assertEqual(list(row_candidates(row, '2009-12-31', self.members, self.links))[0][1]['match_basis'], 'dated_alias')
        self.assertEqual(list(row_candidates(row, '2010-01-01', self.members, self.links))[0][1]['match_basis'], 'out_of_interval_alias')

    def test_contradictory_isin_never_becomes_eligible_evidence(self):
        candidates = list(row_candidates(dict(SYMBOL='OLD', ISIN='ISIN2', SERIES='EQ'), '2005-01-01', self.members, self.links))
        target = next(c for symbol, c in candidates if symbol == 'NEW')
        self.assertTrue(target['contradictory_current_isin'])
        self.assertEqual(classify(dict(candidates=[target], failed_archives=[], verified_archives=['x'])),
                         'identity_candidate_only_requires_review')

    def test_excluded_series_is_visible_without_import(self):
        candidate = list(row_candidates(dict(SYMBOL='NEW', SERIES='BL'), '2005-01-01', self.members, []))[0][1]
        self.assertEqual(classify(dict(candidates=[candidate])), 'noneligible_series_row_present')

    def test_isin_conflict_with_stock_outside_gap_subset_is_blocked(self):
        candidate = list(row_candidates(dict(SYMBOL='OLD', ISIN='ISIN_OUTSIDE', SERIES='EQ'),
            '2005-01-01', self.members[:1], self.links, {'ISIN1':'NEW', 'ISIN_OUTSIDE':'OUTSIDE'}))[0][1]
        self.assertTrue(candidate['contradictory_current_isin'])

    def test_missing_archive_is_distinct_from_absent_row(self):
        gap = dict(candidates=[], failed_archives=[], verified_archives=[])
        self.assertEqual(classify(gap), 'no_verified_archive_for_reference_date')
        gap['verified_archives'] = ['sha']
        self.assertEqual(classify(gap), 'no_matching_row_in_verified_archive')
        gap['failed_archives'] = ['bad']
        self.assertEqual(classify(gap), 'source_review_required')

    def test_actual_row_date_is_required(self):
        out = io.BytesIO()
        with zipfile.ZipFile(out, 'w') as archive:
            archive.writestr('test.csv', 'SYMBOL,SERIES,TIMESTAMP,CLOSE\nOLD,EQ,01-JAN-2005,12\n')
        requests = {('NEW','2005-01-01'): dict(candidates=[])}
        seen = inspect_archive(out.getvalue(), {'2005-01-01'}, requests, self.members, self.links, 'sha')
        self.assertEqual(seen, {'2005-01-01'})
        self.assertEqual(requests['NEW','2005-01-01']['candidates'][0]['close'], '12')
        with self.assertRaisesRegex(ValueError, 'unexpected row date'):
            inspect_archive(out.getvalue(), {'2005-01-02'}, {}, self.members, self.links, 'sha')

    def test_unknown_schema_fails_instead_of_claiming_absence(self):
        out = io.BytesIO()
        with zipfile.ZipFile(out, 'w') as archive:
            archive.writestr('test.csv', 'Symbol,Price\nNEW,12\n')
        with self.assertRaisesRegex(ValueError, 'schema'):
            inspect_archive(out.getvalue(), {'2005-01-01'}, {}, self.members, [], 'sha')


if __name__ == '__main__':
    unittest.main()
