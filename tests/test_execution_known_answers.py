"""Reconcile manually specified answers; deliberately not an execution engine."""
import json
from decimal import Decimal as D
from pathlib import Path
import unittest


FIXTURE = Path(__file__).resolve().parents[1] / 'data/fixtures/execution_known_answers.json'


class ManualReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(FIXTURE.read_text())['cases']

    def test_cash_inventory_trades_and_equity_reconcile(self):
        for case in self.cases:
            with self.subTest(case=case['id']):
                expected = case['expected']
                cash, units = D(case['initial_cash']), 0
                balances, trades, opening = [cash], [], None
                for session, side, quantity, price, fee in expected['fills']:
                    price, fee = D(price), D(fee)
                    self.assertGreater(quantity, 0)
                    self.assertEqual(price % D('.01'), 0)
                    if side == 'buy':
                        self.assertIsNone(opening)
                        cash -= quantity * price + fee
                        units += quantity
                        opening = (quantity, price, fee)
                    else:
                        self.assertEqual(side, 'sell')
                        self.assertIsNotNone(opening)
                        q, entry, entry_fee = opening
                        self.assertEqual(q, quantity)
                        gross = quantity * (price - entry)
                        trades.append((quantity, entry, price, gross, gross-entry_fee-fee))
                        cash += quantity * price - fee
                        units -= quantity
                        opening = None
                    self.assertGreaterEqual(cash, 0)
                    balances.append(cash)
                self.assertEqual(balances, list(map(D, expected['cash_ledger'])))
                self.assertEqual(units, expected['end_units'])
                self.assertEqual(cash + units * D(expected['last_close']), D(expected['end_equity']))
                self.assertEqual(trades, [tuple([t[0]] + list(map(D, t[1:]))) for t in expected['closed_trades']])

    def test_inputs_are_valid_and_answers_do_not_fill_at_signal_close(self):
        for case in self.cases:
            with self.subTest(case=case['id']):
                sessions = [bar[0] for bar in case['bars']]
                self.assertEqual(len(sessions), len(set(sessions)))
                for _, op, hi, lo, close, volume in case['bars']:
                    self.assertLessEqual(lo, min(op, close))
                    self.assertGreaterEqual(hi, max(op, close))
                    self.assertGreater(lo, 0)
                    self.assertGreaterEqual(volume, 0)
                self.assertEqual(D(str(case['bars'][-1][4])), D(case['expected']['last_close']))
                buys = [o for o in case['orders'] if o[1] == 'buy']
                for session, side, *_ in case['expected']['fills']:
                    if side == 'buy':
                        self.assertTrue(any(sessions.index(session) == sessions.index(o[0])+1 for o in buys))

    def test_ambiguity_keeps_both_bounds_for_identical_inputs(self):
        cases = {c['id']: c for c in self.cases}
        lower = cases['both_touched_stop_first']
        upper = cases['both_touched_target_first']
        for field in ('bars', 'orders', 'bracket', 'initial_cash'):
            self.assertEqual(lower[field], upper[field])
        self.assertEqual(D(upper['expected']['end_equity'])-D(lower['expected']['end_equity']), D('150'))

    def test_required_reference_cases_present(self):
        ids = [c['id'] for c in self.cases]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({'rising_next_open', 'falling', 'flat', 'gap_stop', 'gap_target',
                         'both_touched_stop_first', 'both_touched_target_first',
                         'costs_exceed_gain', 'insufficient_cash_including_fee',
                         'open_at_end', 'adverse_slippage', 'invalid_entry_gap',
                         'zero_volume', 'last_close_signal'}.issubset(ids))


if __name__ == '__main__':
    unittest.main()
