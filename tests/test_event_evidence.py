import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.event_evidence import event_blockers, verified_value


def fact(value, status='primary_verified'):
    return dict(value=value, status=status, source_url='https://example.invalid/synthetic-primary-fixture')


def dividend():
    # Synthetic metadata test; not an actual historical event.
    return dict(kind='dividend', parent_symbol='TEST', fields=dict(
        ex_on=fact('2020-02-10'), known_on=fact('2020-02-01'),
        release_on=fact('2020-02-20'), cash_per_unit=fact('2')))


class EventEvidenceTests(unittest.TestCase):
    def test_complete_synthetic_metadata_is_distinct_from_historical_admission(self):
        self.assertEqual(event_blockers(dividend()), ())
        self.assertEqual(event_blockers(dict(kind='split')), ('unsupported_event_kind',))

    def test_vendor_dates_and_document_receipt_cannot_be_promoted(self):
        event = dividend()
        event['fields']['ex_on'] = fact('2020-02-10', 'vendor_candidate')
        self.assertIn('missing_or_unverified:ex_on', event_blockers(event))
        self.assertIsNone(verified_value(event, 'ex_on'))
        event['fields']['known_on'] = fact('2026-11-23')
        event['fields']['ex_on'] = fact('2020-02-10')
        self.assertIn('not_known_before_ex_session', event_blockers(event))

    def test_same_date_knowledge_and_early_cash_release_rejected(self):
        event = dividend()
        event['fields']['known_on'] = fact('2020-02-10')
        event['fields']['release_on'] = fact('2020-02-09')
        self.assertIn('not_known_before_ex_session', event_blockers(event))
        self.assertIn('release_before_ex_session', event_blockers(event))

    def test_invalid_dates_amounts_and_unsourced_values_rejected(self):
        for value in ['NaN', 'Infinity', '-2', '0', 'garbage']:
            event = dividend()
            event['fields']['cash_per_unit'] = fact(value)
            self.assertIn('invalid_positive_amount:cash_per_unit', event_blockers(event))
        event = dividend()
        event['fields']['release_on'] = fact('2020-02-31')
        self.assertIn('invalid_date:release_on', event_blockers(event))
        event['fields']['ex_on']['source_url'] = ''
        self.assertIn('missing_or_unverified:ex_on', event_blockers(event))

    def test_demerger_delivery_is_not_inferred_from_credit_or_listing(self):
        event = dividend()
        event['kind'] = 'demerger'
        event['fields'].update(ratio=fact('1:1'), resulting_symbols=fact(['CHILD']),
                               issuer_credit_on=fact('2020-02-18'), exchange_trading_on=fact('2020-02-20'))
        del event['fields']['release_on']
        self.assertIn('missing_or_unverified:release_on', event_blockers(event))
        event['fields']['resulting_symbols'] = fact(['TEST'])
        self.assertIn('invalid_resulting_symbols', event_blockers(event))
        event['fields']['ratio'] = fact('0:1')
        self.assertIn('invalid_ratio', event_blockers(event))

    def test_rights_amounts_alone_do_not_define_calls_or_expiry(self):
        event = dividend()
        event['kind'] = 'rights'
        event['fields'].update(ratio=fact('1:15'), subscription_price=fact('1257'))
        issues = event_blockers(event)
        self.assertIn('missing_or_unverified:call_schedule', issues)
        self.assertIn('missing_or_unverified:rights_expiry_on', issues)

    def test_registry_build_is_deterministic_and_preserves_candidates(self):
        spec = importlib.util.spec_from_file_location('registry_builder', ROOT/'scripts/build_reliance_event_registry.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        first, second = module.build(), module.build()
        self.assertEqual(first, second)
        self.assertEqual(len(first), 33)
        self.assertEqual(len({e['id'] for e in first}), 33)
        self.assertEqual(sum(e['kind'] == 'dividend' for e in first), 27)
        older = [e for e in first if e['id'].startswith('dividend-fy-')]
        self.assertEqual(len(older), 5)
        self.assertTrue(all(e['fields']['ex_on']['value'] is None for e in older))
        self.assertEqual([e for e in older if e['financial_year']=='2000-01'][0]['fields']['cash_per_unit']['value'], '4.25')
        self.assertTrue(all(e['metadata_status']=='INCOMPLETE' for e in first))
        self.assertTrue(all(e['fields']['cash_per_unit']['value'] != '3.5' for e in first
                            if e['id']=='dividend-2021-06-11'))

    def test_actual_jio_facts_keep_distinct_dates_and_parent_auction(self):
        registry = json.loads((ROOT/'data/processed/RELIANCE/event_evidence_registry.json').read_text())
        event = next(e for e in registry['events'] if e['id']=='demerger-2023-07-20')
        self.assertEqual(verified_value(event, 'issuer_credit_on'), '2023-08-10')
        self.assertEqual(verified_value(event, 'exchange_trading_on'), '2023-08-21')
        self.assertIsNone(verified_value(event, 'release_on'))
        self.assertEqual(registry['listing_day_observation']['row']['SERIES'], 'BE')
        self.assertEqual(registry['listing_day_observation']['row']['CLOSE'], '248.9')
        self.assertEqual(registry['strategy_admission'], 'NOT_ADMITTED')
        self.assertTrue(any(o['type']=='special_parent_auction' for o in event['observations']))


if __name__ == '__main__':
    unittest.main()
