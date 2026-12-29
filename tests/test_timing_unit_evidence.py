import unittest
from copy import deepcopy
from backtests.timing_unit_evidence import verify_timeline

class TimingEvidenceTests(unittest.TestCase):
 def fixture(self):
  case=dict(symbol='TEST',old_isin='OLD',new_isin='NEW',previous_native_date='2020-01-06',new_native_date='2020-01-07')
  event=dict(ex_date='2020-01-03',raw_api_row=dict(symbol='TEST',recDate='06-Jan-2020'),native_event_verified=True,explicit_terms=[dict(kind='split',old_face_value_inr='10',new_face_value_inr='2',declared_new_units_per_old_unit=dict(numerator=5,denominator=1))])
  quotes=[dict(session=d,raw_isin=i,close=p,native_quote_verified=True) for d,i,p in [('2020-01-02','OLD','500'),('2020-01-03','OLD','110'),('2020-01-06','OLD','109'),('2020-01-07','NEW','108')]]
  return case,event,quotes
 def test_two_old_label_sessions_on_or_after_exdate_are_literal_facts(self):
  c,e,q=self.fixture();r=verify_timeline(c,e,q,[x['session'] for x in q]);self.assertTrue(r['timing_fact_review_resolved']);self.assertEqual(r['old_label_observed_sessions_on_or_after_ex_date'],2);self.assertEqual(r['published_ex_date'],'2020-01-03');self.assertEqual(r['first_new_native_date'],'2020-01-07');self.assertFalse(r['backtesting_admitted'])
 def test_weekend_is_not_filled(self):
  c,e,q=self.fixture();r=verify_timeline(c,e,q,[x['session'] for x in q]);self.assertEqual(len(r['native_timeline']),4);self.assertNotIn('2020-01-04',[x['session'] for x in r['native_timeline']])
 def test_missing_observed_reference_session_is_rejected(self):
  c,e,q=self.fixture()
  with self.assertRaises(ValueError):verify_timeline(c,e,q,[x['session'] for x in q]+['2020-01-05'])
 def test_missing_exact_exdate_is_not_replaced_by_nearest_quote(self):
  c,e,q=self.fixture();q=[x for x in q if x['session']!='2020-01-03']
  with self.assertRaises(ValueError):verify_timeline(c,e,q)
 def test_native_identifier_reversion_or_wrong_boundary_rejected(self):
  c,e,q=self.fixture();q[2]['raw_isin']='OTHER'
  with self.assertRaises(ValueError):verify_timeline(c,e,q)
 def test_market_price_change_never_serves_as_ratio_acceptance_rule(self):
  c,e,q=self.fixture();q[1]['close']='900';r=verify_timeline(c,e,q);self.assertTrue(r['timing_fact_review_resolved']);self.assertFalse(r['diagnostics']['acceptance_uses_price_ratio']);self.assertFalse(r['price_adjustment_factors_applied'])
 def test_missing_or_conflicting_declared_terms_rejected(self):
  c,e,q=self.fixture();e['explicit_terms']=[]
  with self.assertRaises(ValueError):verify_timeline(c,e,q)
  c,e,q=self.fixture();e['explicit_terms'][0]['declared_new_units_per_old_unit']['numerator']=10
  with self.assertRaises(ValueError):verify_timeline(c,e,q)
 def test_unknown_provenance_and_wrong_issuer_never_pass(self):
  c,e,q=self.fixture();e['native_event_verified']=False
  with self.assertRaises(ValueError):verify_timeline(c,e,q)
  c,e,q=self.fixture();q[0]['native_quote_verified']=False
  with self.assertRaises(ValueError):verify_timeline(c,e,q)
  c,e,q=self.fixture();e['raw_api_row']['symbol']='OTHER'
  with self.assertRaises(ValueError):verify_timeline(c,e,q)
