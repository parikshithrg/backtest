"""Synthetic demerger references and failures; no historical strategy tests."""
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

FIXTURE=json.loads((ROOT/'data/fixtures/demerger_execution_known_answers.json').read_text())


def inputs(case):
    sessions=tuple(FIXTURE['sessions'])
    bars=tuple(Bar(s,p,p,p,p,1000) for s,p in zip(sessions,case['parent_prices']))
    orders=tuple(Order(str(i),sessions[index],side,quantity) for i,(index,side,quantity) in enumerate(case['orders']))
    release=date.fromisoformat(sessions[case['release_index']]) if case['release_index'] is not None else None
    action=Action('demerger','demerger',FIXTURE['parent'],date.fromisoformat(sessions[2]),
                  date.fromisoformat(sessions[0]),'synthetic predeclared demerger',
                  resulting_symbol=FIXTURE['child'],tradable_on=release)
    marks=tuple(Mark(FIXTURE['child'],D(price),date.fromisoformat(sessions[index]),basis,
                     'synthetic dated child observation') for index,price,basis in case['marks'])
    cfg=Config(FIXTURE['capital'],FIXTURE['fee'],'0','.01',0)
    settings=dict(actions=(action,),instrument=FIXTURE['parent'],event_policy=FIXTURE['policy'],
                  child_marks=marks,max_child_mark_stale_days=case['stale_days'])
    return bars,sessions,orders,cfg,settings


def execute(case,**overrides):
    bars,sessions,orders,cfg,settings=inputs(case)
    return run(bars,sessions,orders,cfg,**dict(settings,**overrides))


class DemergerExecutionTests(unittest.TestCase):
    def test_five_predeclared_paths_match_every_snapshot(self):
        for case in FIXTURE['cases']:
            with self.subTest(case=case['id']):
                result=execute(case); expected=case['expected']
                self.assertEqual([s.cash for s in result.equity],list(map(D,expected['cash'])))
                self.assertEqual([s.equity for s in result.equity],list(map(D,expected['equity'])))
                self.assertEqual([s.units for s in result.equity],expected['parent_units'])
                self.assertEqual([sum(c.units for c in s.child_positions) for s in result.equity],expected['child_units'])
                self.assertEqual([sum(c.pending_units for c in s.child_positions) for s in result.equity],expected['child_pending'])
                self.assertEqual(len(result.trades),expected['closed_trades'])
                self.assertEqual(len(result.parent_disposals),expected['parent_disposals'])

    def test_manual_reference_arithmetic_without_engine(self):
        for case in FIXTURE['cases']:
            expected=case['expected']
            for i,parent_price in enumerate(case['parent_prices']):
                child_quantity=expected['child_units'][i]+expected['child_pending'][i]
                child_value=D(0)
                if child_quantity:
                    past=[m for m in case['marks'] if m[0]<=i]
                    self.assertTrue(past)
                    child_value=child_quantity*D(max(past,key=lambda m:m[0])[1])
                self.assertEqual(D(expected['cash'][i])+expected['parent_units'][i]*D(parent_price)+child_value,
                                 D(expected['equity'][i]))

    def test_generated_cash_and_all_equity_components_reconcile(self):
        for case in FIXTURE['cases']:
            result=execute(case)
            for s in result.equity:
                self.assertEqual(s.equity,s.cash+s.cash_receivables+(s.units+s.pending_units)*s.close+
                                 sum(c.market_value for c in s.child_positions))
            cash=D(2000)
            for m in result.cash_ledger:
                cash+=m.economic_delta
                self.assertEqual(cash,m.cash)
            self.assertEqual(cash,result.equity[-1].cash)

    def test_parent_sale_is_not_a_completed_strategy_trade(self):
        result=execute(FIXTURE['cases'][1])
        self.assertEqual(result.trades,())
        disposal=result.parent_disposals[0]
        self.assertEqual(disposal.status,'child_exposure_open')
        self.assertEqual(disposal.original_entry_notional,D(1000))
        self.assertEqual(disposal.parent_proceeds,D(900))
        self.assertEqual(disposal.fees,D(2))
        self.assertFalse(hasattr(disposal,'net'))
        self.assertEqual(result.equity[-1].equity,D(2018))
        self.assertIn('retained_child_exposure_not_liquidated',[d.reason for d in result.decisions])

    def test_new_parent_order_preserves_old_child_and_owner(self):
        result=execute(FIXTURE['cases'][2])
        end=result.equity[-1]
        self.assertEqual(end.child_positions[0].units,10)
        self.assertEqual(result.retained_children[0].parent_order_id,'0')
        self.assertEqual(result.fills[-1].order_id,'2')
        self.assertEqual(end.unrealised_net,D(-1))
        self.assertEqual(end.equity,D(1997))

    def test_reference_dates_stale_ages_and_delivery_remain_distinct(self):
        result=execute(FIXTURE['cases'][3])
        child=result.equity[-1].child_positions[0]
        self.assertEqual(child.observed_on,date(2020,1,8))
        self.assertEqual(child.age_calendar_days,2)
        self.assertEqual((child.units,child.pending_units),(0,10))
        self.assertEqual(result.equity[-1].non_executable_child_marks,('CHILD',))
        self.assertEqual(len(result.fills),1)

    def test_missing_and_future_only_child_marks_fail(self):
        case=FIXTURE['cases'][0]
        _,_,_,_,settings=inputs(case)
        for marks in [(),settings['child_marks'][1:]]:
            with self.subTest(marks=marks),self.assertRaisesRegex(ValueError,'missing_mark:CHILD'):
                execute(case,child_marks=marks)

    def test_stale_marks_need_explicit_allowance_and_future_mark_is_not_used_early(self):
        case=FIXTURE['cases'][3]
        with self.assertRaisesRegex(ValueError,'stale_mark:CHILD'):
            execute(case,max_child_mark_stale_days=0)
        _,_,_,_,settings=inputs(case)
        future=Mark('CHILD',D(999),date(2020,1,10),'exchange_close','synthetic future observation')
        result=execute(case,child_marks=settings['child_marks']+(future,))
        self.assertEqual(result.equity[3].child_positions[0].price,D(10))
        self.assertEqual(result.equity[-1].child_positions[0].price,D(999))

    def test_future_child_price_changes_leave_earlier_account_path_identical(self):
        case=FIXTURE['cases'][0]
        _,_,_,_,settings=inputs(case)
        first=execute(case)
        marks=settings['child_marks'][:-1]+(replace(settings['child_marks'][-1],price=D(30)),)
        second=execute(case,child_marks=marks)
        self.assertEqual(first.equity[:4],second.equity[:4])
        self.assertEqual(first.fills,second.fills)
        self.assertEqual(first.actions,second.actions)
        self.assertNotEqual(first.equity[-1].equity,second.equity[-1].equity)

    def test_no_eligible_parent_means_no_child_mark_required(self):
        result=execute(FIXTURE['cases'][-1])
        self.assertTrue(all(not s.child_positions for s in result.equity))
        self.assertEqual(result.retained_children,())
        self.assertEqual(result.actions[0].eligible_units,D(0))

    def test_multiple_children_are_separate_and_survive_parent_sale(self):
        case=FIXTURE['cases'][1]
        bars,sessions,orders,cfg,settings=inputs(case)
        first=settings['actions'][0]
        second=replace(first,event_id='other',resulting_symbol='OTHER',tradable_on=None)
        marks=tuple(Mark(symbol,D(price),date.fromisoformat(s),'official_reference','synthetic reference')
                    for s in sessions[2:] for symbol,price in [('CHILD','6'),('OTHER','4')])
        settings.update(actions=(first,second),child_marks=marks)
        result=run(bars,sessions,orders,cfg,**settings)
        self.assertEqual(result.equity[-1].equity,D(1998))
        self.assertEqual(len(result.parent_disposals),1)
        self.assertEqual(len(result.parent_disposals[0].retained_children),2)
        self.assertEqual({c.symbol:c.market_value for c in result.equity[-1].child_positions},
                         {'CHILD':D(60),'OTHER':D(40)})

    def test_fractional_entitlement_bracket_adjustment_and_invalid_mark_inputs_fail(self):
        case=FIXTURE['cases'][0]
        bars,sessions,orders,cfg,settings=inputs(case)
        with self.assertRaisesRegex(ValueError,'fractional'):
            run(bars,sessions,(Order('one',sessions[0],'buy',1),),cfg,
                **dict(settings,actions=(replace(settings['actions'][0],denominator=D(2)),)))
        with self.assertRaisesRegex(ValueError,'active brackets'):
            run(bars,sessions,(Order('bracket',sessions[0],'buy',10,95,110),),cfg,**settings)
        for overrides in [dict(child_marks=settings['child_marks']*2),dict(max_child_mark_stale_days=-1),
                          dict(max_child_mark_stale_days=True),
                          dict(actions=(replace(settings['actions'][0],resulting_symbol='TEST'),)),
                          dict(child_marks=(Mark('WRONG',D(1),date(2020,1,8),'exchange_close','fixture'),))]:
            with self.subTest(overrides=overrides),self.assertRaises(ValueError):
                execute(case,**overrides)

    def test_parent_dividend_and_child_value_are_not_double_counted(self):
        case=FIXTURE['cases'][0]
        bars,sessions,orders,cfg,settings=inputs(case)
        parent_event=settings['actions'][0]
        dividend=replace(parent_event,event_id='cash',kind='dividend',resulting_symbol='',cash_per_unit=D(2),
                         tradable_on=None,payable_on=date.fromisoformat(sessions[3]))
        result=run(bars,sessions,orders,cfg,**dict(settings,actions=(parent_event,dividend)))
        self.assertEqual(result.equity[2].cash_receivables,D(20))
        self.assertEqual(result.equity[2].equity,D(2019))
        self.assertEqual(result.equity[-1].equity,D(2039))
        self.assertEqual(result.equity[-1].position_distribution_income,D(20))

    def test_scenario_wrapper_reuses_child_marks_without_exhausting_generators(self):
        bars,sessions,orders,cfg,settings=inputs(FIXTURE['cases'][1])
        settings['child_marks']=iter(settings['child_marks'])
        results=run_scenarios(bars,sessions,orders,cfg,**settings)
        self.assertEqual([r.equity[-1].equity for r in results.values()],[D(2018),D(2018)])
        self.assertTrue(all(len(r.parent_disposals)==1 for r in results.values()))

    def test_fill_instrument_is_explicit_and_child_marks_do_not_create_child_trades(self):
        result=execute(FIXTURE['cases'][1])
        self.assertEqual(result.instrument,'TEST')
        self.assertTrue(all(f.symbol=='TEST' for f in result.fills))
        bars,sessions,orders,cfg,settings=inputs(FIXTURE['cases'][0])
        with self.assertRaisesRegex(ValueError,'instrument identity'):
            run(bars,sessions,orders,cfg,instrument='')
        with self.assertRaisesRegex(ValueError,'require action replay'):
            run(bars,sessions,orders,cfg,child_marks=settings['child_marks'])


if __name__=='__main__': unittest.main()
