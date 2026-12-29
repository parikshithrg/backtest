import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from backtests.cross_exchange_coverage import classify_gap, compare, verified_links


def quote(**changes):
    return dict(open='10', high='11', low='9', close='10', volume='100',
                source_sha256='source', identity_status='unverified', **changes)


class CrossExchangeCoverageTests(unittest.TestCase):
    def test_presence_never_fills_nse_gap_or_certifies_identity(self):
        result=compare('X',['2000-01-03','2000-01-05'],['2000-01-03','2000-01-04','2000-01-05'],{'2000-01-04':[quote()]})
        self.assertEqual(result['gap_counts'], {'BSE_QUOTE_AVAILABLE_IDENTITY_UNVERIFIED':1})
        self.assertFalse(result['coverage_certified']); self.assertFalse(result['prices_spliced'])
        self.assertEqual(result['nse_observations'],2)

    def test_missing_mapping_differs_from_empty_mapped_history(self):
        self.assertEqual(classify_gap(False,[]),'NO_BSE_MAPPING')
        self.assertEqual(classify_gap(True,[]),'NO_COLLECTED_BSE_ROW')

    def test_conflicting_ohlc_with_equal_close_still_requires_review(self):
        a=quote(); b=dict(a, high='12')
        self.assertEqual(classify_gap(True,[a,b]),'BSE_QUOTE_QUALITY_REVIEW')
        self.assertEqual(classify_gap(True,[a,dict(a,high='11.00')]),'BSE_QUOTE_AVAILABLE_IDENTITY_UNVERIFIED')

    def test_quality_flag_or_quarantine_never_becomes_clean_evidence(self):
        self.assertEqual(classify_gap(True,[quote(quality_flags=['OHLC_RANGE_INCONSISTENCY'])]),'BSE_QUOTE_QUALITY_REVIEW')
        self.assertEqual(classify_gap(True,[],True),'BSE_QUARANTINED_DATE_REVIEW')
        self.assertEqual(classify_gap(True,[quote()],True),'BSE_QUARANTINED_DATE_REVIEW')

    def test_earlier_dates_are_separate_and_no_calendar_days_invented(self):
        r=compare('X',['2000-01-10','2000-01-11'],['2000-01-07','2000-01-10','2000-01-11'],{'1999-12-31':[quote()],'2000-01-08':[quote()]})
        self.assertEqual(r['internal_nse_absences'],0)
        self.assertEqual(r['earlier_bse_dates'],2)
        self.assertEqual(r['earlier_bse_first'],'1999-12-31')

    def test_unpriced_membership_does_not_get_invented_dates(self):
        r=compare('DUMMY',[],['2000-01-03'])
        self.assertIsNone(r['nse_first']);self.assertEqual(r['internal_nse_absences'],0)

    def test_mapping_ambiguity_and_isin_mismatch_fail(self):
        m={'NSE:X':dict(isin='ID'),'BSE:1':dict(exchange='BSE',related_nse_series='NSE:X',isin='ID')}
        self.assertEqual(verified_links(m),{'NSE:X':'BSE:1'})
        with self.assertRaises(ValueError): verified_links({**m,'BSE:2':m['BSE:1']})
        with self.assertRaises(ValueError): verified_links({**m,'BSE:1':dict(m['BSE:1'],isin='OTHER')})


if __name__ == '__main__':
    unittest.main()
