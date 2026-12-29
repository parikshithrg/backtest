from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.bse_collection import history_url
from backtests.bse_recovery import ordinary_moved_page, reusable_price_response, merge_attempts


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.failure = dict(symbol='TEST',start='2000-01-01',end='2000-12-31',
            url=history_url('500001','2000-01-01','2000-12-31'),error='Unexpected CSV')
        self.window = dict(symbol='TEST',bse_code='500001',start='2000-01-01',end='2000-12-31',
            source_sha256='new',status='RETURNED_ZERO_BYTES_REQUIRES_REVIEW')
        self.original = dict(requested_symbols=['TEST'],window_results=[],failures=[self.failure],inserted_source_versions=0)

    def test_known_moved_page_is_distinct_from_http_refusal(self):
        cap = dict(url=self.failure['url'],final_url='https://api.bseindia.com/error_Bse.html')
        self.assertTrue(ordinary_moved_page(self.failure,cap))
        self.assertFalse(ordinary_moved_page(dict(self.failure,error='BSE HTTP 403'),cap))
        self.assertFalse(ordinary_moved_page(self.failure,dict(cap,final_url='https://other.test/error_Bse.html')))

    def test_zero_byte_resolution_preserves_initial_failure_without_inventing_price(self):
        before = deepcopy(self.original)
        result = merge_attempts(self.original,dict(window_results=[self.window],failures=[],inserted_source_versions=0))
        self.assertFalse(result['failures']);self.assertEqual(result['initial_source_exceptions'],[self.failure])
        self.assertEqual(result['inserted_source_versions'],0);self.assertEqual(self.original,before)

    def test_previously_recovered_cache_can_resume_without_another_network_attempt(self):
        cap = dict(url=self.failure['url'],final_url=self.failure['url'])
        self.assertTrue(reusable_price_response(self.failure,cap,b''))
        self.assertFalse(reusable_price_response(self.failure,cap,b'<html>challenge</html>'))
        self.assertFalse(reusable_price_response(dict(self.failure,error='BSE HTTP 429'),cap,b''))
        self.assertFalse(reusable_price_response(self.failure,dict(cap,final_url=history_url('500002','2000-01-01','2000-12-31')),b''))

    def test_unsuccessful_recovery_does_not_mark_window_complete(self):
        result = merge_attempts(self.original,dict(window_results=[],failures=[self.failure],inserted_source_versions=0))
        self.assertEqual(result['failures'],[self.failure]);self.assertFalse(result['window_results'])

    def test_existing_source_cannot_be_replaced_or_quarantine_details_lost(self):
        original = dict(self.original,window_results=[dict(self.window,quarantined_dates=['2000-01-03'])],failures=[])
        result = merge_attempts(original,dict(window_results=[self.window],failures=[],inserted_source_versions=0))
        self.assertEqual(result['window_results'][0]['quarantined_dates'],['2000-01-03'])
        with self.assertRaisesRegex(ValueError,'replace'):
            merge_attempts(original,dict(window_results=[dict(self.window,source_sha256='changed')],failures=[],inserted_source_versions=0))

    def test_wrong_code_or_unrequested_symbol_is_rejected(self):
        for window in (dict(self.window,bse_code='500002'),dict(self.window,symbol='OUTSIDE')):
            with self.assertRaises(ValueError):
                merge_attempts(self.original,dict(window_results=[window],failures=[],inserted_source_versions=0))
