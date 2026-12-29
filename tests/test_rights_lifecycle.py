from dataclasses import replace
from datetime import date
from decimal import Decimal as D
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.corporate_actions import Mark
from backtests.rights import (RightsIssue, CallNotice, ConversionNotice, accrue_issue,
    subscribe_all, deliver_rights, deliver_partly_paid, announce_call, pay_call,
    convert_fully_paid, expire_rights, value_rights)

FIXTURE=json.loads((ROOT/'data/fixtures/rights_lifecycle_known_answers.json').read_text())
dt=date.fromisoformat


def issue(**overrides):
    f=dict(FIXTURE['issue']);f.update(overrides)
    return RightsIssue(f['event_id'],f['parent'],f['entitlement'],f['partly_paid'],
        dt(f['known_on']),dt(f['ex_on']),dt(f['rights_deliver_on']) if f['rights_deliver_on'] else None,
        dt(f['partly_paid_deliver_on']) if f['partly_paid_deliver_on'] else None,dt(f['deadline']),
        f['numerator'],f['denominator'],D(f['full_price']),D(f['initial_payment']),'synthetic issue notice')


def start(**overrides):
    args=dict(cash=FIXTURE['initial_cash'],parent_units=FIXTURE['parent_units'],
        parent_basis=FIXTURE['parent_basis'],eligible_units=FIXTURE['eligible_units'],as_of=dt('2020-01-08'))
    args.update(overrides)
    return accrue_issue(issue(),**args)


def call(index):
    f=FIXTURE['calls'][index]
    return CallNotice(f['id'],dt(f['known_on']),dt(f['due_on']),D(f['amount']),'synthetic call notice')


def notice():
    f=FIXTURE['conversion']
    return ConversionNotice(dt(f['known_on']),dt(f['deliver_on']),'synthetic conversion notice')


def subscribe(state=None):
    return subscribe_all(state or start(),decision_known_on=dt('2020-01-08'),as_of=dt('2020-01-09'))


def states():
    first=start()
    subscribed=deliver_partly_paid(subscribe(first),as_of=dt('2020-01-09'))
    subscribed=announce_call(subscribed,call(0),as_of=dt('2020-01-09'))
    paid_first=pay_call(subscribed,'first',as_of=dt('2020-01-10'))
    paid_first=announce_call(paid_first,call(1),as_of=dt('2020-01-10'))
    paid_final=pay_call(paid_first,'final',as_of=dt('2020-01-13'))
    converted=convert_fully_paid(paid_final,notice(),as_of=dt('2020-01-14'))
    return (first,subscribed,paid_first,paid_final,converted)


def mark(symbol,price,on,basis='scenario_only'):
    return Mark(symbol,D(price),dt(on),basis,'synthetic dated quote')


def valuation(state,row):
    on=row['on']
    return value_rights(state,as_of=dt(on),parent_mark=mark('TEST',row['parent_mark'],on),
        rights_mark=mark('TEST-RE',row['rights_mark'],on) if 'rights_mark' in row else None,
        partly_paid_mark=mark('TEST-PP',row['partly_paid_mark'],on) if 'partly_paid_mark' in row else None)


class RightsLifecycleTests(unittest.TestCase):
    def test_five_staged_manual_snapshots(self):
        for state,row in zip(states(),FIXTURE['staged_path']):
            with self.subTest(stage=row['stage']):
                for name in ('cash','reserved','spendable'):
                    self.assertEqual(getattr(state,name),D(row[name]))
                for name in ('parent_units','rights_units','partly_paid_units'):
                    self.assertEqual(getattr(state,name),row[name])
                self.assertEqual(valuation(state,row).total,D(row['equity']))
        self.assertEqual(states()[-1].parent_basis,D('1321'))

    def test_manual_arithmetic_independent_of_lifecycle(self):
        for row in FIXTURE['staged_path']:
            assets=row['parent_units']*D(row['parent_mark'])
            assets+=row['rights_units']*D(row.get('rights_mark','0'))
            assets+=row['partly_paid_units']*D(row.get('partly_paid_mark','0'))
            self.assertEqual(D(row['cash'])+assets,D(row['equity']))
            self.assertEqual(D(row['cash'])-D(row['reserved']),D(row['spendable']))

    def test_every_cash_movement_and_reserve_reconciles(self):
        state=states()[-1]
        cash,reserved=D(799),D(0)
        for step in state.records:
            cash+=step.cash_delta;reserved+=step.reserve_delta
            self.assertEqual((cash,reserved),(step.cash,step.reserved))
        self.assertEqual((cash,reserved),(D(679),D(0)))
        payments=[r for r in state.records if r.kind in ('subscription','call_payment')]
        self.assertEqual([r.cash_delta for r in payments],[D(-40),D(-40),D(-40)])
        self.assertEqual(state.paid_subscription,D(120))

    def test_reserve_is_not_deducted_twice_from_equity(self):
        state=states()[1]
        value=valuation(state,FIXTURE['staged_path'][1])
        self.assertEqual((value.cash,value.reserved,value.spendable),(D(759),D(80),D(679)))
        self.assertEqual(value.total,D(1999))
        self.assertNotEqual(value.total,D(1919))

    def test_unexercised_rights_lapse_without_cash_or_parent_changes(self):
        original=start(); row=FIXTURE['lapse']
        lapsed=expire_rights(original,as_of=dt(row['on']))
        self.assertEqual(lapsed.phase,'expired')
        self.assertEqual((lapsed.cash,lapsed.parent_units,lapsed.rights_units),(D(799),10,0))
        self.assertEqual(valuation(lapsed,row).total,D(row['equity']))
        self.assertEqual(original.rights_units,2)
        with self.assertRaises(ValueError):subscribe_all(lapsed,decision_known_on=dt('2020-01-08'),as_of=dt(row['on']))

    def test_insufficient_full_funding_rejects_even_when_initial_payment_affordable(self):
        state=start(cash='50'); before=state
        self.assertGreater(state.cash,D(40))
        with self.assertRaisesRegex(ValueError,'full subscription funding'):subscribe(state)
        self.assertEqual(state,before)
        self.assertEqual((state.cash,state.reserved,state.rights_units),(D(50),D(0),2))

    def test_zero_and_fractional_entitlements_are_not_rounded(self):
        state=start(eligible_units=0)
        self.assertEqual(state.phase,'no_entitlement')
        with self.assertRaises(ValueError):subscribe(state)
        with self.assertRaisesRegex(ValueError,'fractional'):start(eligible_units=1)
        with self.assertRaises(ValueError):start(eligible_units=11)

    def test_rights_credit_is_separate_from_entitlement(self):
        terms=issue(rights_deliver_on='2020-01-09')
        state=accrue_issue(terms,cash='799',parent_units=10,parent_basis='1201',eligible_units=10,as_of=dt('2020-01-08'))
        self.assertFalse(state.rights_credited)
        self.assertEqual(valuation(state,FIXTURE['staged_path'][0]).pending_rights_units,2)
        with self.assertRaisesRegex(ValueError,'not delivered'):subscribe(state)
        delivered=deliver_rights(state,as_of=dt('2020-01-09'))
        self.assertTrue(delivered.rights_credited)
        self.assertEqual(subscribe(delivered).partly_paid_units,2)
        with self.assertRaises(ValueError):deliver_rights(delivered,as_of=dt('2020-01-09'))

    def test_unknown_partly_paid_delivery_stays_pending_and_blocks_conversion(self):
        terms=issue(partly_paid_deliver_on=None)
        initial=accrue_issue(terms,cash='799',parent_units=10,parent_basis='1201',eligible_units=10,as_of=dt('2020-01-08'))
        state=subscribe(initial)
        value=valuation(state,FIXTURE['staged_path'][1])
        self.assertEqual(value.pending_partly_paid_units,2)
        self.assertEqual(value.total,D(1999))
        self.assertEqual((state.cash,state.reserved),(D(759),D(80)))
        with self.assertRaisesRegex(ValueError,'delivery date'):deliver_partly_paid(state,as_of=dt('2020-01-09'))
        state=announce_call(state,call(0),as_of=dt('2020-01-09'))
        state=pay_call(state,'first',as_of=dt('2020-01-10'))
        state=announce_call(state,call(1),as_of=dt('2020-01-10'))
        state=pay_call(state,'final',as_of=dt('2020-01-13'))
        with self.assertRaisesRegex(ValueError,'delivered allocation'):convert_fully_paid(state,notice(),as_of=dt('2020-01-14'))

    def test_unannounced_future_duplicate_and_excess_calls_fail(self):
        state=subscribe()
        with self.assertRaises(ValueError):pay_call(state,'first',as_of=dt('2020-01-10'))
        with self.assertRaises(ValueError):announce_call(start(),call(0),as_of=dt('2020-01-08'))
        state=announce_call(state,call(0),as_of=dt('2020-01-09'))
        with self.assertRaises(ValueError):announce_call(state,call(0),as_of=dt('2020-01-09'))
        excess=CallNotice('excess',dt('2020-01-09'),dt('2020-01-13'),D(21),'fixture')
        with self.assertRaises(ValueError):announce_call(state,excess,as_of=dt('2020-01-09'))
        state=pay_call(state,'first',as_of=dt('2020-01-10'))
        with self.assertRaises(ValueError):pay_call(state,'first',as_of=dt('2020-01-10'))

    def test_missed_calls_cannot_be_silently_skipped_or_forfeited(self):
        state=states()[1]
        with self.assertRaisesRegex(ValueError,'due call'):valuation(state,FIXTURE['staged_path'][2])
        with self.assertRaisesRegex(ValueError,'missed call'):
            convert_fully_paid(state,notice(),as_of=dt('2020-01-14'))
        with self.assertRaises(ValueError):pay_call(state,'first',as_of=dt('2020-01-09'))

    def test_conversion_needs_all_payments_and_an_explicit_prior_notice(self):
        _,subscribed,_,paid,converted=states()
        with self.assertRaises(ValueError):convert_fully_paid(subscribed,notice(),as_of=dt('2020-01-09'))
        with self.assertRaises(ValueError):convert_fully_paid(paid,notice(),as_of=dt('2020-01-13'))
        with self.assertRaises(ValueError):convert_fully_paid(converted,notice(),as_of=dt('2020-01-14'))
        self.assertEqual(paid.phase,'fully_paid_pending_conversion')
        self.assertEqual(converted.phase,'converted')
        self.assertEqual(converted.parent_basis,D(1321))
        self.assertEqual(converted.cash,paid.cash)

    def test_required_marks_cannot_use_parent_as_partly_paid_or_future_quotes(self):
        state=states()[1];on=dt('2020-01-09');parent=mark('TEST','110','2020-01-09')
        for pp in [None,parent,mark('TEST-PP','70','2020-01-10')]:
            with self.subTest(pp=pp),self.assertRaises(ValueError):
                value_rights(state,as_of=on,parent_mark=parent,partly_paid_mark=pp)
        with self.assertRaisesRegex(ValueError,'stale'):
            value_rights(state,as_of=on,parent_mark=parent,partly_paid_mark=mark('TEST-PP','70','2020-01-08'))

    def test_expiry_and_knowledge_date_guards(self):
        with self.assertRaises(ValueError):expire_rights(start(),as_of=dt('2020-01-09'))
        with self.assertRaisesRegex(ValueError,'expiry'):
            value_rights(start(),as_of=dt('2020-01-10'),parent_mark=mark('TEST','110','2020-01-10'),
                         rights_mark=mark('TEST-RE','50','2020-01-10'))
        with self.assertRaises(ValueError):subscribe_all(start(),decision_known_on=dt('2020-01-09'),as_of=dt('2020-01-09'))
        with self.assertRaises(ValueError):issue(known_on='2020-01-08')
        with self.assertRaises(ValueError):CallNotice('same',dt('2020-01-10'),dt('2020-01-10'),D(20),'fixture')

    def test_future_call_variants_do_not_change_existing_reserved_state(self):
        first=subscribe(); original=first
        smaller=CallNotice('first',dt('2020-01-09'),dt('2020-01-10'),D(10),'fixture')
        normal=announce_call(first,call(0),as_of=dt('2020-01-09'))
        changed=announce_call(first,smaller,as_of=dt('2020-01-09'))
        self.assertEqual((normal.cash,normal.reserved,normal.spendable),(changed.cash,changed.reserved,changed.spendable))
        self.assertEqual(first,original)
        self.assertEqual(first.calls,())

    def test_bad_numbers_identities_and_cash_commitments_fail(self):
        for override in [dict(full_price='NaN'),dict(initial_payment='0'),dict(initial_payment='61'),
                         dict(denominator=0),dict(entitlement='TEST')]:
            with self.subTest(override=override),self.assertRaises(ValueError):issue(**override)
        with self.assertRaises(ValueError):start(parent_units=True)
        with self.assertRaises(ValueError):replace(subscribe(),reserved=D(0))
        with self.assertRaises(ValueError):replace(subscribe(),cash=D(10))

    def test_paid_capital_cannot_be_invented_or_partial_states_constructed(self):
        with self.assertRaisesRegex(ValueError,'paid capital'):
            replace(subscribe(),paid_subscription=D(120),reserved=D(0))
        with self.assertRaisesRegex(ValueError,'partial exercise'):
            replace(subscribe(),subscribed_units=1,rights_units=1)
        with self.assertRaises(ValueError):replace(start(),rights_credited='yes')

    def test_carried_reference_retains_real_observation_date(self):
        state=subscribe();parent=mark('TEST','110','2020-01-09')
        pp=mark('TEST-PP','70','2020-01-08','official_reference')
        value=value_rights(state,as_of=dt('2020-01-09'),parent_mark=parent,partly_paid_mark=pp,
                           max_stale_calendar_days=1)
        self.assertEqual(value.marks_used[-1].observed_on,dt('2020-01-08'))
        self.assertEqual(value.max_stale_calendar_days,1)
        self.assertIn('TEST-PP',value.non_executable_symbols)

    def test_full_upfront_payment_still_needs_delivery_and_conversion(self):
        terms=issue(initial_payment='60')
        original=accrue_issue(terms,cash='799',parent_units=10,parent_basis='1201',eligible_units=10,as_of=dt('2020-01-08'))
        state=subscribe(original)
        self.assertEqual((state.cash,state.reserved,state.phase),(D(679),D(0),'fully_paid_pending_conversion'))
        with self.assertRaises(ValueError):convert_fully_paid(state,notice(),as_of=dt('2020-01-14'))
        state=deliver_partly_paid(state,as_of=dt('2020-01-09'))
        self.assertEqual(convert_fully_paid(state,notice(),as_of=dt('2020-01-14')).parent_units,12)


if __name__=='__main__':unittest.main()
