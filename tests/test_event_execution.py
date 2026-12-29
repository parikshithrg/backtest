"""Multi-session action/execution checks against predeclared manual references."""
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from backtests.corporate_actions import Action
from backtests.execution import Bar, Config, Order, run, run_scenarios

FIXTURE = json.loads((ROOT/'data/fixtures/event_execution_known_answers.json').read_text())


def inputs(case):
    sessions = tuple(FIXTURE['sessions'])
    bars = tuple(Bar(s, p, p, p, p, 1000) for s, p in zip(sessions, case['closes']))
    orders = tuple(Order(str(i), sessions[index], side, qty)
                   for i, (index, side, qty) in enumerate(case['orders']))
    event = case['event']
    release = date.fromisoformat(sessions[event['release_index']]) if event['release_index'] is not None else None
    action = Action('event', event['kind'], 'TEST', date.fromisoformat(sessions[event['ex_index']]),
                    date.fromisoformat(sessions[0]), 'synthetic predeclared notice',
                    numerator=D(event.get('numerator', '1')), denominator=D(event.get('denominator', '1')),
                    cash_per_unit=D(event.get('cash_per_unit', '0')),
                    payable_on=release if event['kind']=='dividend' else None,
                    tradable_on=release if event['kind']=='bonus' else None)
    cfg = Config(FIXTURE['capital'], FIXTURE['fee_per_fill'], '0', '.01', 0)
    return bars, sessions, orders, cfg, action


def execute(case, **overrides):
    bars, sessions, orders, cfg, action = inputs(case)
    settings = dict(actions=(action,), instrument='TEST', event_policy=FIXTURE['policy'])
    settings.update(overrides)
    return run(bars, sessions, orders, cfg, **settings)


class EventExecutionTests(unittest.TestCase):
    def test_six_predeclared_reference_paths(self):
        for case in FIXTURE['cases']:
            with self.subTest(case=case['id']):
                result, expected = execute(case), case['expected']
                for name, actual in [('cash',[s.cash for s in result.equity]),
                                     ('equity',[s.equity for s in result.equity]),
                                     ('receivables',[s.cash_receivables for s in result.equity]),
                                     ('trade_net',[t.net for t in result.trades]),
                                     ('trade_distributions',[t.distributions for t in result.trades])]:
                    self.assertEqual(actual, list(map(D, expected[name])), name)
                self.assertEqual([s.units for s in result.equity],expected['units'])
                self.assertEqual([s.pending_units for s in result.equity],expected['pending'])
                self.assertEqual([f.quantity for f in result.fills],expected['fill_quantities'])

    def test_manual_answers_reconcile_without_using_engine(self):
        for case in FIXTURE['cases']:
            e = case['expected']
            for i, price in enumerate(case['closes']):
                self.assertEqual(D(e['cash'][i])+(e['units'][i]+e['pending'][i])*D(price)+D(e['receivables'][i]),
                                 D(e['equity'][i]))

    def test_every_cash_change_and_equity_component_reconciles(self):
        for case in FIXTURE['cases']:
            result = execute(case)
            cash = spendable = D(FIXTURE['capital'])
            for movement in result.cash_ledger:
                cash += movement.economic_delta
                spendable += movement.spendable_delta
                self.assertEqual(cash,movement.cash)
                self.assertEqual(spendable,movement.spendable)
                self.assertTrue(D(0) <= spendable <= cash)
            for snapshot in result.equity:
                self.assertEqual(snapshot.equity, snapshot.cash+snapshot.cash_receivables+
                                 (snapshot.units+snapshot.pending_units)*snapshot.close)

    def test_bonus_delivery_preserves_value_and_original_notional(self):
        case = next(c for c in FIXTURE['cases'] if c['id']=='bonus_delivered_before_exit')
        result = execute(case)
        self.assertEqual([s.equity for s in result.equity][1:4],[D(1999)]*3)
        self.assertEqual(result.trades[0].entry.quantity,10)
        self.assertEqual(result.trades[0].exit.quantity,20)
        self.assertEqual(result.trades[0].gross,D(0))
        self.assertEqual([(r.stage,r.tradable_units,r.pending_units) for r in result.actions],
                         [('accrual',D(10),D(10)),('release',D(20),D(0))])

    def test_dividend_payment_is_once_and_keeps_its_claim_reference(self):
        result = execute(FIXTURE['cases'][0])
        credits = [m for m in result.cash_ledger if m.kind=='dividend_payment']
        self.assertEqual(len(credits),1)
        self.assertEqual(credits[0].reference_id,'event:entitlement')
        self.assertEqual(credits[0].economic_delta,D(20))
        self.assertEqual(sum(r.cash_credit for r in result.actions),D(20))

    def test_dividend_income_stays_with_earning_trade(self):
        result=execute(FIXTURE['cases'][2])
        self.assertEqual([t.distributions for t in result.trades],[D(20),D(0)])
        self.assertEqual(sum(t.net for t in result.trades),result.equity[-1].equity-D(2000))

    def test_unknown_cash_release_is_valued_but_not_spendable(self):
        case=FIXTURE['cases'][1]
        *_, action=inputs(case)
        result=execute(case,actions=(replace(action,payable_on=None),))
        end=result.equity[-1]
        self.assertEqual((end.cash,end.spendable,end.cash_receivables,end.equity),
                         (D(1978),D(1978),D(20),D(1998)))
        self.assertFalse(any(m.kind=='dividend_payment' for m in result.cash_ledger))

    def test_ex_day_buy_and_previous_day_sale_have_zero_entitlement(self):
        result=execute(FIXTURE['cases'][-1])
        self.assertEqual(result.actions[0].eligible_units,D(0))
        self.assertFalse(any(m.kind=='dividend_payment' for m in result.cash_ledger))
        bars,sessions,_,cfg,action=inputs(FIXTURE['cases'][0])
        result=run(bars,sessions,(Order('b',sessions[0],'buy',2),Order('s',sessions[1],'exit',2)),cfg,
                   actions=(replace(action,ex_on=date.fromisoformat(sessions[3])),),
                   event_policy=FIXTURE['policy'])
        self.assertEqual(result.actions[0].eligible_units,D(0))

    def test_cash_releases_precede_entry_but_sale_settlement_remains_separate(self):
        bars,sessions,orders,cfg,action=inputs(FIXTURE['cases'][1])
        orders += (Order('too_soon',sessions[2],'buy',11),)
        result=run(bars,sessions,orders,replace(cfg,sale_release_delay=2),
                   actions=(action,),event_policy=FIXTURE['policy'])
        # On day3 dividend20 is available, but net sale979 is still locked.
        self.assertEqual(result.equity[3].spendable,D(1019))
        self.assertEqual(result.equity[3].cash,D(1998))
        self.assertIn('insufficient_spendable_cash',[d.reason for d in result.decisions])
        self.assertEqual(result.equity[4].spendable,D(1998))

    def test_delivery_precedes_same_session_full_exit(self):
        bars,sessions,_,cfg,action=inputs(FIXTURE['cases'][3])
        result=run(bars,sessions,(Order('b',sessions[0],'buy',10),Order('s',sessions[2],'exit',20)),cfg,
                   actions=(action,),event_policy=FIXTURE['policy'])
        self.assertEqual(result.fills[-1].session,sessions[3])
        self.assertEqual(result.equity[3].units,0)
        self.assertEqual(result.equity[-1].equity,D(1998))

    def test_two_dividends_keep_separate_claims_and_one_snapshot(self):
        bars,sessions,orders,cfg,action=inputs(FIXTURE['cases'][0])
        second=replace(action,event_id='second',cash_per_unit=D(1))
        result=run(bars,sessions,orders,cfg,actions=(action,second),event_policy=FIXTURE['policy'])
        self.assertEqual(result.equity[2].cash_receivables,D(30))
        self.assertEqual(result.trades[0].distributions,D(30))
        self.assertEqual(len([m for m in result.cash_ledger if m.kind=='dividend_payment']),2)

    def test_future_prices_and_future_payment_timing_leave_earlier_path_unchanged(self):
        bars,sessions,orders,cfg,action=inputs(FIXTURE['cases'][0])
        first=run(bars,sessions,orders,cfg,actions=(action,),event_policy=FIXTURE['policy'])
        changed_bars=bars[:3]+tuple(Bar(s,80,80,80,80,1000) for s in sessions[3:])
        second=run(changed_bars,sessions,orders,cfg,
                    actions=(replace(action,payable_on=date.fromisoformat(sessions[4])),),
                    event_policy=FIXTURE['policy'])
        self.assertEqual(first.equity[:3],second.equity[:3])
        self.assertEqual(first.actions[:1],second.actions[:1])
        self.assertEqual(first.fills[:1],second.fills[:1])

    def test_fractional_bonus_pending_exit_and_active_bonus_bracket_fail(self):
        bars,sessions,orders,cfg,action=inputs(FIXTURE['cases'][3])
        with self.assertRaisesRegex(ValueError,'fractional'):
            run(bars,sessions,(Order('b',sessions[0],'buy',1),),cfg,
                actions=(replace(action,denominator=D(2)),),event_policy=FIXTURE['policy'])
        with self.assertRaisesRegex(ValueError,'pending bonus'):
            run(bars,sessions,(Order('b',sessions[0],'buy',10),Order('s',sessions[1],'exit',10)),cfg,
                actions=(action,),event_policy=FIXTURE['policy'])
        with self.assertRaisesRegex(ValueError,'active brackets'):
            run(bars,sessions,(Order('b',sessions[0],'buy',10,95,110),),cfg,
                actions=(action,),event_policy=FIXTURE['policy'])

    def test_missing_policy_duplicate_identity_bad_dates_and_unsupported_events_fail(self):
        bars,sessions,orders,cfg,action=inputs(FIXTURE['cases'][0])
        with self.assertRaisesRegex(ValueError,'eligibility policy'):
            run(bars,sessions,orders,cfg,actions=(action,))
        for actions in [(action,action),(replace(action,parent_symbol='OTHER'),),
                        (replace(action,known_on=action.ex_on),),
                        (replace(action,ex_on=date(2019,1,1)),),
                        (replace(action,kind='rights'),),(replace(action,kind='demerger'),)]:
            with self.subTest(actions=actions),self.assertRaises(ValueError):
                run(bars,sessions,orders,cfg,actions=actions,event_policy=FIXTURE['policy'])

    def test_scenario_wrapper_preserves_event_inputs(self):
        bars,sessions,orders,cfg,action=inputs(FIXTURE['cases'][0])
        result=run_scenarios(bars,sessions,orders,cfg,actions=(action,),event_policy=FIXTURE['policy'])
        self.assertEqual([r.equity[-1].equity for r in result.values()],[D(1998),D(1998)])
        self.assertTrue(all(len(r.actions)==2 for r in result.values()))

    def test_same_session_bonus_and_dividend_use_pre_event_snapshot(self):
        bars,sessions,_,cfg,bonus=inputs(FIXTURE['cases'][3])
        bars=bars[:2]+tuple(Bar(s,49,49,49,49,1000) for s in sessions[2:])
        bonus=replace(bonus,tradable_on=bonus.ex_on)
        dividend=replace(bonus,event_id='dividend',kind='dividend',cash_per_unit=D(2),
                         payable_on=date.fromisoformat(sessions[3]),tradable_on=None)
        result=run(bars,sessions,(Order('b',sessions[0],'buy',10),),cfg,
                   actions=(bonus,dividend),event_policy=FIXTURE['policy'])
        self.assertEqual([r.eligible_units for r in result.actions if r.stage=='accrual'],[D(10),D(10)])
        self.assertEqual(result.equity[2].units,20)
        self.assertEqual(result.equity[2].cash_receivables,D(20))
        self.assertEqual(result.equity[2].equity,D(1999))

    def test_multiple_delivered_bonuses_preserve_original_purchase_notional(self):
        bars,sessions,_,cfg,first=inputs(FIXTURE['cases'][3])
        first=replace(first,tradable_on=first.ex_on)
        second=replace(first,event_id='second',ex_on=date.fromisoformat(sessions[3]),
                       tradable_on=date.fromisoformat(sessions[3]))
        bars=bars[:3]+tuple(Bar(s,25,25,25,25,1000) for s in sessions[3:])
        result=run(bars,sessions,(Order('b',sessions[0],'buy',10),Order('s',sessions[3],'exit',40)),cfg,
                   actions=(first,second),event_policy=FIXTURE['policy'])
        self.assertEqual(result.fills[-1].quantity,40)
        self.assertEqual(result.trades[0].gross,D(0))
        self.assertEqual(result.equity[-1].equity,D(1998))


if __name__=='__main__': unittest.main()
