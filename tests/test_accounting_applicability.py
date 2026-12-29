import unittest
from backtests.accounting_applicability import case_applicability,HYPOTHETICAL_SCOPE

class ApplicabilityTests(unittest.TestCase):
 def args(self):
  c=dict(case_id='X|OLD|NEW|2020-01-02',symbol='X',canonical_entitlement={'numerator':5,'denominator':2},backtesting_admitted=False)
  e=dict(case_id=c['case_id'],source_hashes=['a'*64],public_facts={'implemented_unit_basis':True,'primary_implementation':True})
  return c,e
 def test_explicit_scope_arithmetic_not_actual_position(self):
  c,e=self.args();r=case_applicability(c,e,scope=HYPOTHETICAL_SCOPE);self.assertEqual(r['profiles']['retrospective_entitlement_arithmetic']['state'],'VERIFIED_FOR_EXPLICIT_HYPOTHETICAL_ARITHMETIC');self.assertFalse(r['backtesting_admitted']);self.assertFalse(r['private_records_loaded'])
 def test_scope_not_silently_assumed(self):
  c,e=self.args();r=case_applicability(c,e);self.assertEqual(r['profiles']['retrospective_entitlement_arithmetic']['state'],'REVIEW')
 def test_non_null_ratio_not_proof(self):
  c,e=self.args();e['public_facts']={};self.assertIsNone(case_applicability(c,e,scope=HYPOTHETICAL_SCOPE)['canonical_entitlement'])
 def test_implementation_not_proposal(self):
  c,e=self.args();e['public_facts']['primary_implementation']=False;self.assertEqual(case_applicability(c,e,scope=HYPOTHETICAL_SCOPE)['profiles']['retrospective_entitlement_arithmetic']['state'],'REVIEW')
 def test_private_records_not_generic_return_gate(self):
  c,e=self.args();r=case_applicability(c,e,scope=HYPOTHETICAL_SCOPE)
  for profile in ('mechanical_economic_return_inputs','synthetic_execution_inputs'):
   self.assertIn('ACTUAL_PRIVATE_HOLDER_RECORDS',r['profiles'][profile]['not_required']);self.assertEqual(r['profiles'][profile]['state'],'REVIEW')
 def test_causal_and_mechanical_requirements_differ(self):
  c,e=self.args();r=case_applicability(c,e,scope=HYPOTHETICAL_SCOPE)['profiles'];self.assertIn('DECISION_TIME_INFORMATION_AVAILABILITY',r['causal_signal_inputs']['required_public_evidence']);self.assertNotIn('DECISION_TIME_INFORMATION_AVAILABILITY',r['mechanical_economic_return_inputs']['required_public_evidence'])
 def test_fraction_preserved_not_rounded(self):
  c,e=self.args();r=case_applicability(c,e,scope=HYPOTHETICAL_SCOPE);self.assertEqual(r['canonical_entitlement'],dict(numerator=5,denominator=2));self.assertTrue(r['exact_fractions_do_not_certify_settlement'])
 def test_raw_description_doesnt_need_accounting(self):
  c,e=self.args();e['public_facts']={};r=case_applicability(c,e);self.assertEqual(r['profiles']['raw_observation_description']['state'],'ACCOUNTING_NOT_REQUIRED')
 def test_actual_account_distinct_not_requested(self):
  c,e=self.args();r=case_applicability(c,e);self.assertEqual(r['profiles']['actual_account_reconciliation']['state'],'NOT_REQUESTED');self.assertFalse(r['profiles']['actual_account_reconciliation']['private_records_loaded'])
 def test_missing_primary_hash_rejected(self):
  c,e=self.args();e['source_hashes']=[]
  with self.assertRaises(ValueError):case_applicability(c,e,scope=HYPOTHETICAL_SCOPE)
 def test_wrong_attribution_rejected(self):
  c,e=self.args();e['case_id']='Y|OLD|NEW|2020-01-02'
  with self.assertRaises(ValueError):case_applicability(c,e)
 def test_reconstruction_not_split(self):
  c,e=self.args();c.update(symbol='YESBANK',case_id='YESBANK|OLD|NEW|2020-03-16',canonical_entitlement=None);e.update(case_id=c['case_id'],public_facts={'reconstruction_threshold':True});r=case_applicability(c,e,scope=HYPOTHETICAL_SCOPE);self.assertEqual(r['profiles']['retrospective_entitlement_arithmetic']['state'],'NOT_APPLICABLE_ORDINARY_UNIT_RATIO')
 def test_favourable_cash_assumption_not_accepted(self):
  c,e=self.args();scope=dict(HYPOTHETICAL_SCOPE,cash_or_credit_assumed=True);self.assertEqual(case_applicability(c,e,scope=scope)['profiles']['retrospective_entitlement_arithmetic']['state'],'REVIEW')
