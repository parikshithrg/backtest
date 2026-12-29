import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.bse_collection import BSEHTTP, available_years, map_master, history_url, price_rows, pending_batch, collection_end
from backtests.data_store import DatasetStore
from backtests.market_provider import SourceError
from backtests.public_collection import Warehouse
spec = importlib.util.spec_from_file_location('bse_collector', ROOT / 'scripts/collect_bse_history.py')
collector = importlib.util.module_from_spec(spec); spec.loader.exec_module(collector)

HEADER = 'Date,Open Price,High Price,Low Price,Close Price,No.of Shares,Deliverable Quantity,\r\n'
ROW = '3-January-2000,10,12,9,11,100,,@\r\n'


class BSECollectionTests(unittest.TestCase):
    def test_backfill_horizon_survives_change_of_day(self):
        self.assertEqual(collection_end(None,'2026-11-24','2026-11-26',True),'2026-11-24')
        self.assertEqual(collection_end(None,'2026-11-24','2026-12-02',True),'2026-11-24')

    def test_explicit_cutoff_overrides_saved_horizon(self):
        self.assertEqual(collection_end('2026-11-25','2026-11-24','2026-11-26',True),'2026-11-25')
        with self.assertRaises(ValueError):
            collection_end(None,'not-a-date','2026-11-26',True)

    def test_new_or_ad_hoc_collection_uses_previous_indian_calendar_day(self):
        self.assertEqual(collection_end(None,None,'2026-01-01',True),'2025-12-31')
        self.assertEqual(collection_end(None,'2026-11-24','2026-11-26',False),'2026-11-25')
    def test_cached_moved_page_is_retried_once_and_original_capture_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            store = DatasetStore(folder); url = history_url('500001','2000-01-01','2000-12-31')
            old = store.capture(url, b'<html>Moved</html>', final_url='https://api.bseindia.com/error_Bse.html')
            response = MagicMock(); response.__enter__.return_value = response
            response.read.return_value = (HEADER + ROW).encode(); response.status = 200; response.url = url
            response.headers.get.return_value = 'text/csv'
            with patch('backtests.bse_collection.urlopen', return_value=response) as request, patch('backtests.bse_collection.time.sleep'):
                cap = BSEHTTP(store).get(url)
            self.assertEqual(request.call_count, 1)
            self.assertEqual(store.read_capture(old), b'<html>Moved</html>')
            self.assertEqual(store.read_capture(cap), (HEADER + ROW).encode())

    def test_valid_cached_data_does_not_trigger_network_request(self):
        with tempfile.TemporaryDirectory() as folder:
            store = DatasetStore(folder); url = history_url('500001','2000-01-01','2000-12-31')
            old = store.capture(url, (HEADER + ROW).encode())
            with patch('backtests.bse_collection.urlopen') as request:
                self.assertEqual(BSEHTTP(store).get(url)['sha256'], old['sha256'])
                request.assert_not_called()

    def test_http_refusal_is_not_retried(self):
        with tempfile.TemporaryDirectory() as folder:
            url = history_url('500001','2000-01-01','2000-12-31')
            with patch('backtests.bse_collection.urlopen', side_effect=HTTPError(url,403,'Forbidden',{},None)) as request:
                with self.assertRaisesRegex(SourceError,'HTTP 403'):
                    BSEHTTP(DatasetStore(folder)).get(url)
                self.assertEqual(request.call_count,1)

    def test_pending_batch_skips_completed_and_resumes_partial_first(self):
        mappings = [dict(nse_symbol=s, bse_code=c) for s,c in [('DONE','500001'),('PARTIAL','500002'),('NEW','500003')]]
        receipts = {f'bse-raw-csv-v2-500001-{y}-01-01-{y}-12-31' for y in (1991,1992)}
        receipts.add('bse-raw-csv-v2-500002-1991-01-01-1991-12-31')
        result = pending_batch(mappings, [1991,1992], '1992-12-31', receipts, {'NEW':999,'PARTIAL':0}, 2)
        self.assertEqual(result['selected_symbols'], ['PARTIAL','NEW'])
        self.assertEqual(result['queue'][0]['missing_windows'], [dict(start='1992-01-01',end='1992-12-31')])

    def test_pending_batch_ranks_coverage_not_market_returns(self):
        mappings = [dict(nse_symbol=s, bse_code=c) for s,c in [('Z','500001'),('A','500002'),('HIGH','500003')]]
        result = pending_batch(mappings,[2000],'2000-06-30',set(),{'Z':3,'A':3,'HIGH':4},3)
        self.assertEqual(result['selected_symbols'], ['HIGH','A','Z'])
        self.assertEqual(result['queue'][0]['missing_windows'][0]['end'], '2000-06-30')
        for limit in (0,101,True):
            with self.assertRaises(ValueError):
                pending_batch(mappings,[2000],'2000-06-30',set(),{},limit)

    def master_row(self, code='500001'):
        return dict(SCRIP_CD=code, ISIN_NUMBER='INE000A01010', Scrip_Name='Test', scrip_id='TEST', Status='Active', Segment='Equity')

    def test_exact_isin_not_name_or_ticker_match(self):
        members = [dict(symbol='CHANGED', isin='INE000A01010'), dict(symbol='TEST', isin='INE111A01010')]
        matches, reviews = map_master(json.dumps([self.master_row()]).encode(), members)
        self.assertEqual(matches[0]['nse_symbol'], 'CHANGED')
        self.assertEqual(reviews[0]['symbol'], 'TEST')
        self.assertEqual(matches[0]['history_identity'], 'historical_scrip_code_continuity_unverified')

    def test_ambiguous_current_isin_is_not_auto_joined(self):
        matches, reviews = map_master(json.dumps([self.master_row(), self.master_row('500002')]).encode(),
                                      [dict(symbol='TEST', isin='INE000A01010')])
        self.assertFalse(matches); self.assertEqual(reviews[0]['status'], 'ambiguous_current_isin')

    def test_year_selector_does_not_imply_pre_inception_prices(self):
        years = available_years(b'[{"YearValue":"YYYY"},{"YearValue":"1991"},{"YearValue":"2000"}]')
        self.assertEqual(years, [1991, 2000])
        with self.assertRaises(SourceError):
            available_years(b'<html>unavailable</html>')

    def test_bounded_request_parameters(self):
        query = parse_qs(urlsplit(history_url('500001', '2000-01-01', '2000-12-31')).query)
        self.assertEqual(query['FDates'], ['01/01/2000']); self.assertEqual(query['Scode'], ['500001'])
        with self.assertRaises(ValueError):
            history_url('500001', '2000-01-01', '2001-01-01')

    def test_raw_values_and_blank_delivery_are_preserved(self):
        rows = list(price_rows((HEADER + ROW).encode(), '2000-01-01', '2000-12-31'))
        self.assertEqual(rows[0][:2], ('2000-01-03', '11'))
        self.assertEqual(rows[0][2]['volume'], '100'); self.assertIsNone(rows[0][2]['deliverable_quantity'])
        self.assertNotIn('previous_close', rows[0][2])

    def test_empty_csv_is_empty_not_a_zero_quote(self):
        self.assertEqual(list(price_rows(HEADER.encode(), '2000-01-01', '2000-12-31')), [])
        with self.assertRaises(SourceError):
            list(price_rows(b'<html>challenge</html>', '2000-01-01', '2000-12-31'))

    def test_wrong_date_and_nonfinite_values_are_rejected(self):
        for row in (ROW.replace('2000', '1999'), ROW.replace(',11,', ',NaN,')):
            with self.assertRaises((ValueError, SourceError)):
                list(price_rows((HEADER + row).encode(), '2000-01-01', '2000-12-31'))

    def test_conflicting_duplicate_cannot_be_a_revision_within_same_source(self):
        with self.assertRaisesRegex(SourceError, 'Conflicting duplicate'):
            list(price_rows((HEADER + ROW + ROW.replace(',11,', ',13,')).encode(), '2000-01-01', '2000-12-31'))
        self.assertEqual(len(list(price_rows((HEADER + ROW + ROW).encode(), '2000-01-01', '2000-12-31'))), 1)

    def test_collection_quarantines_every_variant_of_conflicting_date(self):
        review = []
        body = (HEADER + ROW + ROW.replace(',11,', ',13,') + ROW.replace('3-January', '4-January')).encode()
        rows = list(price_rows(body, '2000-01-01', '2000-12-31', review))
        self.assertEqual([r[0] for r in rows], ['2000-01-04'])
        self.assertEqual(review[0]['session'], '2000-01-03')
        self.assertEqual({r['close'] for r in review[0]['source_rows']}, {'11','13'})

    def test_source_anomaly_is_preserved_until_warehouse_flags_it(self):
        anomalous = (HEADER + ROW.replace(',10,', ',20,')).encode()
        rows = list(price_rows(anomalous, '2000-01-01', '2000-12-31'))
        with tempfile.TemporaryDirectory() as folder:
            w = Warehouse(folder)
            try:
                cap = w.sources.capture('https://example.test/bse', anomalous); w.source(cap, body=anomalous)
                w.register('BSE:500001', asset_class='equity_alternate_exchange', symbol='TEST')
                day, value, payload = rows[0]; w.add('BSE:500001', day, cap['sha256'], value, **payload)
                stored = json.loads(w.db.execute('SELECT payload FROM observations').fetchone()[0])
                self.assertEqual(stored['open'], '20'); self.assertIn('OHLC_RANGE_INCONSISTENCY', stored['quality_flags'])
                self.assertEqual(w.summary()['series'][0]['asset_class'], 'equity_alternate_exchange')
            finally:
                w.db.close()

    def run_fixture(self, body, check):
        with tempfile.TemporaryDirectory() as folder:
            w = Warehouse(folder)
            member = dict(symbol='TEST', isin='INE000A01010')
            snapshot = dict(snapshot_id='members', observed_at_utc='2026-11-25', members=[member])
            w.db.execute('INSERT INTO snapshots VALUES(?,?,?)', ('members','nifty500',json.dumps(snapshot)))
            w.db.commit()
            master_body = json.dumps([self.master_row()]).encode()
            class FakeHTTP:
                def get(self, url, refresh=False):
                    from backtests.bse_collection import MASTER_URL, YEARS_URL
                    value = master_body if url == MASTER_URL else b'[{"YearValue":"2000"}]' if url == YEARS_URL else body
                    return w.sources.capture(url, value)
            try:
                result = collector.collect(w, FakeHTTP(), {'TEST'}, '2000-12-31', Path(folder)/'output')
                check(w, result, FakeHTTP())
            finally:
                w.db.close()

    def test_zero_byte_window_remains_review_without_invented_quotes(self):
        def check(w, result, http):
            self.assertEqual(result['inserted_source_versions'], 0)
            self.assertEqual(result['window_results'][0]['status'], 'RETURNED_ZERO_BYTES_REQUIRES_REVIEW')
            self.assertFalse(result['failures'])
            self.assertEqual(w.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0], 0)
        self.run_fixture(b'', check)

    def test_late_wrong_date_rolls_back_whole_window(self):
        def check(w, result, http):
            self.assertEqual(len(result['failures']), 1)
            self.assertEqual(w.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0], 0)
        self.run_fixture((HEADER + ROW + ROW.replace('2000', '1999')).encode(), check)

    def test_repeat_import_does_not_duplicate_exchange_history(self):
        def check(w, result, http):
            self.assertEqual(result['inserted_source_versions'], 1)
            again = collector.collect(w, http, {'TEST'}, '2000-12-31', w.root/'repeat')
            self.assertEqual(again['inserted_source_versions'], 0)
            self.assertEqual(w.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0], 1)
            self.assertEqual(w.db.execute('SELECT DISTINCT series_id FROM observations').fetchone()[0], 'BSE:500001')
        self.run_fixture((HEADER + ROW).encode(), check)


if __name__ == '__main__':
    unittest.main()
