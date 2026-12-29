from copy import deepcopy
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from backtests.bse_mapping_evidence import supplement_mappings
from backtests.data_store import DatasetStore


class DatedUnitMappingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.store = DatasetStore(self.root / 'bse_research')
        self.members = [dict(symbol='UNIT', isin='INE0FDU25010', name='Listed trust units')]
        self.row = dict(TradDt='2026-11-23', Src='BSE', Sgmt='CM', FinInstrmTp='STK',
                        FinInstrmId='543261', ISIN='INE0FDU25010', TckrSymb='UNIT',
                        SctySrs='IF', FinInstrmNm='Listed trust units')
        self.reviews = [dict(symbol='UNIT', status='no_exact_current_isin_match'),
                        dict(symbol='MISSING', status='no_exact_current_isin_match')]

    def capture(self, rows):
        body = io.StringIO()
        writer = csv.DictWriter(body, fieldnames=list(self.row))
        writer.writeheader()
        writer.writerows(rows)
        cap = self.store.capture('https://www.bseindia.com/download/BhavCopy/Equity/test.CSV', body.getvalue().encode())
        (self.root / 'bse_supplemental_mapping.json').write_text(json.dumps(dict(
            schema='bse-dated-unit-mapping-v1', sources=[dict(capture_id=cap['capture_id'],
            session='2026-11-23', symbols=['UNIT'])])))
        return cap

    def test_exact_dated_unit_match_preserves_primary_mapping_and_limitations(self):
        cap = self.capture([self.row])
        primary = [dict(nse_symbol='STOCK', bse_code='500001', isin='INE000A01010')]
        before = deepcopy(primary)
        mapped, review, sources = supplement_mappings(self.root, self.members, primary, self.reviews)
        self.assertEqual(primary, before)
        self.assertEqual(mapped[0], before[0])
        self.assertEqual(mapped[1]['bse_code'], '543261')
        self.assertEqual(mapped[1]['unit'], 'INR per listed unit')
        self.assertEqual(mapped[1]['mapping_source_sha256'], cap['sha256'])
        self.assertIn('unverified', mapped[1]['observation_identity_status'])
        self.assertEqual([r['symbol'] for r in review], ['MISSING'])
        self.assertTrue(Path(sources[0]['path']).is_file())

    def test_wrong_date_isin_series_or_exchange_cannot_supply_identity(self):
        for field, value in [('TradDt', '2026-11-22'), ('ISIN', 'INE000A01010'),
                             ('SctySrs', 'EQ'), ('Src', 'NSE'), ('FinInstrmId', 'invalid')]:
            with self.subTest(field=field):
                self.capture([dict(self.row, **{field: value})])
                with self.assertRaises(ValueError):
                    supplement_mappings(self.root, self.members, [], self.reviews)

    def test_ambiguous_isin_and_contradictory_existing_code_are_rejected(self):
        self.capture([self.row, dict(self.row, FinInstrmId='543262')])
        with self.assertRaises(ValueError):
            supplement_mappings(self.root, self.members, [], self.reviews)
        self.capture([self.row])
        existing = [dict(nse_symbol='UNIT', bse_code='543262', isin='INE0FDU25010')]
        with self.assertRaises(ValueError):
            supplement_mappings(self.root, self.members, existing, self.reviews)

    def test_tampered_capture_metadata_is_rejected(self):
        cap = self.capture([self.row])
        (self.store.root / 'captures' / (cap['capture_id'] + '.json')).write_text('{}')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            supplement_mappings(self.root, self.members, [], self.reviews)

    def test_no_registry_leaves_existing_workflow_unchanged(self):
        mapped, reviews, sources = supplement_mappings(self.root, self.members, [], self.reviews)
        self.assertEqual(mapped, [])
        self.assertEqual(reviews, self.reviews)
        self.assertEqual(sources, [])
