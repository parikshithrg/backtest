import copy
import unittest
from backtests.historical_execution_terms import validate_reference_terms,lookup_reference_term,delivery_cost_coverage

class HistoricalReferenceTermsTests(unittest.TestCase):
    def setUp(self):
        ref=[dict(source_sha256='a'*64,locator='synthetic rule fixture')]
        base=dict(kind='COST_COMPONENT',component='STT',state='SOURCE_SUPPORTED_REFERENCE',scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY',basis='TURNOVER',sides=['buy','sell'],references=ref)
        self.terms=[dict(base,id='old',valid_from='2007-01-01',valid_through='2012-06-30',rate_fraction='0.00125'),dict(base,id='new',valid_from='2012-07-01',valid_through='2019-12-31',rate_fraction='0.001')]
    def find(self,day,scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY'):
        return lookup_reference_term(self.terms,kind='COST_COMPONENT',on=day,scope=scope,component='STT')
    def test_effective_boundary(self):
        self.assertEqual(self.find('2012-06-30')['term']['rate_fraction'],'0.00125');self.assertEqual(self.find('2012-07-01')['term']['rate_fraction'],'0.001')
    def test_unknown_dates_scope_never_zero(self):
        self.assertEqual(self.find('2006-12-31')['state'],'REVIEW');self.assertEqual(self.find('2020-01-01')['state'],'REVIEW');self.assertEqual(self.find('2013-01-01','EQUITY_INTRADAY')['state'],'REVIEW')
    def test_zero_only_inside_explicit_supported_scope(self):
        t=copy.deepcopy(self.terms[0]);t.update(id='zero',component='BROKERAGE',scope='BROKER_RETAIL_DELIVERY',valid_from='2015-12-01',valid_through='2019-12-31',rate_fraction='0');self.terms.append(t)
        q=lambda d:lookup_reference_term(self.terms,kind='COST_COMPONENT',on=d,scope='BROKER_RETAIL_DELIVERY',component='BROKERAGE')
        self.assertIsNone(q('2015-11-30')['term']);self.assertEqual(q('2015-12-01')['term']['rate_fraction'],'0')
    def test_partial_components_not_all_in(self):
        r=delivery_cost_coverage(self.terms,on='2015-01-01',brokerage_scope='UNKNOWN_BROKER');self.assertEqual(r['known_component_ids'],{'STT':'new'});self.assertIn('BROKERAGE',r['missing_components']);self.assertFalse(r['all_in_cost_certified'])
    def test_overlap_and_duplicate_refused(self):
        with self.assertRaises(ValueError):validate_reference_terms(self.terms+[self.terms[0]])
        overlap=copy.deepcopy(self.terms[1]);overlap['valid_from']='2012-06-30'
        with self.assertRaises(ValueError):validate_reference_terms([self.terms[0],overlap])
    def test_bad_source_and_rate_refused(self):
        for field,value in [('references',[]),('rate_fraction','NaN'),('rate_fraction','-1'),('basis','UNKNOWN')]:
            t=copy.deepcopy(self.terms[0]);t[field]=value
            with self.assertRaises(ValueError):validate_reference_terms([t])
    def test_settlement_regime_is_not_cash_release(self):
        t=dict(id='t2',kind='SETTLEMENT_REGIME',state='SOURCE_SUPPORTED_REFERENCE',scope='NSE_EQ_NORMAL_ROLLING',valid_from='2007-01-01',valid_through='2019-12-31',cycle='T_PLUS_2_CLEARING_WORKING_DAYS',client_cash_release_certified=False,references=self.terms[0]['references'])
        self.assertTrue(validate_reference_terms([t]));t['client_cash_release_certified']=True
        with self.assertRaises(ValueError):validate_reference_terms([t])
    def test_reference_lookup_does_not_mutate(self):
        before=copy.deepcopy(self.terms);self.find('2013-01-01');self.assertEqual(before,self.terms)

if __name__=='__main__':unittest.main()
