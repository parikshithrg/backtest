"""Synthetic known-answer accounting tests; no historical trades or strategies."""
import sys
import unittest
from dataclasses import replace
from datetime import date
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.corporate_actions import Action, AccountingError, Holding, Ledger, Mark, accrue, settle, value

DAY=date(2020,1,2)
SOURCE='synthetic fixture, not a historical Reliance action'

def action(kind,**kwargs):
    return Action(event_id=kind,kind=kind,parent_symbol='PARENT',ex_on=DAY,
                  known_on=date(2020,1,1),source=SOURCE,**kwargs)

def mark(symbol,price,day=DAY,basis='scenario_only'):
    return Mark(symbol,D(str(price)),day,basis,SOURCE)


class CorporateActionTests(unittest.TestCase):
    def test_bonus_preserves_value_but_not_immediate_tradability(self):
        before=Ledger(0,(Holding('PARENT',10),))
        after=accrue(before,action('bonus',tradable_on=date(2020,1,4)),as_of=DAY,eligible_units=10)
        self.assertEqual(after.tradable_units('PARENT'),10)
        self.assertEqual(after.economic_units('PARENT'),20)
        self.assertEqual(value(after,(mark('PARENT',50),),as_of=DAY).total,1000)
        self.assertEqual(before.claims,())
        with self.assertRaisesRegex(AccountingError,'not_yet'):
            settle(after,'bonus:entitlement',as_of=date(2020,1,3))
        delivered=settle(after,'bonus:entitlement',as_of=date(2020,1,4))
        self.assertEqual(delivered.tradable_units('PARENT'),20)
        self.assertEqual(delivered.claims,())
        self.assertEqual(value(delivered,(mark('PARENT',50,date(2020,1,4)),),as_of=date(2020,1,4)).total,1000)

    def test_dividend_accrual_and_payment_are_not_double_counted(self):
        before=Ledger(0,(Holding('PARENT',10),))
        after=accrue(before,action('dividend',cash_per_unit=1,payable_on=date(2020,1,5)),as_of=DAY,eligible_units=10)
        result=value(after,(mark('PARENT',99),),as_of=DAY)
        self.assertEqual((result.total,result.spendable_cash,result.cash_receivables),(1000,0,10))
        paid=settle(after,'dividend:entitlement',as_of=date(2020,1,5))
        result=value(paid,(mark('PARENT',99,date(2020,1,5)),),as_of=date(2020,1,5))
        self.assertEqual((result.total,result.spendable_cash,result.cash_receivables),(1000,10,0))

    def test_cash_receivable_survives_parent_sale(self):
        accrued=accrue(Ledger(0,(Holding('PARENT',10),)),action('dividend',cash_per_unit=1,payable_on=date(2020,1,5)),as_of=DAY,eligible_units=10)
        # Explicit scenario state after selling 10 shares at 99; no execution model is implied.
        sold=replace(accrued,cash=D(990),holdings=())
        self.assertEqual(value(sold,(),as_of=DAY).total,1000)
        self.assertEqual(settle(sold,'dividend:entitlement',as_of=date(2020,1,5)).cash,1000)

    def test_demerger_keeps_distributed_security_separate(self):
        state=accrue(Ledger(0,(Holding('PARENT',10),)),action('demerger',resulting_symbol='CHILD'),as_of=DAY,eligible_units=10)
        self.assertEqual(state.tradable_units('CHILD'),0)
        result=value(state,(mark('PARENT',90),mark('CHILD',10,basis='official_reference')),as_of=DAY)
        self.assertEqual(result.total,1000)
        self.assertIn('CHILD',result.non_executable_mark_symbols)

    def test_missing_child_mark_is_not_zero_value(self):
        state=accrue(Ledger(0,(Holding('PARENT',10),)),action('demerger',resulting_symbol='CHILD'),as_of=DAY,eligible_units=10)
        with self.assertRaisesRegex(AccountingError,'missing_mark:CHILD'):
            value(state,(mark('PARENT',90),),as_of=DAY)

    def test_rights_are_not_free_parent_shares(self):
        state=accrue(Ledger(0,(Holding('PARENT',15),)),action('rights',denominator=D(15),resulting_symbol='RIGHT',tradable_on=date(2020,1,4)),as_of=DAY,eligible_units=15)
        self.assertEqual(state.economic_units('PARENT'),15)
        self.assertEqual(state.cash,0)
        # Independent arithmetic: TERP=(15*100+80)/16=98.75, theoretical right=18.75.
        self.assertEqual(value(state,(mark('PARENT','98.75'),mark('RIGHT','18.75')),as_of=DAY).total,1500)
        delivered=settle(state,'rights:entitlement',as_of=date(2020,1,4))
        self.assertEqual(delivered.tradable_units('RIGHT'),1)
        self.assertEqual(delivered.tradable_units('PARENT'),15)

    def test_fractional_entitlement_needs_explicit_policy(self):
        original=Ledger(0,(Holding('PARENT',16),))
        with self.assertRaisesRegex(AccountingError,'fractional_entitlement'):
            accrue(original,action('rights',denominator=D(15),resulting_symbol='RIGHT'),as_of=DAY,eligible_units=16)
        self.assertEqual(original.claims,())

    def test_unknown_payment_or_delivery_date_cannot_release(self):
        for kind,kwargs in [('dividend',{'cash_per_unit':1}),('bonus',{})]:
            state=accrue(Ledger(0,(Holding('PARENT',10),)),action(kind,**kwargs),as_of=DAY,eligible_units=10)
            with self.assertRaisesRegex(AccountingError,'verified_payment_or_tradability_date_required'):
                settle(state,kind+':entitlement',as_of=date(2020,2,1))

    def test_repeated_event_and_repeated_payment_are_rejected(self):
        event=action('dividend',cash_per_unit=1,payable_on=DAY)
        state=accrue(Ledger(0,(Holding('PARENT',10),)),event,as_of=DAY,eligible_units=10)
        with self.assertRaisesRegex(AccountingError,'already_applied'):
            accrue(state,event,as_of=DAY,eligible_units=10)
        paid=settle(state,'dividend:entitlement',as_of=DAY)
        with self.assertRaisesRegex(AccountingError,'already_settled'):
            settle(paid,'dividend:entitlement',as_of=DAY)

    def test_early_or_unevidenced_event_cannot_apply(self):
        original=Ledger(0,(Holding('PARENT',10),))
        with self.assertRaisesRegex(AccountingError,'apply_only_on_ex_date'):
            accrue(original,action('bonus'),as_of=date(2020,1,1),eligible_units=10)
        for known in [None,DAY,date(2020,1,3)]:
            with self.assertRaisesRegex(AccountingError,'not_evidenced_before'):
                accrue(original,replace(action('bonus'),known_on=known),as_of=DAY,eligible_units=10)

    def test_future_quotes_and_future_ledger_are_rejected(self):
        state=accrue(Ledger(0,(Holding('PARENT',10),)),action('bonus'),as_of=DAY,eligible_units=10)
        with self.assertRaisesRegex(AccountingError,'future_mark'):
            value(state,(mark('PARENT',50,date(2020,1,3)),),as_of=DAY)
        with self.assertRaisesRegex(AccountingError,'future_ledger'):
            value(state,(mark('PARENT',50,date(2020,1,1)),),as_of=date(2020,1,1))

    def test_stale_marks_require_explicit_allowance(self):
        state=Ledger(0,(Holding('PARENT',1),))
        old=mark('PARENT',100,date(2020,1,1))
        with self.assertRaisesRegex(AccountingError,'stale_mark'):
            value(state,(old,),as_of=DAY)
        self.assertEqual(value(state,(old,),as_of=DAY,max_stale_calendar_days=1).total,100)

    def test_invalid_snapshot_or_resulting_symbol_is_rejected(self):
        state=Ledger(0,(Holding('PARENT',10),))
        with self.assertRaisesRegex(AccountingError,'invalid_eligible_snapshot'):
            accrue(state,action('bonus'),as_of=DAY,eligible_units=11)
        with self.assertRaisesRegex(AccountingError,'separate_resulting_security_required'):
            accrue(state,action('demerger',resulting_symbol='PARENT'),as_of=DAY,eligible_units=10)

    def test_ledger_cannot_be_rewound_during_release(self):
        state=accrue(Ledger(0,(Holding('PARENT',10),)),action('dividend',cash_per_unit=1,payable_on=date(2020,1,3)),as_of=DAY,eligible_units=10)
        with self.assertRaisesRegex(AccountingError,'cannot_rewind'):
            settle(state,'dividend:entitlement',as_of=date(2020,1,1))

    def test_input_lists_are_copied_to_immutable_sequences(self):
        holdings=[Holding('PARENT',10)]
        state=Ledger(0,holdings)
        holdings.append(Holding('CHILD',1))
        self.assertEqual(len(state.holdings),1)
        self.assertIsInstance(state.holdings,tuple)

    def test_non_finite_values_and_leverage_are_rejected(self):
        for bad in ['NaN','Infinity','-1']:
            with self.assertRaises(AccountingError):Ledger(bad)
        with self.assertRaises(AccountingError):Holding('PARENT','0.5')


if __name__=='__main__':unittest.main()
