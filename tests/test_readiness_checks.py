import copy
import hashlib
import json
import unittest

from backtests.readiness_checks import audit_stock


def row(day='2000-01-03', sha='a' * 64, **changes):
    payload = dict(open='10', high='12', low='9', close='11', volume='100',
                   raw_isin='INE000A01010', raw_symbol='EXAMPLE', trading_series='EQ',
                   price_basis='exchange_reported_unadjusted')
    payload.update(changes)
    body = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    return dict(session=day, sha=sha, value=payload['close'], payload=body,
                payload_hash=hashlib.sha256(body.encode()).hexdigest())


class ReadinessCheckTests(unittest.TestCase):
    def test_clean_raw_rows_are_candidates_not_backtest_admission(self):
        rows = [row('2000-01-03'), row('2000-01-04')]
        original = copy.deepcopy(rows)
        result = audit_stock('EXAMPLE', rows, dict(source_integrity_verified=True, units_verified=True))
        self.assertEqual(rows, original)
        self.assertEqual(result['checks']['ohlcv_and_units'], 'PASS')
        self.assertEqual(result['checks']['source_versions_and_conflicts'], 'PASS')
        self.assertEqual(result['identity_state'], 'REVIEW')
        self.assertEqual(result['actions_state'], 'REVIEW')
        self.assertEqual(result['audit_state'], 'REVIEW')
        self.assertEqual(result['candidate_observed_windows'][0]['observations'], 2)
        self.assertEqual(result['verified_usable_windows'], [])
        self.assertFalse(result['backtesting_admitted'])

    def test_conflicting_high_and_previous_close_are_not_latest_source_choices(self):
        for changes in [dict(high='13'), dict(previous_close='8')]:
            result = audit_stock('EXAMPLE', [row(), row(sha='b' * 64, **changes)])
            self.assertEqual(result['source_conflicts'], 1)
            self.assertEqual(result['selected_structurally_valid_sessions'], 0)
            self.assertEqual(result['audit_state'], 'BLOCKED')

    def test_equivalent_versions_and_input_order_are_deterministic(self):
        rows = [row(sha='b' * 64), row(sha='a' * 64)]
        one = audit_stock('EXAMPLE', rows)
        two = audit_stock('EXAMPLE', reversed(rows))
        self.assertEqual(one, two)
        self.assertEqual(one['source_conflicts'], 0)
        self.assertEqual(one['sessions'], 1)
        self.assertEqual(one['equivalent_extra_versions'], 1)

    def test_original_payload_bytes_hash_is_required(self):
        bad = row()
        bad['payload_hash'] = 'f' * 64
        result = audit_stock('EXAMPLE', [bad])
        self.assertEqual(result['finding_counts']['PAYLOAD_HASH_MISMATCH'], 1)
        self.assertEqual(result['checks']['source_versions_and_conflicts'], 'BLOCKED')
        self.assertFalse(result['candidate_observed_windows'])

    def test_missing_original_payload_bytes_cannot_pass_integrity(self):
        item = row()
        item['payload'] = json.loads(item['payload'])
        result = audit_stock('EXAMPLE', [item], dict(source_integrity_verified=True))
        self.assertEqual(result['checks']['source_versions_and_conflicts'], 'REVIEW')
        item['payload_bytes'] = json.dumps(item['payload'], sort_keys=True, separators=(',', ':'))
        self.assertEqual(audit_stock('EXAMPLE', [item], dict(source_integrity_verified=True))['checks']['source_versions_and_conflicts'], 'PASS')

    def test_ohlcv_invalid_values_are_excluded_without_repair(self):
        for changes in [dict(high='8'), dict(close='0'), dict(low='NaN'),
                        dict(volume='-1'), dict(volume='1.5'), dict(open=None), dict(turnover='Infinity')]:
            with self.subTest(changes=changes):
                result = audit_stock('EXAMPLE', [row(**changes)])
                self.assertEqual(result['finding_counts']['INVALID_OHLCV'], 1)
                self.assertEqual(result['checks']['ohlcv_and_units'], 'BLOCKED')
                self.assertFalse(result['candidate_observed_windows'])
                self.assertFalse(result['price_repairs_applied'])

    def test_known_missing_dates_split_observed_candidates(self):
        result = audit_stock('EXAMPLE', [row('2000-01-03'), row('2000-01-05')],
                             dict(unresolved_cases=[dict(session='2000-01-04')]))
        self.assertEqual(result['unresolved_gaps'], 1)
        self.assertEqual([w['observations'] for w in result['candidate_observed_windows']], [1, 1])
        self.assertEqual(result['checks']['calendar_gaps_and_coverage'], 'REVIEW')

    def test_unresolved_calendar_and_expected_absence_split_windows(self):
        for context in [dict(unresolved_calendar_dates=['2000-01-04']),
                        dict(expected_sessions=['2000-01-03', '2000-01-04', '2000-01-05'], calendar_verified=True)]:
            result = audit_stock('EXAMPLE', [row('2000-01-03'), row('2000-01-05')], context)
            self.assertEqual(len(result['candidate_observed_windows']), 2)
            self.assertEqual(result['checks']['calendar_gaps_and_coverage'], 'REVIEW')

    def test_identity_transition_and_explicit_action_date_start_new_segments(self):
        for newer, context in [(row('2000-01-04', raw_isin='INE000A01028'), {}),
                               (row('2000-01-04', raw_symbol='RENAMED'), {}),
                               (row('2000-01-04'), dict(corporate_action_dates=['2000-01-04']))]:
            result = audit_stock('EXAMPLE', [row(), newer], context)
            self.assertEqual(len(result['candidate_observed_windows']), 2)
            self.assertEqual(result['verified_usable_windows'], [])

    def test_large_jump_is_review_boundary_not_automatic_price_error(self):
        result = audit_stock('EXAMPLE', [row(), row('2000-01-04', open='20', high='22', low='19', close='21')])
        self.assertEqual(result['finding_counts']['LARGE_OBSERVED_RETURN_REVIEW'], 1)
        self.assertEqual(result['ohlcv_flags'], 0)
        self.assertEqual(len(result['candidate_observed_windows']), 2)

    def test_unknown_identity_actions_require_evidence_even_with_flags(self):
        context = dict(identity_verified=True, corporate_actions_verified=True)
        result = audit_stock('EXAMPLE', [row()], context)
        self.assertEqual(result['identity_state'], 'REVIEW')
        self.assertEqual(result['actions_state'], 'REVIEW')
        result = audit_stock('EXAMPLE', [row(raw_isin='')], context | dict(identity_evidence=['native']))
        self.assertEqual(result['identity_state'], 'REVIEW')

    def test_published_flags_bad_dates_duplicate_versions_and_bad_source(self):
        flagged = audit_stock('EXAMPLE', [row(quality_flags=['SOURCE_ANOMALY'])])
        self.assertEqual(flagged['checks']['ohlcv_and_units'], 'BLOCKED')
        invalid = row()
        invalid['session'] = '2000-99-01'
        self.assertEqual(audit_stock('EXAMPLE', [invalid])['finding_counts']['INVALID_SESSION'], 1)
        duplicate = audit_stock('EXAMPLE', [row(), row()])
        self.assertEqual(duplicate['checks']['source_versions_and_conflicts'], 'BLOCKED')
        failed = audit_stock('EXAMPLE', [row()], dict(source_integrity={'a' * 64: False}))
        self.assertEqual(failed['checks']['source_versions_and_conflicts'], 'BLOCKED')
        self.assertEqual(failed['candidate_observed_windows'], [])

    def test_basis_transition_splits_candidates(self):
        result = audit_stock('EXAMPLE', [row(), row('2000-01-04', price_basis='adjusted')])
        self.assertEqual(len(result['candidate_observed_windows']), 2)
        self.assertEqual(result['finding_counts']['PRICE_BASIS_TRANSITION'], 1)

    def test_limited_findings_are_deterministic_for_reversed_bad_rows(self):
        rows = [row('2000-01-' + str(i).zfill(2), raw_isin='') for i in range(1, 25)]
        one = audit_stock('EXAMPLE', rows)
        two = audit_stock('EXAMPLE', reversed(rows))
        self.assertEqual(one, two)
        self.assertEqual(one['finding_counts']['HISTORICAL_ISIN_UNVERIFIED'], 24)
        self.assertEqual(sum(x['code'] == 'HISTORICAL_ISIN_UNVERIFIED' for x in one['findings']), 12)


if __name__ == '__main__':
    unittest.main()
