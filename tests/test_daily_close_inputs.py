"""Known-answer synthetic fixtures; no statistical/performance evidence."""
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from backtests.daily_close_inputs import PROFILE, observation_digest, prepare_daily_close_inputs
from backtests.endpoint_input_readiness import COVERAGE_KINDS


class DailyCloseInputsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.proof = {}
        self.ref = self.source(b'synthetic reviewed issuer evidence')
        self.rows = [self.quote('2020-01-03', '100'), self.quote('2020-01-06', '50'),
                     self.quote('2020-01-07', '55')]
        self.request = dict(profile=PROFILE, series_id='NSE:X', requested_from='2020-01-01',
            requested_through='2020-01-10', expected_endpoint_sessions=['2020-01-03', '2020-01-07'],
            observation_selection='ALL_ACTUAL_FROZEN_CLOSE_OBSERVATIONS',
            return_clock='OBSERVED_CLOSE_PAIRS', required_fields=['close'], retrospective_only=True)
        common = dict(series_id='NSE:X', security_class='ORDINARY_FULLY_PAID_EQUITY',
            valid_from='2020-01-01', valid_to='2020-01-10', state='VERIFIED',
            references=[dict(source_sha256=self.ref, locator='synthetic reviewed sections')])
        self.identity = dict(common, schema='endpoint-economic-identity-evidence-v1',
            currency='INR', historical_economic_identity_supported=True)
        self.actions = dict(common, schema='endpoint-unit-action-coverage-v1',
            coverage_completeness='PRIMARY_SOURCE_BOUNDED_RECONCILIATION',
            coverage_kinds=sorted(COVERAGE_KINDS), events=[self.event()])

    def source(self, body):
        sha = hashlib.sha256(body).hexdigest()
        path = self.root / sha
        path.write_bytes(body)
        self.proof[sha] = dict(native_path=str(path), bytes=len(body))
        return sha

    def quote(self, day, close):
        f = io.StringIO()
        w = csv.DictWriter(f, fieldnames=['SYMBOL', 'SERIES', 'TIMESTAMP', 'ISIN', 'CLOSE'])
        w.writeheader()
        w.writerow(dict(SYMBOL='X', SERIES='EQ', TIMESTAMP=datetime.fromisoformat(day).strftime('%d-%b-%Y'), ISIN='', CLOSE=close))
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w') as z:
            z.writestr('quote.csv', f.getvalue())
        return dict(series_id='NSE:X', session=day, close=close, raw_symbol='X', trading_series='EQ',
            raw_isin='', source_sha256=self.source(b.getvalue()), source_member='quote.csv', source_csv_line=2)

    def event(self, kind='bonus', day='2020-01-06', numerator=2, denominator=1):
        row = dict(symbol='X', series='EQ', exDate=datetime.fromisoformat(day).strftime('%d-%b-%Y'), subject='Bonus 1:1')
        sha = self.source(json.dumps([row]).encode())
        return dict(event_id='unit-event', kind=kind, implemented=True, effective_on=day,
            new_units_per_old_unit=dict(numerator=numerator, denominator=denominator),
            references=[dict(source_sha256=self.ref, locator='synthetic implemented terms'),
                        dict(source_sha256=sha, locator='synthetic exchange row 1', raw_api_row=row)])

    def run_case(self, **kwargs):
        inventory = dict(state='VERIFIED', series_id='NSE:X', requested_from='2020-01-01',
            requested_through='2020-01-10', observation_count=len(self.rows),
            observation_digest_sha256=observation_digest(self.rows))
        clock = dict(schema='daily-return-clock-summary-v1', selection=dict(series_id='NSE:X',
            start=self.rows[0]['session'], end=self.rows[-1]['session'], observations=len(self.rows), pairs=len(self.rows)-1),
            readiness=dict(observed_close_ordinal='READY', elapsed_calendar_days='READY', certified_exchange_session='REVIEW'),
            elapsed_calendar_days=4, calendar_complete_certified=False)
        origin = datetime.fromisoformat(self.rows[0]['session']).date()
        date_rows = [dict(session=row['session'], source_sha256=[row['source_sha256']],
            observed_close_ordinal=i, elapsed_calendar_days=(datetime.fromisoformat(row['session']).date()-origin).days,
            reference_observed=True, scheduled_special_open=False, certified_exchange_session_ordinal=None)
            for i, row in enumerate(self.rows)]
        clock['observation_date_sources_sha256'] = observation_digest(date_rows)
        args = dict(request=self.request, observations=self.rows, identity_evidence=self.identity,
            action_evidence=self.actions, source_proof=self.proof, observation_inventory=inventory, clock_evidence=clock, clock_date_rows=date_rows)
        args.update(kwargs)
        return prepare_daily_close_inputs(**args)

    def test_bonus_known_answer_keeps_raw_closes_and_unit_basis(self):
        result = self.run_case()
        self.assertEqual(result['state'], 'INPUTS_READY')
        self.assertEqual([r['close'] for r in result['raw_close_vector']], ['100', '50', '55'])
        self.assertEqual([r['eligible_units_per_initial_close_unit']['numerator'] for r in result['row_unit_basis']], [1, 2, 2])
        self.assertEqual([p['eligible_unit_multiplier']['numerator'] for p in result['pair_inputs']], [2, 1])
        self.assertEqual([p['elapsed_calendar_days'] for p in result['pair_inputs']], [3, 1])
        self.assertFalse(result['economic_returns_computed'])
        self.assertNotIn('return', result['pair_inputs'][0])

    def test_split_known_answer(self):
        self.actions['events'] = [self.event(kind='split', numerator=5)]
        self.assertEqual(self.run_case()['pair_inputs'][0]['eligible_unit_multiplier'], dict(numerator=5, denominator=1))

    def test_event_on_left_close_not_reapplied(self):
        self.actions['events'] = [self.event(day='2020-01-03')]
        result = self.run_case()
        self.assertEqual(result['state'], 'INPUTS_READY')
        self.assertEqual([p['eligible_unit_multiplier']['numerator'] for p in result['pair_inputs']], [1, 1])

    def test_event_on_final_close_applies_to_final_pair(self):
        self.actions['events'] = [self.event(day='2020-01-07')]
        self.assertEqual([p['eligible_unit_multiplier']['numerator'] for p in self.run_case()['pair_inputs']], [1, 2])

    def test_missing_event_day_is_review_without_insertion(self):
        self.rows.pop(1)
        result = self.run_case()
        self.assertEqual(result['state'], 'REVIEW')
        self.assertIn('EVENT_DAY_CLOSE_NOT_OBSERVED:2020-01-06', result['missing_requirements'])
        self.assertEqual(result['observation_count'], 2)
        self.assertEqual(result['pair_inputs'][0]['eligible_unit_multiplier']['numerator'], 2)

    def test_missing_calendar_does_not_become_full_session_pass(self):
        result = self.run_case()
        self.assertEqual(result['state'], 'INPUTS_READY')
        self.assertFalse(result['full_session_clock_certified'])
        self.assertEqual(result['clock_evidence']['readiness']['certified_exchange_session'], 'REVIEW')

    def test_missing_independent_clock_review(self):
        self.assertEqual(self.run_case(clock_evidence={})['state'], 'REVIEW')

    def test_wrong_clock_elapsed_review(self):
        clock = self.run_case()['clock_evidence']
        clock['elapsed_calendar_days'] = 3
        self.assertEqual(self.run_case(clock_evidence=clock)['state'], 'REVIEW')

    def test_same_count_endpoints_different_middle_clock_date_review(self):
        result = self.run_case()
        clock = dict(result['clock_evidence'])
        # A coherent but different clock has equal endpoints/count and elapsed
        # sum. Its own valid digest must not substitute for exact date binding.
        date_rows = [dict(session=r['session'], source_sha256=[r['source_sha256']],
            observed_close_ordinal=i,
            elapsed_calendar_days=(datetime.fromisoformat(r['session'])-datetime.fromisoformat('2020-01-03')).days,
            reference_observed=True, scheduled_special_open=False, certified_exchange_session_ordinal=None)
            for i, r in enumerate(self.rows)]
        date_rows[1]['session'] = '2020-01-05'
        date_rows[1]['elapsed_calendar_days'] = 2
        clock['observation_date_sources_sha256'] = observation_digest(date_rows)
        altered = self.run_case(clock_evidence=clock, clock_date_rows=date_rows)
        self.assertEqual(altered['state'], 'REVIEW')
        self.assertIn('EXACT_OBSERVATION_DATE_SOURCE_CLOCK_BINDING', altered['missing_requirements'])

    def test_clock_source_hash_mismatch_review(self):
        clock = self.run_case()['clock_evidence']
        clock['observation_date_sources_sha256'] = '0' * 64
        self.assertEqual(self.run_case(clock_evidence=clock)['state'], 'REVIEW')

    def test_clock_digest_bound_to_preparation(self):
        result = self.run_case()
        self.assertEqual(result['validated_clock_rows_sha256'], result['clock_evidence']['observation_date_sources_sha256'])

    def test_missing_clock_date_rows_review(self):
        self.assertEqual(self.run_case(clock_date_rows=[])['state'], 'REVIEW')

    def test_low_conflict_retained_close_conflict_blocks(self):
        conflict = dict(symbol='X', session='2020-01-06', fields=['LOW'], status='unresolved')
        result = self.run_case(conflicts=[conflict])
        self.assertEqual(result['state'], 'INPUTS_READY')
        self.assertEqual(result['retained_nonblocking_conflicts'][0]['status'], 'unresolved')
        self.assertFalse(result['global_ohlc_waiver'])
        conflict['fields'] = ['CLOSE']
        self.assertEqual(self.run_case(conflicts=[conflict])['state'], 'BLOCKED')

    def test_all_closes_native_verified(self):
        self.rows[1]['close'] = '51'
        self.assertEqual(self.run_case()['state'], 'BLOCKED')

    def test_wrong_ticker_rejected(self):
        self.rows[1]['raw_symbol'] = 'Y'
        with self.assertRaises(ValueError):
            self.run_case()

    def test_dividend_and_reinvestment_excluded(self):
        result = self.run_case()
        self.assertFalse(result['cash_distributions_included'])
        self.assertFalse(result['dividend_reinvestment_assumed'])
        self.assertFalse(result['total_return_admitted'])
        self.assertFalse(result['execution_admitted'])
        self.assertFalse(result['holder_credit_or_sellability_certified'])

    def test_unknown_mandatory_claim_blocks(self):
        self.actions['events'][0]['kind'] = 'rights'
        self.assertEqual(self.run_case()['state'], 'BLOCKED')

    def test_incomplete_claim_categories_review(self):
        self.actions['coverage_kinds'].remove('other_held_unit_or_claim_change')
        self.assertEqual(self.run_case()['state'], 'REVIEW')

    def test_source_bounds_identity_and_actions(self):
        self.identity['valid_from'] = '2020-01-04'
        self.assertEqual(self.run_case()['state'], 'REVIEW')
        self.identity['valid_from'] = '2020-01-01'
        self.actions['valid_to'] = '2020-01-06'
        self.assertEqual(self.run_case()['state'], 'REVIEW')

    def test_source_tamper_blocks(self):
        Path(self.proof[self.rows[1]['source_sha256']]['native_path']).write_bytes(b'changed')
        self.assertEqual(self.run_case()['state'], 'BLOCKED')

    def test_exchange_date_not_allotment_date(self):
        self.actions['events'][0]['effective_on'] = '2020-01-07'
        self.assertEqual(self.run_case()['state'], 'BLOCKED')

    def test_copied_event_ref_must_exist_in_native_source(self):
        self.actions['events'][0]['references'][1]['raw_api_row']['exDate'] = '07-Jan-2020'
        self.assertEqual(self.run_case()['state'], 'BLOCKED')

    def test_missing_event_date_proof_review(self):
        self.actions['events'][0]['references'].pop()
        self.assertEqual(self.run_case()['state'], 'REVIEW')

    def test_all_observation_inventory_required(self):
        self.assertEqual(self.run_case(observation_inventory={})['state'], 'REVIEW')

    def test_unsorted_duplicate_or_changed_endpoints_rejected(self):
        self.rows.reverse()
        with self.assertRaises(ValueError):
            self.run_case()

    def test_total_return_and_causal_requests_rejected(self):
        for key in ('total_return_requested', 'execution_admitted', 'causal_sample_selection_admitted'):
            with self.assertRaises(ValueError):
                self.run_case(request=dict(self.request, **{key: True}))

    def test_preparation_binds_full_vector(self):
        first = self.run_case()['preparation_id']
        self.rows[1]['close'] = '51'
        self.assertNotEqual(first, self.run_case()['preparation_id'])


if __name__ == '__main__':
    unittest.main()
