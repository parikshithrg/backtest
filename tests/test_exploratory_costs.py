from pathlib import Path
from decimal import Decimal as D, localcontext, Inexact, Rounded
import ast
import unittest
from backtests.exploratory_costs import stress_cost, MODEL
from backtests.baseline_brackets_v2 import stress_cost as original_cost
from backtests.execution_scenarios import SCENARIOS


def terms():
    return [dict(id='test-'+start, kind='COST_COMPONENT', component='STT',
                 valid_from=start, valid_through=end, state='SOURCE_SUPPORTED_REFERENCE',
                 references=[dict(source_sha256='0'*64, locator='synthetic test fixture')],
                 basis='TURNOVER', scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY',
                 sides=['buy','sell'], rate_fraction=rate)
            for start,end,rate in [('2007-01-01','2012-06-30','.00125'),
                                   ('2012-07-01','2019-12-31','.001')]]


class ExploratoryCostTests(unittest.TestCase):
    def test_same_baseline_arithmetic_every_scenario_and_reference_boundary(self):
        for s in SCENARIOS:
            for day in ['2007-01-01','2012-06-30','2012-07-01','2019-12-31']:
                for quantity,price in [(1,'.05'),(249,'100.05'),(500,'246.75')]:
                    a=stress_cost([],day,quantity,D(price),s)
                    b=original_cost(terms(),day,quantity,D(price),s)
                    for key in ['tax_equivalent_model_reserve','residual_model_reserve','total']:
                        self.assertEqual(a[key],b[key])
                    self.assertFalse(a['extrapolated_outside_legacy_reference_scope'])
                    self.assertIsNone(a['reference_term_id'])

    def test_extrapolation_labeled_without_fake_reference(self):
        for day in ['2000-01-03','2026-11-30']:
            a=stress_cost([],day,100,D('100'),SCENARIOS[1])
            self.assertTrue(a['extrapolated_outside_legacy_reference_scope'])
            self.assertIn('MODEL_ASSUMPTION',a['cost_evidence_state'])
            self.assertFalse(a['actual_intraday_or_delivery_costs_certified'])
            self.assertIsNone(a['reference_term_id'])
        self.assertEqual(stress_cost([],'2000-01-03',100,D('100'),SCENARIOS[1])['tax_equivalent_model_reserve'],D('12.50'))
        self.assertEqual(stress_cost([],'2026-11-30',100,D('100'),SCENARIOS[1])['tax_equivalent_model_reserve'],D('10.00'))

    def test_bad_fills_refused(self):
        for quantity,price in [(0,'100'),(True,'100'),(1,'0'),(1,'NaN'),(1,'Infinity')]:
            with self.assertRaises(ValueError):stress_cost([],'2026-01-01',quantity,D(price),SCENARIOS[1])

    def test_hostile_decimal_context(self):
        expected=stress_cost([],'2026-01-01',249,D('100.05'),SCENARIOS[0])
        with localcontext() as c:
            c.prec=2;c.Emin=0;c.Emax=0;c.traps[Inexact]=True;c.traps[Rounded]=True
            self.assertEqual(stress_cost([],'2026-01-01',249,D('100.05'),SCENARIOS[0]),expected)

    def test_execution_function_is_exact_rule_clone(self):
        root=Path(__file__).resolve().parents[1]/'src/backtests'
        def function(path):
            return next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='simulate')
        self.assertEqual(ast.dump(function(root/'universe_kernel.py')),ast.dump(function(root/'exploratory_kernel.py')))

if __name__=='__main__':unittest.main()
