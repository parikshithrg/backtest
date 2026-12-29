from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest


path = Path(__file__).resolve().parents[1] / 'scripts/check_bse_sources.py'
spec = importlib.util.spec_from_file_location('bse_source_comparison', path)
comparison = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comparison)


class ConflictComparisonTests(unittest.TestCase):
    def setUp(self):
        self.reviews = [
            dict(session='2000-01-03', source_rows=[
                dict(open='10', close='11', volume='100'),
                dict(open='10', close='12', volume='120')]),
            dict(session='2000-07-03', source_rows=[
                dict(open='20', close='21', volume='200'),
                dict(open='20', close='22', volume='220')])]

    def test_date_and_variant_order_do_not_change_comparison(self):
        before = deepcopy(self.reviews)
        reordered = [dict(session=r['session'], source_rows=list(reversed(r['source_rows'])))
                     for r in reversed(self.reviews)]
        self.assertEqual(comparison.canonical_conflicts(self.reviews),
                         comparison.canonical_conflicts(reordered))
        self.assertEqual(self.reviews, before)

    def test_changed_price_volume_missing_variant_or_date_still_differ(self):
        mutations = []
        for field, value in [('close', '13'), ('volume', '121')]:
            changed = deepcopy(self.reviews)
            changed[0]['source_rows'][1][field] = value
            mutations.append(changed)
        missing = deepcopy(self.reviews)
        missing[0]['source_rows'].pop()
        mutations.extend([missing, deepcopy(self.reviews[:1])])
        for changed in mutations:
            with self.subTest(changed=changed):
                self.assertNotEqual(comparison.canonical_conflicts(self.reviews),
                                    comparison.canonical_conflicts(changed))
