"""Synthetic dated-cost and explicit cash-release fixtures, not broker rates."""
from decimal import Decimal as D,localcontext,Inexact
import unittest
from backtests.execution_terms import Charge,CostPeriod,DatedFeeSchedule,ExplicitSaleRelease
from backtests.execution import Bar,Order,Config,run,run_scenarios

class ExecutionTermsTests(unittest.TestCase):
    def schedule(self):
        return DatedFeeSchedule((CostPeriod('old','2020-01-01','2020-01-03',(
            Charge('broker','TURNOVER','.001',cap='2'),Charge('venue','TURNOVER','.0001'),
            Charge('tax','PRIOR_COMPONENTS','.10',dependencies=('broker','venue')),
            Charge('sell_only','PER_FILL','1',sides=('sell',)))),
            CostPeriod('new','2020-01-04','2020-12-31',(Charge('flat','PER_FILL','3'),))))
    def bars(self):return tuple(Bar(s,100,100,100,100,1000) for s in ['2020-01-01','2020-01-02','2020-01-03','2020-01-06','2020-01-07'])
    def config(self,**kw):return Config(**dict(dict(initial_cash='1001',fee_per_fill='0',slippage='0',tick='.01',sale_release_delay=0),**kw))

    def test_components_cap_tax_side_and_dates(self):
        s=self.schedule();buy=s.quote('2020-01-03','buy',10,'100');sell=s.quote('2020-01-03','sell',10,'100')
        self.assertEqual(buy.components,(('broker',D('1')),('venue',D('.1')),('tax',D('.11')),('sell_only',D('0'))));self.assertEqual(buy.total,D('1.21'));self.assertEqual(sell.total,D('2.21'))
        self.assertEqual(s.quote('2020-01-03','buy',100,'100').components[0][1],D('2'))
        self.assertEqual(s.quote('2020-01-04','buy',10,'100').total,D('3'))

    def test_canonical_quantum_and_hostile_constructor_context(self):
        schedule=DatedFeeSchedule((CostPeriod('whole','2020-01-01','2020-12-31',(Charge('x','TURNOVER','.013',quantum='1.00'),)),))
        self.assertEqual(schedule.quote('2020-01-02','buy',1,100).total,D(1))
        with localcontext() as ctx:
            ctx.prec=1;ctx.traps[Inexact]=True
            with self.assertRaises(ValueError):Charge('bad','TURNOVER','.1',quantum='.0999')
            self.assertEqual(Charge('good','TURNOVER','.1',quantum='1.00').quantum,D(1))

    def test_fee_gap_never_defaults_zero(self):
        with self.assertRaises(ValueError):self.schedule().quote('2019-12-31','buy',1,100)

    def test_overlap_or_duplicate_schedule_refused(self):
        p=self.schedule().periods[0]
        with self.assertRaises(ValueError):DatedFeeSchedule((p,p))

    def test_forward_or_duplicate_component_dependencies_refused(self):
        with self.assertRaises(ValueError):CostPeriod('bad','2020-01-01','2020-01-03',(Charge('tax','PRIOR_COMPONENTS','.1',dependencies=('later',)),))
        with self.assertRaises(ValueError):CostPeriod('bad','2020-01-01','2020-01-03',(Charge('x','PER_FILL','1'),Charge('x','PER_FILL','1')))

    def test_invalid_terms_refused(self):
        for kw in [dict(rate='-1'),dict(rate='NaN'),dict(rate='Infinity'),dict(quantum='.05'),dict(cap='-1'),dict(sides=('short',))]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):Charge(**dict(dict(name='x',basis='TURNOVER',rate='.001'),**kw))

    def test_charge_context_independent(self):
        expected=self.schedule().quote('2020-01-03','buy',3,'123.45')
        with localcontext() as ctx:
            ctx.prec=3;ctx.traps[Inexact]=True
            self.assertEqual(self.schedule().quote('2020-01-03','buy',3,'123.45'),expected)

    def test_explicit_release_lookup_and_validation(self):
        p=ExplicitSaleRelease((('2020-01-03','2020-01-06'),));self.assertEqual(p.release_for('2020-01-03'),'2020-01-06')
        with self.assertRaises(ValueError):p.release_for('2020-01-02')
        with self.assertRaises(ValueError):ExplicitSaleRelease((('2020-01-03','2020-01-02'),))
        with self.assertRaises(ValueError):ExplicitSaleRelease((('2020-01-03','2020-01-03'),('2020-01-03','2020-01-06')))

    def test_historical_terms_not_admitted(self):
        with self.assertRaises(ValueError):DatedFeeSchedule(self.schedule().periods,kind='historical')
        with self.assertRaises(ValueError):ExplicitSaleRelease((),kind='historical')
        with self.assertRaises(ValueError):self.config(dataset_kind='historical')

    def test_dated_fee_components_attached_to_fills(self):
        bars=self.bars();orders=(Order('buy',bars[0].session,'buy',5),Order('sell',bars[1].session,'exit',5))
        r=run(bars,tuple(b.session for b in bars),orders,self.config(),fee_model=self.schedule())
        self.assertEqual([f.fee for f in r.fills],[D('.61'),D('1.61')]);self.assertEqual(r.trades[0].net,D('-2.22'))
        self.assertTrue(all(f.fee_schedule_id=='old' and sum((v for k,v in f.fee_components),D(0))==f.fee for f in r.fills))

    def test_fee_estimate_prevents_cash_deficit(self):
        bars=self.bars();r=run(bars,tuple(b.session for b in bars),(Order('buy',bars[0].session,'buy',10),),self.config(),fee_model=self.schedule())
        self.assertFalse(r.fills);self.assertIn('insufficient_spendable_cash',[d.reason for d in r.decisions])

    def test_explicit_settlement_locks_cash_until_due(self):
        bars=self.bars();orders=(Order('buy',bars[0].session,'buy',10),Order('sell',bars[1].session,'exit',10),Order('again',bars[2].session,'buy',10))
        # Release7Jan: funds are unavailable for6Jan entry, independent of trading-day offsets.
        r=run(bars,tuple(b.session for b in bars),orders,self.config(initial_cash='1000'),release_model=ExplicitSaleRelease((('2020-01-03','2020-01-07'),)))
        self.assertEqual(len(r.fills),2);self.assertEqual(r.equity[3].cash,D(1000));self.assertEqual(r.equity[3].spendable,D(0));self.assertEqual(r.equity[4].spendable,D(1000))

    def test_release_between_bars_and_beyond_end_retained(self):
        bars=self.bars();orders=(Order('buy',bars[0].session,'buy',1),Order('sell',bars[1].session,'exit',1))
        for due,spendable in [('2020-01-04',D(1001)),('2020-01-10',D(901))]:
            r=run(bars,tuple(b.session for b in bars),orders,self.config(),release_model=ExplicitSaleRelease((('2020-01-03',due),)))
            self.assertEqual(r.equity[-1].spendable,spendable);self.assertEqual(next(m for m in r.cash_ledger if m.kind=='sell').release_session,due)

    def test_missing_release_and_untyped_adapters_refused(self):
        bars=self.bars();orders=(Order('buy',bars[0].session,'buy',1),Order('sell',bars[1].session,'exit',1))
        with self.assertRaises(ValueError):run(bars,tuple(b.session for b in bars),orders,self.config(),release_model=ExplicitSaleRelease(()))
        with self.assertRaises(ValueError):run(bars,tuple(b.session for b in bars),orders,self.config(),fee_model=lambda:0)

    def test_complete_ambiguity_scenarios_keep_adapters(self):
        bars=(Bar('2020-01-01',100,100,100,100,1000),Bar('2020-01-02',100,112,94,100,1000))
        r=run_scenarios(bars,tuple(b.session for b in bars),(Order('bracket',bars[0].session,'buy',1,95,110),),self.config(),fee_model=self.schedule(),release_model=ExplicitSaleRelease((('2020-01-02','2020-01-06'),)))
        self.assertEqual(set(r),{'stop_first','target_first'});self.assertTrue(all(len(v.fills)==2 and v.fills[0].fee_components for v in r.values()))

    def test_engine_fixed_decimal_context(self):
        bars=(Bar('2020-01-01','123.45','123.45','123.45','123.45',1000),Bar('2020-01-02','123.45','123.45','123.45','123.45',1000));orders=(Order('buy',bars[0].session,'buy',3),)
        expected=run(bars,tuple(b.session for b in bars),orders,self.config())
        with localcontext() as ctx:
            ctx.prec=3;ctx.traps[Inexact]=True
            self.assertEqual(run(bars,tuple(b.session for b in bars),orders,self.config()),expected)

if __name__=='__main__':unittest.main()
