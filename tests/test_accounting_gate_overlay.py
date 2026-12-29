import unittest
from backtests.accounting_gate_overlay import validate_followup

class AccountingOverlayTests(unittest.TestCase):
 def packet(self,**kw):
  return dict(case_id='X|OLD|NEW|2020-01-02',symbol='X',backtesting_admitted=False,primary_evidence=[{'source_sha256':'a'*64}],**kw)
 def test_missing_capabilities_stay_review(self):
  r=validate_followup(self.packet());self.assertEqual(len(r['remaining_capability_reviews']),6);self.assertFalse(r['execution_admitted'])
 def test_term_pass_doesnt_admit_execution(self):
  r=validate_followup(self.packet(verified_capabilities={'declared_entitlement_basis':'PASS'},canonical_entitlement={'numerator':10,'denominator':2}));self.assertEqual(r['canonical_entitlement'],dict(numerator=5,denominator=1));self.assertEqual(len(r['remaining_capability_reviews']),5)
 def test_unknown_basis_ratio_rejected(self):
  with self.assertRaises(ValueError):validate_followup(self.packet(canonical_entitlement={'numerator':4,'denominator':1}))
 def test_conflict_cannot_be_voted_away(self):
  with self.assertRaises(ValueError):validate_followup(self.packet(verified_capabilities={'declared_entitlement_basis':'PASS'},canonical_entitlement={'numerator':4,'denominator':1},primary_ratio_conflict_unresolved=True))
 def test_bad_source_rejected(self):
  p=self.packet();p['primary_evidence']=[{'source_sha256':'fake'}]
  with self.assertRaises(ValueError):validate_followup(p)
 def test_pass_without_evidence_rejected(self):
  p=self.packet(verified_capabilities={'primary_implementation':'PASS'});p['primary_evidence']=[]
  with self.assertRaises(ValueError):validate_followup(p)
 def test_date_roles_not_collapsed(self):
  facts=[{'date':'2020-01-02','role':'EX_DATE'},{'date':'2020-01-05','role':'ALLOTMENT_DATE'}];self.assertEqual(validate_followup(self.packet(dated_facts=facts))['dated_facts'],facts)
 def test_noncanonical_date_rejected(self):
  with self.assertRaises(ValueError):validate_followup(self.packet(dated_facts=[{'date':'2020-1-2','role':'EX_DATE'}]))
 def test_admission_rejected(self):
  p=self.packet();p['backtesting_admitted']=True
  with self.assertRaises(ValueError):validate_followup(p)

 def test_source_scope_qualifier_preserved(self):
  p=self.packet(verified_capabilities={'listing_tradability':'PASS'},capability_qualifiers={'listing_tradability':'Issuer confirms listing date; not account credit'})
  self.assertEqual(validate_followup(p)['capability_qualifiers'],p['capability_qualifiers'])

 def test_legacy_scope_key_preserved(self):
  p=self.packet(capability_scopes={'credit_timing':'Issuer depository report only'})
  self.assertEqual(validate_followup(p)['capability_qualifiers'],p['capability_scopes'])
 def test_incompatible_source_admissions_rejected(self):
  for key in ('execution_admitted','prices_adjusted','price_factors_applied','economic_continuity_certified'):
   p=self.packet();p[key]=True
   with self.assertRaises(ValueError):validate_followup(p)
 def test_non_split_not_applicable_not_pending_ratio(self):
  r=validate_followup(self.packet(verified_capabilities={'declared_entitlement_basis':'NOT_APPLICABLE'}))
  self.assertNotIn('declared_entitlement_basis',r['remaining_capability_reviews'])

 def test_mismatched_symbol_rejected(self):
  p=self.packet();p['symbol']='Y'
  with self.assertRaises(ValueError):validate_followup(p)
