import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.public_collection import Warehouse, archive_rows
spec = importlib.util.spec_from_file_location('retain_quotes', ROOT / 'scripts/retain_quarantined_quotes.py')
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)


class QuarantineRetentionTests(unittest.TestCase):
    def fixture(self, root):
        w = Warehouse(root)
        member = dict(symbol='TEST', isin='ISIN1', series='EQ')
        w.register('NSE:TEST', asset_class='equity', **member)
        w.db.execute('INSERT INTO snapshots VALUES(?,?,?)', ('members', 'nifty500', json.dumps(
            dict(observed_at_utc='2026-11-25', members=[member]))))
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as z:
            z.writestr('quote.csv', 'SYMBOL,SERIES,OPEN,HIGH,LOW,CLOSE,TOTTRDQTY,PREVCLOSE,TIMESTAMP\n'
                'TEST,EQ,51.5,55,54,55,1100,51.5,10-OCT-1995\n')
        body = buf.getvalue(); cap = w.sources.capture('https://example.test/bhav.csv.zip', body)
        w.source(cap, body=body)
        sid, day, value, payload = list(archive_rows(body, [member], '2026-11-24'))[0]
        w.issue(cap['sha256'], 'ROW_QUARANTINED', dict(series=sid, session=day,
            error='Invalid OHLC range', raw_values=payload))
        w.db.commit()
        evidence = dict(gaps=[dict(symbol='TEST', session=day, classification='eligible_row_present_requires_review',
            candidates=[dict(match_basis='current_symbol', eligible_series=True,
                contradictory_current_isin=False, source_sha256=cap['sha256'])])])
        return w, evidence

    def test_retains_source_values_with_flag_and_keeps_quarantine(self):
        with tempfile.TemporaryDirectory() as folder:
            w, evidence = self.fixture(folder)
            try:
                result = module.retain(w, evidence)
                self.assertEqual(result['added_distinct_sessions'], 1)
                payload = json.loads(w.db.execute('SELECT payload FROM observations').fetchone()[0])
                self.assertEqual((payload['open'], payload['low'], payload['close']), ('51.5','54','55'))
                self.assertIn('OHLC_RANGE_INCONSISTENCY', payload['quality_flags'])
                self.assertEqual(w.db.execute("SELECT COUNT(*) FROM issues WHERE code='ROW_QUARANTINED'").fetchone()[0], 1)
                self.assertEqual(module.retain(w, evidence)['added_distinct_sessions'], 0)
                self.assertEqual(w.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0], 1)
            finally:
                w.db.close()

    def test_absent_quarantine_proof_blocks_retention(self):
        with tempfile.TemporaryDirectory() as folder:
            w, evidence = self.fixture(folder)
            try:
                w.db.execute('DELETE FROM issues'); w.db.commit()
                result = module.retain(w, evidence)
                self.assertEqual(result['added_distinct_sessions'], 0)
                self.assertEqual(len(result['skipped']), 1)
            finally:
                w.db.close()

    def test_existing_quote_is_not_replaced(self):
        with tempfile.TemporaryDirectory() as folder:
            w, evidence = self.fixture(folder)
            try:
                w.add('NSE:TEST', '1995-10-10', 'other_source', '99'); w.db.commit()
                self.assertEqual(module.retain(w, evidence)['added_distinct_sessions'], 0)
                self.assertEqual(w.db.execute('SELECT value FROM observations').fetchone()[0], '99')
            finally:
                w.db.close()


if __name__ == '__main__':
    unittest.main()
