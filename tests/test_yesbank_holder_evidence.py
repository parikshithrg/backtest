import unittest
from backtests.yesbank_holder_evidence import holder_constraint as rule

class YesbankHolderEvidenceTests(unittest.TestCase):
    def verified(self,q,d='2021-01-01',**kw):
        options=dict(shareholder_scope_verified=True,cohort='EXISTING_AT_SCHEME_COMMENCEMENT',custody='ORDINARY_BENEFICIARY_FREE_BALANCE');options.update(kw)
        return rule(q,d,**options)
    def test_99_exempt(self):
        r=self.verified(99);self.assertEqual(r['locked_units'],dict(numerator=0,denominator=1));self.assertEqual(r['unrestricted_by_this_scheme_units']['numerator'],99)
    def test_exactly100_covered(self):
        r=self.verified(100);self.assertEqual(r['locked_units'],dict(numerator=75,denominator=1));self.assertEqual(r['unrestricted_by_this_scheme_units']['numerator'],25)
    def test_101_fraction_not_rounded(self):
        r=self.verified(101);self.assertEqual(r['state'],'FRACTIONAL_IMPLEMENTATION_REVIEW');self.assertEqual(r['locked_units'],dict(numerator=303,denominator=4));self.assertFalse(r['rounding_applied'])
    def test_unverified_total_not_assumed(self):self.assertEqual(rule(100,'2021-01-01')['state'],'REVIEW_SHAREHOLDER_SNAPSHOT_SCOPE')
    def test_post_scheme_buy_not_old_cohort(self):self.assertEqual(self.verified(100,cohort='POST_SCHEME_SECONDARY_BUY')['state'],'REVIEW_COHORT_SPECIFIC_RULES')
    def test_investor_bank_not_generic(self):self.assertEqual(self.verified(100,cohort='SCHEME_INVESTOR_BANK')['state'],'REVIEW_COHORT_SPECIFIC_RULES')
    def test_custody_exceptions_not_generic(self):
        for custody in ['CM_POOL','CUSA','PLEDGED','FROZEN','UNKNOWN']:
            self.assertEqual(self.verified(100,custody=custody)['state'],'REVIEW_CUSTODY_AND_CORPORATE_ACTION_ALLOCATION')
    def test_release_boundary(self):
        self.assertEqual(self.verified(100,'2023-03-12')['locked_units']['numerator'],75);self.assertEqual(self.verified(100,'2023-03-13')['locked_units']['numerator'],0)
    def test_before_scheme(self):self.assertEqual(self.verified(100,'2020-03-12')['state'],'OUTSIDE_SCHEME_PERIOD')
    def test_no_aggregation_or_allocation_inferred(self):
        r=self.verified(100);self.assertFalse(r['account_allocation_inferred']);self.assertFalse(r['aggregation_method_inferred'])
    def test_no_execution_or_knowledge_admission(self):
        r=self.verified(100);self.assertFalse(r['execution_admitted']);self.assertFalse(r['backtesting_admitted']);self.assertFalse(r['contemporaneous_knowledge_certified'])
    def test_invalid_snapshot(self):
        for q in [True,-1,1.5,'100']:
            with self.assertRaises(ValueError):self.verified(q)
    def test_invalid_date(self):
        with self.assertRaises(ValueError):self.verified(100,'2021-1-1')
