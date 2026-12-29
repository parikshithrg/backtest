import unittest
from datetime import date, timedelta

from backtests.exploratory_data import build_from_rows, event_plan


def rows(n=130):
    return [((date(2010, 1, 1) + timedelta(days=i)).isoformat(), 'a' * 64,
             dict(open='100', high='102', low='99', close='101', volume='10000',
                  price_basis='exchange_reported_unadjusted', trading_series='EQ', raw_isin=''))
            for i in range(n)]


def event(day, subject, kinds, identity='event'):
    return dict(ex_date=day, subject_as_returned=subject, kinds=kinds,
                event_id=identity, series_as_returned='EQ')


class ExploratoryAdapterTests(unittest.TestCase):
    def test_blank_isin_is_flag_not_block(self):
        value = build_from_rows('TEST', rows())
        self.assertEqual(value['retained_rows'], 130)
        self.assertEqual(len(value['episodes']), 1)
        self.assertIn('BLANK_NATIVE_ISIN_RETAINED', value['flags'])
        self.assertFalse(value['strict_execution_admitted'])

    def test_invalid_bar_splits_without_carry(self):
        values = rows()
        values[65][2]['low'] = '110'
        value = build_from_rows('TEST', values)
        self.assertEqual([len(e['rows']) for e in value['episodes']], [65, 64])
        self.assertEqual(value['invalid_or_conflicting_rows'], 1)
        self.assertEqual(value['excluded_rows'], 1)

    def test_known_complex_action_splits_but_keeps_exdate_bar(self):
        values = rows()
        value = build_from_rows('TEST', values, [event(values[65][0], 'Rights 1:2', ['rights'])])
        self.assertEqual([len(e['rows']) for e in value['episodes']], [65, 65])
        self.assertEqual(value['episodes'][1]['window'][0], values[65][0])
        self.assertEqual(value['retained_rows'], 130)

    def test_duplicate_unit_terms_not_double_applied(self):
        actions, barriers = event_plan('TEST', [event('2010-02-01', 'Bonus 1:1', ['bonus'], 'a'),
                                               event('2010-02-01', 'Bonus 1:1', ['bonus'], 'b')])
        self.assertEqual(barriers, [])
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0]['multiplier'], 2)

    def test_fractional_and_compound_not_silently_rounded(self):
        actions, barriers = event_plan('TEST', [event('2010-02-01', 'Bonus 1:2', ['bonus'])])
        self.assertEqual(actions, [])
        self.assertEqual(barriers[0]['reason'], 'UNSUPPORTED_FRACTIONAL_UNIT_EVENT')
        actions, barriers = event_plan('TEST', [event('2010-02-01', 'Split 10 to 2 Bonus 1:1', ['bonus', 'split'])])
        self.assertEqual(actions, [])
        self.assertEqual(barriers[0]['reason'], 'UNSUPPORTED_COMPOUND_UNIT_EVENT')

    def test_conflicting_factors_are_barrier(self):
        actions, barriers = event_plan('TEST', [event('2010-02-01', 'Bonus 1:1', ['bonus'], 'a'),
                                               event('2010-02-01', 'Bonus 2:1', ['bonus'], 'b')])
        self.assertEqual(actions, [])
        self.assertEqual(barriers[0]['reason'], 'UNRESOLVED_OR_CONFLICTING_UNIT_TERMS')

    def test_abbreviated_compound_notice_cannot_disappear_as_dividend(self):
        actions, barriers = event_plan('SUNTV', [event('2007-07-23',
            'Agm/Spl/Bon-1:1/Div-20%', ['dividend'])])
        self.assertEqual(actions, [])
        self.assertEqual(barriers[0]['reason'], 'UNSUPPORTED_COMPOUND_UNIT_EVENT')
        self.assertEqual(barriers[0]['kinds'], ['bonus', 'split'])

    def test_special_dividend_is_not_a_unit_split(self):
        for subject in ['Div-F Re.0.90+Spl Re.1', 'Fin Div-60% + Spl Div-40%',
                        'Agm/Div Fin-55% + Spl-25%', 'Spl Interim Dividend-25%']:
            self.assertEqual(event_plan('TEST', [event('2010-02-01', subject, ['dividend'])]), ([], []))

    def test_literal_abbreviated_bonus_and_unresolved_facevalue_notice(self):
        actions, barriers = event_plan('TEST', [event('2010-02-01', 'Div-Rs5/Bon 5:1', ['dividend'])])
        self.assertEqual(barriers, [])
        self.assertEqual(actions[0]['multiplier'], 6)
        actions, barriers = event_plan('TEST', [event('2010-02-01', 'Fv Spl-Rs10tore1', ['unknown'])])
        self.assertEqual(actions, [])
        self.assertEqual(barriers[0]['reason'], 'UNRESOLVED_OR_CONFLICTING_UNIT_TERMS')

    def test_bonus_debentures_and_arrangements_are_not_equity_unit_factors(self):
        for subject, kinds in [('Scheme Of Arrangement - Bonus Debentures 6:1', ['bonus']),
                               ('Scheme Of Arrangement - Bonus Ncrps 4:1', ['bonus']),
                               ('Scheme Of Arrangement', ['unknown']),
                               ('Bonus Debentures 1:1', ['bonus'])]:
            actions, barriers = event_plan('TEST', [event('2010-02-01', subject, kinds)])
            self.assertEqual(actions, [])
            self.assertEqual(barriers[0]['reason'], 'UNSUPPORTED_SCHEME_OR_NONCASH_SECURITY_CLAIM')

    def test_three_trusts_remain_visible_unsupported(self):
        value = build_from_rows('BIRET', rows())
        self.assertEqual(value['status'], 'UNSUPPORTED_ASSET_SCOPE')
        self.assertEqual(value['source_rows'], 130)
        self.assertEqual(value['episodes'], [])

    def test_short_chunks_retained_in_exclusion_accounting(self):
        values = rows(100)
        value = build_from_rows('TEST', values, [event(values[30][0], 'Demerger', ['demerger'])])
        self.assertEqual(value['retained_rows'], 70)
        self.assertEqual(value['short_episode_rows'], 30)
        self.assertEqual(value['source_rows'], value['retained_rows'] + value['excluded_rows'])


if __name__ == '__main__':
    unittest.main()
