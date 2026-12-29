"""Compare generated executions to pre-existing manual answers and invariants."""
import json
import sys
from decimal import Decimal as D
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.execution import Bar, Config, Order, run, run_scenarios


def config(**overrides):
    settings = dict(initial_cash='2000', fee_per_fill='1', slippage='0',
                    tick='.01', sale_release_delay=0)
    return Config(**dict(settings, **overrides))


def bar(session, price='100', volume=1000):
    return Bar(session, price, price, price, price, volume)


def fixture_inputs(case):
    bars = tuple(Bar(*values) for values in case['bars'])
    bracket = case.get('bracket', {})
    orders = tuple(Order(str(i), session, side, quantity,
                         bracket.get('stop') if side == 'buy' else None,
                         bracket.get('target') if side == 'buy' else None)
                   for i, (session, side, quantity) in enumerate(case['orders']))
    settings = config(initial_cash=case['initial_cash'],
                      slippage=case.get('slippage_per_share', '0'),
                      branch=case.get('branch', 'stop_first'))
    return bars, tuple(b.session for b in bars), orders, settings


class ExecutionEngineTests(unittest.TestCase):
    def test_all_fourteen_preexisting_manual_references(self):
        cases = json.loads((ROOT / 'data/fixtures/execution_known_answers.json').read_text())['cases']
        for case in cases:
            with self.subTest(case=case['id']):
                result = run(*fixture_inputs(case))
                expected = case['expected']
                self.assertEqual([[f.session, f.side, f.quantity, f.price, f.fee] for f in result.fills],
                                 [[f[0], f[1], f[2], D(f[3]), D(f[4])] for f in expected['fills']])
                self.assertEqual([m.cash for m in result.cash_ledger], list(map(D, expected['cash_ledger'])))
                self.assertEqual([[t.entry.quantity, t.entry.price, t.exit.price, t.gross, t.net]
                                  for t in result.trades],
                                 [[t[0]] + list(map(D, t[1:])) for t in expected['closed_trades']])
                self.assertEqual(result.equity[-1].units, expected['end_units'])
                self.assertEqual(result.equity[-1].equity, D(expected['end_equity']))
                self.assertEqual(result.equity[-1].close, D(expected['last_close']))
                # Check rejection/boundary reasons as well as fill dollars.
                reasons = {d.reason for d in result.decisions} | {f.reason for f in result.fills}
                if result.ambiguous_sessions:
                    reasons.add('ambiguous_bar')
                self.assertTrue(set(expected['reasons']) <= reasons)

    def test_each_ledger_movement_and_equity_has_independent_reconciliation(self):
        bars = (bar('A'), bar('B'), bar('C', '110'), bar('D', '108'), bar('E', '112'))
        orders = (Order('entry', 'A', 'buy', 10), Order('exit', 'B', 'exit', 10),
                  Order('second', 'C', 'buy', 5))
        result = run(bars, tuple(b.session for b in bars), orders,
                     config(sale_release_delay=2))
        # Manual: buy1001 ->999; sell1099 ->2098 economic,999 available;
        # buy541 ->1557 economic,458 available; release1099 ->1557 available.
        self.assertEqual([(m.kind, m.economic_delta, m.spendable_delta, m.cash, m.spendable)
                          for m in result.cash_ledger],
                         [('initial', D(0), D(0), D(2000), D(2000)),
                          ('buy', D(-1001), D(-1001), D(999), D(999)),
                          ('sell', D(1099), D(0), D(2098), D(999)),
                          ('buy', D(-541), D(-541), D(1557), D(458)),
                          ('release', D(0), D(1099), D(1557), D(1557))])
        inventory, cash = 0, D(2000)
        for snapshot in result.equity:
            for fill in (f for f in result.fills if f.session == snapshot.session):
                direction = 1 if fill.side == 'buy' else -1
                inventory += direction * fill.quantity
                cash -= direction * fill.quantity * fill.price + fill.fee
            self.assertEqual(snapshot.cash, cash)
            self.assertEqual(snapshot.units, inventory)
            self.assertEqual(snapshot.equity, cash + inventory * snapshot.close)
        self.assertEqual(result.equity[-1].unrealised_net, D(19))

    def test_unsettled_sales_cannot_fund_entry(self):
        bars = tuple(bar(s) for s in 'ABCDE')
        orders = (Order('in', 'A', 'buy', 10), Order('out', 'B', 'exit', 10),
                  Order('too_early', 'C', 'buy', 10))
        result = run(bars, tuple('ABCDE'), orders,
                     config(initial_cash='1001', sale_release_delay=2))
        self.assertEqual(len(result.fills), 2)
        self.assertIn('insufficient_spendable_cash', [d.reason for d in result.decisions])
        self.assertEqual(result.equity[-1].cash, D(999))
        self.assertEqual(result.equity[-1].spendable, D(999))
        self.assertEqual(result.cash_ledger[2].release_session, 'E')

    def test_future_mutation_cannot_change_prefix_decisions_or_signals(self):
        bars = (bar('A', '99'), bar('B', '100'), bar('C', '101'),
                bar('D', '102'), bar('E', '103'))

        def study(history):
            # Test-only signal; no claim that this is a researched strategy.
            if len(history) == 2 and history[-1].close > history[-2].close:
                return (Order('probe', history[-1].session, 'buy', 2),)
            if len(history) == 4:
                return (Order('probe_exit', history[-1].session, 'exit', 2),)
            return ()

        first = run(bars, tuple('ABCDE'), (), config(), study)
        changed = run(bars[:3] + (bar('D', '50'), bar('E', '40')),
                      tuple('ABCDE'), (), config(), study)
        self.assertEqual(first.equity[:3], changed.equity[:3])
        self.assertEqual([f for f in first.fills if f.session in 'ABC'],
                         [f for f in changed.fills if f.session in 'ABC'])
        self.assertEqual([d for d in first.decisions if d.session in 'ABC'],
                         [d for d in changed.decisions if d.session in 'ABC'])
        self.assertNotEqual(first.equity[-1].equity, changed.equity[-1].equity)

    def test_callback_only_receives_completed_immutable_prefix(self):
        observed = []
        def signal(history):
            self.assertIsInstance(history, tuple)
            observed.append(tuple(b.session for b in history))
            return ()
        run(tuple(bar(s) for s in 'ABC'), tuple('ABC'), (), config(), signal)
        self.assertEqual(observed, [('A',), ('A', 'B'), ('A', 'B', 'C')])
        with self.assertRaises(ValueError):
            run((bar('A'), bar('B')), ('A', 'B'), (), config(),
                lambda history: (Order('bad', 'B', 'buy', 1),))

    def test_fees_cannot_improve_returns_on_identical_fills(self):
        bars = (bar('A'), bar('B'), bar('C', '110'))
        orders = (Order('in', 'A', 'buy', 5), Order('out', 'B', 'exit', 5))
        cheap = run(bars, tuple('ABC'), orders, config(fee_per_fill='0'))
        costly = run(bars, tuple('ABC'), orders, config(fee_per_fill='3'))
        self.assertEqual([(f.session, f.side, f.quantity, f.price) for f in cheap.fills],
                         [(f.session, f.side, f.quantity, f.price) for f in costly.fills])
        self.assertEqual(cheap.trades[0].net - costly.trades[0].net, D(6))
        self.assertEqual(cheap.equity[-1].equity-costly.equity[-1].equity, D(6))

    def test_exit_priority_no_reentry_and_no_pyramiding(self):
        bars = tuple(bar(s) for s in 'ABCD')
        orders = (Order('entry', 'A', 'buy', 2), Order('repeat', 'B', 'buy', 2),
                  Order('exit', 'C', 'exit', 2), Order('again', 'C', 'buy', 2))
        result = run(bars, tuple('ABCD'), orders, config())
        self.assertEqual([f.side for f in result.fills], ['buy', 'sell'])
        self.assertEqual([d.reason for d in result.decisions],
                         ['already_invested', 'no_same_session_reentry'])
        self.assertEqual(result.fills[-1].order_id, 'exit')

    def test_both_scenarios_keep_full_downstream_cash_paths(self):
        bars = (bar('A'), Bar('B', 100, 112, 94, 103, 1000), bar('C'))
        orders = (Order('bracket', 'A', 'buy', 10, '95', '110'),
                  Order('later', 'B', 'buy', 1))
        outcomes = run_scenarios(bars, tuple('ABC'), orders, config())
        self.assertEqual([outcomes[b].equity[-1].equity for b in ('stop_first', 'target_first')],
                         [D(1947), D(2097)])
        self.assertTrue(all(r.ambiguous_sessions == ('B',) for r in outcomes.values()))
        self.assertTrue(all(r.equity[-1].units == 1 for r in outcomes.values()))

    def test_tick_rounding_and_stop_slippage(self):
        bars = (bar('A'), Bar('B', 100, 101, 99, 100, 1000),
                Bar('C', 90, 94, 89, 92, 1000))
        result = run(bars, tuple('ABC'), (Order('entry', 'A', 'buy', 2, 95, 110),),
                     config(tick='.05', slippage='.03'))
        self.assertEqual([f.price for f in result.fills], [D('100.05'), D('89.95')])
        self.assertEqual(result.trades[0].net, D('-22.20'))

    def test_zero_volume_existing_position_keeps_protection_for_next_bar(self):
        bars = (bar('A'), bar('B'), bar('C', '90', 0), bar('D', '89'))
        result = run(bars, tuple('ABCD'), (Order('entry', 'A', 'buy', 2, 95, 110),), config())
        self.assertEqual([f.session for f in result.fills], ['B', 'D'])
        self.assertEqual(result.fills[-1].price, D(89))

    def test_unambiguous_intraday_brackets_and_opening_exit_priority(self):
        for high, low, expected, reason in [(104, 94, '95', 'intraday_stop'),
                                             (111, 99, '110', 'target_limit')]:
            with self.subTest(reason=reason):
                bars = (bar('A'), Bar('B', 100, high, low, 100, 1000))
                result = run(bars, tuple('AB'), (Order('in', 'A', 'buy', 2, 95, 110),), config())
                self.assertEqual(result.fills[-1].price, D(expected))
                self.assertEqual(result.fills[-1].reason, reason)
                self.assertEqual(result.ambiguous_sessions, ())
        bars = (bar('A'), bar('B'), Bar('C', 90, 115, 89, 100, 1000))
        result = run(bars, tuple('ABC'),
                     (Order('in', 'A', 'buy', 2, 95, 110), Order('out', 'B', 'exit', 2)), config())
        self.assertEqual(len(result.fills), 2)
        self.assertEqual(result.fills[-1].reason, 'opening_gap_stop')
        self.assertEqual(result.ambiguous_sessions, ())

    def test_seeded_varied_prices_match_separate_direct_arithmetic(self):
        import random
        rng = random.Random(20261123)
        # Arithmetic stress cases, not randomised strategy/null-model evidence.
        for _ in range(50):
            entry = D(rng.randint(500, 20000)) / 100
            exit_price = D(rng.randint(500, 20000)) / 100
            quantity = rng.randint(1, 20)
            fee = D(rng.randint(0, 100)) / 100
            bars = (bar('A'), bar('B', entry), bar('C', exit_price))
            result = run(bars, tuple('ABC'),
                         (Order('in', 'A', 'buy', quantity), Order('out', 'B', 'exit', quantity)),
                         config(initial_cash='100000', fee_per_fill=fee))
            net = (exit_price-entry) * quantity - 2*fee
            self.assertEqual(result.trades[0].net, net)
            self.assertEqual(result.equity[-1].equity, D(100000)+net)

    def test_sale_cash_stays_unspendable_beyond_dataset_end(self):
        bars = tuple(bar(s) for s in 'ABC')
        result = run(bars, tuple('ABC'),
                     (Order('in', 'A', 'buy', 10), Order('out', 'B', 'exit', 10)),
                     config(sale_release_delay=2))
        self.assertEqual(result.equity[-1].cash, D(1998))
        self.assertEqual(result.equity[-1].spendable, D(999))
        self.assertIsNone(result.cash_ledger[-1].release_session)

    def test_calendar_duplicate_order_partial_exit_and_bad_inputs_fail(self):
        with self.assertRaises(ValueError):
            run((bar('A'), bar('C')), tuple('ABC'), (), config())
        with self.assertRaises(ValueError):
            run((bar('A'), bar('A')), ('A', 'A'), (), config())
        with self.assertRaises(ValueError):
            run((bar('A'),), ('A',), (Order('x', 'A', 'buy', 1), Order('x', 'A', 'buy', 1)), config())
        with self.assertRaises(ValueError):
            run(tuple(bar(s) for s in 'ABC'), tuple('ABC'),
                (Order('x', 'A', 'buy', 2), Order('y', 'B', 'exit', 1)), config())
        for kwargs in ({'fee_per_fill': 'NaN'}, {'tick': '0'}, {'slippage': '-1'},
                       {'sale_release_delay': -1}, {'dataset_kind': 'historical'}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                config(**kwargs)
        with self.assertRaises(ValueError):
            Order('bad', 'A', 'buy', True)
        with self.assertRaises(ValueError):
            Bar('A', 100, 99, 98, 100, 10)


if __name__ == '__main__':
    unittest.main()
