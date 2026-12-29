import unittest
from backtests.compound_unit_rules import compound_rule,entitlement_for_units

class CompoundUnitRulesTests(unittest.TestCase):
 def test_unknown_basis_does_not_select_price_fitting_factor(self):
  r=compound_rule(2,1,1,2);self.assertIsNone(r['declared_total_units_per_old_unit']);self.assertEqual(r['candidate_total_units_per_old_unit']['post_split_bonus_basis'],dict(numerator=3,denominator=1));self.assertEqual(r['candidate_total_units_per_old_unit']['old_units_new_face_allotment_basis'],dict(numerator=5,denominator=2))
  with self.assertRaises(ValueError):entitlement_for_units(100,r)
 def test_verified_postsplit_basis_uses_subdivided_denominator(self):
  r=compound_rule(2,1,1,2,entitlement_basis='POST_SPLIT_UNITS',basis_evidence_verified=True,source_hashes=['a'*64]);x=entitlement_for_units(1,r);self.assertEqual(x['whole_units'],3);self.assertFalse(x['fractional_settlement_required']);self.assertFalse(r['price_factor_applied'])
 def test_old_unit_new_face_basis_has_different_entitlement_no_rounding(self):
  r=compound_rule(2,1,1,2,entitlement_basis='OLD_UNITS_NEW_FACE_ALLOTMENT',basis_evidence_verified=True,source_hashes=['a'*64]);x=entitlement_for_units(1,r);self.assertEqual(x['whole_units'],2);self.assertEqual(x['fractional_units'],dict(numerator=1,denominator=2));self.assertTrue(x['fractional_settlement_required']);self.assertFalse(x['cash_in_lieu_assumed'])
 def test_split_then_one_for_one_known_answer(self):
  r=compound_rule(10,2,1,1,entitlement_basis='POST_SPLIT_UNITS',basis_evidence_verified=True,source_hashes=['a'*64]);self.assertEqual(entitlement_for_units(7,r)['whole_units'],70)
 def test_bad_terms_and_missing_proof_rejected(self):
  for args in [(0,1,1,1),(1,2,1,1),(10,2,0,1),(10,2,1,0),('NaN',2,1,1),(10,2,1.5,1)]:
   with self.assertRaises(ValueError):compound_rule(*args)
  with self.assertRaises(ValueError):compound_rule(10,2,1,1,entitlement_basis='POST_SPLIT_UNITS',basis_evidence_verified=True)
 def test_basis_label_without_evidence_is_not_verified(self):
  r=compound_rule(10,2,1,1,entitlement_basis='POST_SPLIT_UNITS');self.assertFalse(r['basis_evidence_verified']);self.assertIsNone(r['declared_total_units_per_old_unit'])
 def test_position_quantity_must_be_whole_and_nonnegative(self):
  r=compound_rule(10,2,1,1,entitlement_basis='POST_SPLIT_UNITS',basis_evidence_verified=True,source_hashes=['a'*64])
  for q in [-1,1.5,True]:
   with self.assertRaises(ValueError):entitlement_for_units(q,r)

 def test_old_face_bonus_then_split_keeps_fractional_intermediate_gate(self):
  r=compound_rule(2,1,1,2,entitlement_basis='OLD_UNITS_OLD_FACE_THEN_SPLIT',basis_evidence_verified=True,source_hashes=['a'*64]);x=entitlement_for_units(1,r);self.assertEqual(x['whole_units'],3);self.assertEqual(x['fractional_units'],dict(numerator=0,denominator=1));self.assertTrue(x['fractional_settlement_required']);self.assertEqual(x['fractional_intermediate_stages'][0]['exact_units'],dict(numerator=1,denominator=2))
 def test_old_face_bonus_one_for_one_then_split_exact_total(self):
  r=compound_rule(10,5,1,1,entitlement_basis='OLD_UNITS_OLD_FACE_THEN_SPLIT',basis_evidence_verified=True,source_hashes=['a'*64]);self.assertEqual(entitlement_for_units(17,r)['whole_units'],68);self.assertFalse(entitlement_for_units(17,r)['fractional_settlement_required'])

 def test_primary_conflict_cannot_be_outvoted_or_price_fitted(self):
  from backtests.compound_unit_rules import reconcile_declared_claims
  a=dict(explicit_terms=dict(old_face=10,new_face=5,bonus_numerator=1,bonus_denominator=1),entitlement_basis='POST_SPLIT_UNITS',basis_verified=True,implementation_verified=True,source_hashes=['a'*64])
  b={**a,'explicit_terms':dict(old_face=10,new_face=5,bonus_numerator=1,bonus_denominator=2),'source_hashes':['b'*64]}
  r=reconcile_declared_claims([a,a,a,b]);self.assertEqual(r['state'],'REVIEW');self.assertIsNone(r['canonical_rule'])
 def test_proposal_alone_is_not_implemented_entitlement(self):
  from backtests.compound_unit_rules import reconcile_declared_claims
  a=dict(explicit_terms=dict(old_face=10,new_face=1,bonus_numerator=1,bonus_denominator=1),entitlement_basis='POST_SPLIT_UNITS',basis_verified=True,implementation_verified=False,source_hashes=['a'*64]);self.assertIsNone(reconcile_declared_claims([a])['canonical_rule'])
 def test_matching_source_terms_yield_exact_rule(self):
  from backtests.compound_unit_rules import reconcile_declared_claims
  a=dict(explicit_terms=dict(old_face=10,new_face=2,bonus_numerator=1,bonus_denominator=1),entitlement_basis='POST_SPLIT_UNITS',basis_verified=True,implementation_verified=True,source_hashes=['a'*64]);r=reconcile_declared_claims([a]);self.assertEqual(r['canonical_rule']['declared_total_units_per_old_unit'],dict(numerator=10,denominator=1))
