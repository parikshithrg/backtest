"""Known-answer arithmetic and refusal gates; never edge evidence."""
import copy
import json
from decimal import Decimal, localcontext, Inexact, Rounded
from fractions import Fraction
from pathlib import Path
import unittest
from backtests.return_accounting import POLICY, account_path, account_prepared_candidate, annualized_growth
from backtests.daily_close_inputs import DAILY_PROFILE

ROWS = [dict(session='2020-01-03',close='100'),dict(session='2020-01-06',close='50'),dict(session='2020-01-07',close='55')]
EVENTS = [dict(event_id='bonus',effective_on='2020-01-06',new_units_per_old_unit=dict(numerator=2,denominator=1))]

class ReturnAccountingTests(unittest.TestCase):
    def run_path(self, rows=None, events=None, policy=None):
        return account_path(copy.deepcopy(ROWS if rows is None else rows),copy.deepcopy(EVENTS if events is None else events),policy=POLICY if policy is None else policy)

    def candidate(self):
        r=self.run_path()
        return dict(profile=DAILY_PROFILE,state='INPUTS_READY',daily_observed_close_path_certified=True,
            missing_requirements=[],blockers=[],blocking_conflicts=[],cash_distributions_included=False,
            noncash_unsupported_claims_ignored=False,raw_prices_overwritten=False,global_ohlc_waiver=False,
            backtesting_admitted=False,execution_admitted=False,total_return_admitted=False,causal_sample_selection_admitted=False,
            raw_close_vector=copy.deepcopy(ROWS),implemented_unit_events=copy.deepcopy(EVENTS),observation_count=3,pair_count=2,
            row_unit_basis=[dict(session=row['session'],eligible_units_per_initial_close_unit=b) for row,b in zip(ROWS,r['row_unit_basis'])],
            pair_inputs=r['pairs'],clock_evidence=dict(readiness=dict(observed_close_ordinal='READY',elapsed_calendar_days='READY'),elapsed_calendar_days=4,unresolved_calendar_dates=['synthetic calendar question']),
            preparation_id='synthetic-only',series_id='NSE:X',retained_nonblocking_conflicts=[dict(fields=['low'],status='unresolved')])

    def test_independent_nine_known_answers(self):
        cases=json.loads((Path(__file__).resolve().parents[1]/'data/fixtures/return_accounting_known_answers.json').read_text())['cases']
        for item in cases:
            c=item['case'];expected=item['result']
            with self.subTest(case=c['id']):
                rows=[dict(session=d,close=p) for d,p in zip(c['dates'],c['prices'])];events=[]
                for i,m in enumerate(c['multipliers'],1):
                    q=Fraction(m)
                    if q != 1:events.append(dict(event_id=str(i),effective_on=c['dates'][i],new_units_per_old_unit=dict(numerator=q.numerator,denominator=q.denominator)))
                r=self.run_path(rows,events)
                self.assertEqual(r['chained_gross_factor'],expected['cumulative_gross'])
                self.assertEqual(r['cumulative_return'],expected['cumulative_return'])
                self.assertEqual(r['row_unit_basis'][-1],expected['final_units'])
                self.assertEqual([p['simple_return'] for p in r['pairs']],expected['pair_returns'])
                self.assertEqual(r['elapsed_calendar_days'],expected['calendar_days'])
                self.assertLessEqual(abs(Decimal(r['annualized_growth_decimal'])-Decimal(expected['cagr_act_365_fixed'])),Decimal('0.0000000000000000005'))

    def test_multiple_same_day_events_compose_once(self):
        events=copy.deepcopy(EVENTS);events.append(dict(event_id='second',effective_on='2020-01-06',new_units_per_old_unit=dict(numerator=3,denominator=1)))
        r=self.run_path(events=events);self.assertEqual(r['chained_gross_factor'],dict(numerator=33,denominator=10))

    def test_no_inplace_mutation(self):
        c=self.candidate();old=copy.deepcopy(c);account_prepared_candidate(c,policy=POLICY);self.assertEqual(c,old)

    def test_display_precision_independent_of_ambient_context(self):
        with localcontext() as ctx:
            ctx.prec=6;r=self.run_path()
        self.assertEqual(r,self.run_path())

    def test_hostile_ambient_decimal_context(self):
        expected=self.run_path()
        with localcontext() as ctx:
            ctx.prec=6;ctx.Emax=0;ctx.Emin=0
            ctx.traps[Inexact]=True;ctx.traps[Rounded]=True
            self.assertEqual(self.run_path(),expected)

    def test_invalid_close_values(self):
        for value in ['0','-1','NaN','Infinity','-Infinity',100]:
            with self.subTest(value=value),self.assertRaises(ValueError):
                rows=copy.deepcopy(ROWS);rows[1]['close']=value;self.run_path(rows=rows)

    def test_invalid_unit_ratios(self):
        for n,d in [(0,1),(-1,1),(1,0),(1,-1),(True,1),(1.5,1)]:
            with self.subTest(n=n,d=d),self.assertRaises(ValueError):
                es=copy.deepcopy(EVENTS);es[0]['new_units_per_old_unit']=dict(numerator=n,denominator=d);self.run_path(events=es)

    def test_duplicate_or_descending_dates(self):
        for rows in [[ROWS[0],ROWS[0]],list(reversed(ROWS))]:
            with self.assertRaises(ValueError):self.run_path(rows=rows,events=[])

    def test_missing_event_day_refused(self):
        es=copy.deepcopy(EVENTS);es[0]['effective_on']='2020-01-05'
        with self.assertRaises(ValueError):self.run_path(events=es)

    def test_initial_or_outside_event_refused(self):
        for day in ['2020-01-03','2020-01-01','2020-01-08']:
            with self.assertRaises(ValueError):
                es=copy.deepcopy(EVENTS);es[0]['effective_on']=day;self.run_path(events=es)

    def test_duplicate_event_id_refused(self):
        with self.assertRaises(ValueError):self.run_path(events=EVENTS+EVENTS)

    def test_no_implicit_policy(self):
        policy=dict(POLICY,days_per_year=252)
        with self.assertRaises(ValueError):self.run_path(policy=policy)

    def test_positive_annualization_clock(self):
        for days in [0,-1,True,1.5]:
            with self.assertRaises(ValueError):annualized_growth(Fraction(1),days)

    def test_positive_annualization_gross(self):
        for gross in [Fraction(0),Fraction(-1),1.0]:
            with self.assertRaises(ValueError):annualized_growth(gross,365)

    def test_incomplete_candidate_refused(self):
        for k,v in [('state','REVIEW'),('blockers',['bad']),('missing_requirements',['bad']),('cash_distributions_included',True),('noncash_unsupported_claims_ignored',True),('global_ohlc_waiver',True),('execution_admitted',True)]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                c=self.candidate();c[k]=v;account_prepared_candidate(c,policy=POLICY)

    def test_prepared_pair_tampering_refused(self):
        for k,v in [('raw_right_close','51'),('elapsed_calendar_days',1),('right_index',2),('event_ids',[]),('eligible_unit_multiplier',dict(numerator=1,denominator=1))]:
            with self.subTest(k=k),self.assertRaises(ValueError):
                c=self.candidate();c['pair_inputs'][0][k]=v;account_prepared_candidate(c,policy=POLICY)

    def test_cumulative_unit_tampering_refused(self):
        c=self.candidate();c['row_unit_basis'][1]['eligible_units_per_initial_close_unit']['numerator']=3
        with self.assertRaises(ValueError):account_prepared_candidate(c,policy=POLICY)

    def test_calendar_clock_tampering_refused(self):
        c=self.candidate();c['clock_evidence']['elapsed_calendar_days']=5
        with self.assertRaises(ValueError):account_prepared_candidate(c,policy=POLICY)

    def test_prepared_counts_or_lengths_refused(self):
        for key,value in [('observation_count',4),('pair_count',3),('row_unit_basis',[]),('pair_inputs',[])]:
            with self.subTest(key=key),self.assertRaises(ValueError):
                c=self.candidate();c[key]=value;account_prepared_candidate(c,policy=POLICY)

    def test_low_and_calendar_review_retained(self):
        r=account_prepared_candidate(self.candidate(),policy=POLICY)
        self.assertTrue(r['retained_nonblocking_conflicts']);self.assertTrue(r['unresolved_calendar_dates'])
        self.assertFalse(r['full_session_clock_certified']);self.assertFalse(r['backtesting_admitted']);self.assertFalse(r['total_return_admitted'])

if __name__=='__main__':unittest.main()
