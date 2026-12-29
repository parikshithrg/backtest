"""Integrated synthetic rights/execution reference checks, never historical studies."""
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.corporate_actions import Action, Mark
from backtests.execution import Bar, Config, Order, run, run_scenarios
from backtests.rights import RightsIssue, CallNotice, ConversionNotice
from backtests.rights_execution import RightsReplay

F=json.loads((ROOT/'data/fixtures/rights_execution_known_answers.json').read_text())
L=json.loads((ROOT/'data/fixtures/rights_lifecycle_known_answers.json').read_text())
dt=date.fromisoformat


def inputs(case):
    sessions=tuple(F['sessions']);f=L['issue']
    bars=tuple(Bar(s,p,p,p,p,1000) for s,p in zip(sessions,F['parent_prices']))
    orders=tuple(Order(str(i),sessions[index],side,qty) for i,(index,side,qty) in enumerate(case['orders']))
    issue=RightsIssue(f['event_id'],f['parent'],f['entitlement'],f['partly_paid'],dt(f['known_on']),dt(f['ex_on']),
        dt(f['rights_deliver_on']),dt(f['partly_paid_deliver_on']),dt(f['deadline']),f['numerator'],f['denominator'],
        D(f['full_price']),D(f['initial_payment']),'synthetic issue notice')
    calls=tuple(CallNotice(r['id'],dt(r['known_on']),dt(r['due_on']),D(r['amount']),'synthetic call notice')
                for r in L['calls']) if case['subscribe'] else ()
    cn=L['conversion']
    conversion=ConversionNotice(dt(cn['known_on']),dt(cn['deliver_on']),'synthetic conversion notice') if case['convert'] else None
    marks=tuple(Mark(symbol,D(price),dt(sessions[index]),'scenario_only','synthetic dated observation')
                for index,symbol,price in case['marks'])
    plan=RightsReplay(issue,dt('2020-01-09') if case['subscribe'] else None,
        dt('2020-01-08') if case['subscribe'] else None,calls,conversion,marks)
    cfg=Config(F['capital'],F['fee'],'0','.01',0)
    return bars,sessions,orders,cfg,plan


def execute(case,**overrides):
    bars,sessions,orders,cfg,plan=inputs(case)
    return run(bars,sessions,orders,cfg,**dict(dict(rights_replay=plan,event_policy=F['policy']),**overrides))


class RightsExecutionTests(unittest.TestCase):
    def test_four_predeclared_integrated_paths(self):
        for case in F['cases']:
            with self.subTest(case=case['id']):
                result=execute(case);e=case['expected']
                for name,actual in [('cash',[s.cash for s in result.equity]),
                    ('spendable',[s.spendable for s in result.equity]),
                    ('reserved',[s.rights_reserved_cash for s in result.equity]),
                    ('equity',[s.equity for s in result.equity]),
                    ('gross',[t.gross for t in result.trades]),('net',[t.net for t in result.trades]),
                    ('subscription_cost',[t.subscription_cost for t in result.trades])]:
                    self.assertEqual(actual,list(map(D,e[name])),name)
                self.assertEqual([s.units for s in result.equity],e['units'])
                self.assertEqual(len(result.trades),e['closed_trades'])

    def test_each_cash_reserve_and_equity_movement_reconciles(self):
        for case in F['cases']:
            result=execute(case);cash=available=D(2000)
            for m in result.cash_ledger:
                cash+=m.economic_delta;available+=m.spendable_delta
                self.assertEqual((cash,available),(m.cash,m.spendable))
            for s in result.equity:
                value=s.rights_position.asset_value if s.rights_position else D(0)
                self.assertEqual(s.equity,s.cash+s.units*s.close+value)
                self.assertTrue(D(0)<=s.spendable+s.rights_reserved_cash<=s.cash)
            if result.trades:
                self.assertEqual(sum(t.net for t in result.trades),result.equity[-1].equity-D(2000))

    def test_manual_reference_arithmetic_without_engine(self):
        assets={'subscribe_convert_sell':[0,0,100,140,180,220,0,0],
                'lapse_then_sell':[0,0,100,100,0,0,0,0],
                'unknown_conversion_keeps_partly_paid':[0,0,100,140,180,220,220,220],
                'ex_day_buy_no_rights':[0]*8}
        for case in F['cases']:
            expected=case['expected']
            for i,extra in enumerate(assets[case['id']]):
                self.assertEqual(D(expected['cash'][i])+expected['units'][i]*D(F['parent_prices'][i])+D(extra),
                                 D(expected['equity'][i]))
                self.assertLessEqual(D(expected['spendable'][i])+D(expected['reserved'][i]),D(expected['cash'][i]))

    def test_subscription_cost_is_not_free_converted_shares(self):
        result=execute(F['cases'][0]);trade=result.trades[0]
        self.assertEqual((trade.entry.quantity,trade.exit.quantity),(10,12))
        self.assertEqual(trade.subscription_cost,D(120))
        self.assertEqual(trade.gross,trade.exit.quantity*trade.exit.price-trade.entry.quantity*trade.entry.price-D(120))
        self.assertEqual(trade.net,D(-2))
        self.assertTrue(all(s.unrealised_net==D(-1) for s in result.equity[1:-1]))
        cash_debits=[m for m in result.cash_ledger if m.kind.startswith('rights_')]
        self.assertEqual([m.economic_delta for m in cash_debits],[D(-40)]*3)
        self.assertEqual([m.spendable_delta for m in cash_debits],[D(-120),D(0),D(0)])

    def test_unknown_conversion_does_not_create_extra_parent_inventory(self):
        result=execute(F['cases'][2]);end=result.equity[-1]
        self.assertEqual(end.units,10)
        self.assertEqual(end.rights_position.partly_paid_units,2)
        self.assertEqual(end.rights_position.phase,'fully_paid_pending_conversion')
        self.assertEqual(end.equity,D(1999))
        self.assertIn('rights_exposure_not_resolved',[d.reason for d in result.decisions])

    def test_failed_full_funding_aborts_without_mutating_plan(self):
        bars,sessions,orders,cfg,plan=inputs(F['cases'][0]);original=plan
        with self.assertRaisesRegex(ValueError,'insufficient full subscription funding'):
            run(bars,sessions,orders,replace(cfg,initial_cash=D(1250)),rights_replay=plan,event_policy=F['policy'])
        self.assertEqual(plan,original)
        self.assertEqual(execute(F['cases'][0]).trades[0].net,D(-2))

    def test_parent_exits_and_active_brackets_during_rights_fail(self):
        bars,sessions,_,cfg,plan=inputs(F['cases'][0])
        with self.assertRaisesRegex(ValueError,'unresolved rights'):
            run(bars,sessions,(Order('b',sessions[0],'buy',10),Order('s',sessions[2],'exit',10)),cfg,
                rights_replay=plan,event_policy=F['policy'])
        with self.assertRaisesRegex(ValueError,'active brackets'):
            run(bars,sessions,(Order('b',sessions[0],'buy',10,100,140),),cfg,
                rights_replay=plan,event_policy=F['policy'])

    def test_future_marks_and_call_variants_leave_earlier_path_unchanged(self):
        bars,sessions,orders,cfg,plan=inputs(F['cases'][0])
        first=execute(F['cases'][0])
        changed=replace(plan,calls=(replace(plan.calls[0],per_unit=D(10)),replace(plan.calls[1],per_unit=D(30))),
                        marks=tuple(replace(m,price=D(80)) if m.observed_on==dt('2020-01-10') else m for m in plan.marks))
        second=run(bars,sessions,orders,cfg,rights_replay=changed,event_policy=F['policy'])
        self.assertEqual(first.equity[:4],second.equity[:4])
        self.assertEqual(first.fills[:1],second.fills[:1])
        self.assertEqual(first.equity[-1].equity,second.equity[-1].equity)

    def test_missing_future_stale_or_duplicate_rights_marks_fail(self):
        bars,sessions,orders,cfg,plan=inputs(F['cases'][0])
        for marks in [(),plan.marks[1:]]:
            with self.subTest(marks=marks),self.assertRaisesRegex(ValueError,'missing/wrong mark'):
                run(bars,sessions,orders,cfg,rights_replay=replace(plan,marks=marks),event_policy=F['policy'])
        with self.assertRaisesRegex(ValueError,'duplicate rights mark'):replace(plan,marks=plan.marks*2)
        with self.assertRaisesRegex(ValueError,'stale mark'):
            run(bars,sessions,orders,cfg,rights_replay=replace(plan,marks=tuple(
                replace(m,observed_on=dt('2020-01-07')) if m.symbol=='TEST-RE' else m for m in plan.marks)),event_policy=F['policy'])

    def test_lapse_happens_at_close_without_silent_subscription(self):
        result=execute(F['cases'][1])
        self.assertEqual(result.equity[3].rights_position.rights_units,2)
        self.assertEqual(result.equity[4].rights_position.phase,'expired')
        self.assertFalse(any(m.kind=='rights_subscription' for m in result.cash_ledger))
        self.assertEqual(result.trades[0].net,D(-102))

    def test_ex_day_buy_has_no_entitlement_cost_or_gifted_conversion(self):
        result=execute(F['cases'][3])
        self.assertEqual([f.quantity for f in result.fills],[10,10])
        self.assertFalse(any(m.kind.startswith('rights_') for m in result.cash_ledger))
        self.assertEqual(result.trades[0].subscription_cost,D(0))

    def test_bridge_configuration_and_scope_fail_explicitly(self):
        bars,sessions,orders,cfg,plan=inputs(F['cases'][0])
        with self.assertRaises(ValueError):run(bars,sessions,orders,cfg,rights_replay=plan)
        with self.assertRaises(ValueError):run(bars,sessions,orders,cfg,rights_replay=plan,event_policy=F['policy'],
            actions=(Action('x','dividend','TEST',dt('2020-01-08'),dt('2020-01-06'),'fixture'),))
        with self.assertRaises(ValueError):replace(plan,decision_known_on=plan.subscription_on)
        with self.assertRaises(ValueError):replace(plan,calls=plan.calls*2)
        with self.assertRaises(ValueError):replace(plan,subscription_on=None)
        with self.assertRaises(ValueError):replace(plan,max_stale_calendar_days=True)

    def test_scenario_wrapper_keeps_immutable_plan_reusable(self):
        bars,sessions,orders,cfg,plan=inputs(F['cases'][0])
        outcomes=run_scenarios(bars,sessions,orders,cfg,rights_replay=plan,event_policy=F['policy'])
        self.assertEqual([r.trades[0].net for r in outcomes.values()],[D(-2),D(-2)])
        self.assertEqual(outcomes['stop_first'].rights_steps,outcomes['target_first'].rights_steps)

    def test_unsettled_prior_sale_is_not_subscription_funding(self):
        _,_,_,cfg,plan=inputs(F['cases'][0])
        sessions=tuple(['2020-01-01','2020-01-02','2020-01-03']+list(F['sessions']))
        prices=['120']*3+F['parent_prices']
        bars=tuple(Bar(s,p,p,p,p,1000) for s,p in zip(sessions,prices))
        orders=(Order('old_buy',sessions[0],'buy',5),Order('old_sell',sessions[1],'exit',5),
                Order('new_buy','2020-01-06','buy',5))
        cfg=replace(cfg,initial_cash=D(1250),sale_release_delay=7)
        cutoff=sessions.index('2020-01-08')+1
        prefix=run(bars[:cutoff],sessions[:cutoff],orders,cfg,rights_replay=plan,event_policy=F['policy'])
        self.assertEqual((prefix.equity[-1].cash,prefix.equity[-1].spendable),(D(647),D(48)))
        with self.assertRaisesRegex(ValueError,'insufficient full subscription funding'):
            run(bars,sessions,orders,cfg,rights_replay=plan,event_policy=F['policy'])

    def test_resolved_old_issue_does_not_resize_or_charge_a_later_trade(self):
        bars,sessions,orders,cfg,plan=inputs(F['cases'][0])
        sessions+=('2020-01-16','2020-01-17')
        bars+=tuple(Bar(s,110,110,110,110,1000) for s in sessions[-2:])
        orders+=(Order('later_buy','2020-01-15','buy',2),Order('later_sell','2020-01-16','exit',2))
        result=run(bars,sessions,orders,cfg,rights_replay=plan,event_policy=F['policy'])
        self.assertEqual([t.subscription_cost for t in result.trades],[D(120),D(0)])
        self.assertEqual([t.exit.quantity for t in result.trades],[12,2])
        self.assertEqual([t.net for t in result.trades],[D(-2),D(-2)])
        self.assertEqual(result.equity[-1].equity,D(1996))

    def test_weekend_notice_is_known_before_payment_but_cash_dates_are_not_shifted(self):
        bars,sessions,orders,cfg,plan=inputs(F['cases'][0])
        weekend=replace(plan,calls=(plan.calls[0],replace(plan.calls[1],known_on=dt('2020-01-11'))))
        result=run(bars,sessions,orders,cfg,rights_replay=weekend,event_policy=F['policy'])
        self.assertEqual(result.trades[0].net,D(-2))
        self.assertIn(dt('2020-01-11'),[s.on for s in result.rights_steps if s.kind=='call_notice'])
        with self.assertRaisesRegex(ValueError,'must be supplied sessions'):
            run(bars,sessions,orders,cfg,rights_replay=replace(plan,
                calls=(plan.calls[0],replace(plan.calls[1],due_on=dt('2020-01-11')))),event_policy=F['policy'])


if __name__=='__main__':unittest.main()
