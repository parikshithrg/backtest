"""Exact entitlement arithmetic under explicit source bases; never adjusts prices."""
from fractions import Fraction
from decimal import Decimal,InvalidOperation


def positive_number(value):
 if isinstance(value,bool):raise ValueError('Boolean is not an entitlement number')
 try:v=Decimal(str(value))
 except (InvalidOperation,ValueError):raise ValueError('Invalid declared number')
 if not v.is_finite() or v<=0:raise ValueError('Declared number must be finite and positive')
 return Fraction(v)


def rational(value):
 return dict(numerator=value.numerator,denominator=value.denominator)


def compound_rule(old_face,new_face,bonus_numerator,bonus_denominator,*,entitlement_basis='UNKNOWN',basis_evidence_verified=False,source_hashes=()):
 old,new=positive_number(old_face),positive_number(new_face)
 if old<=new:raise ValueError('This rule supports a declared subdivision only')
 bn,bd=positive_number(bonus_numerator),positive_number(bonus_denominator)
 if bn.denominator!=1 or bd.denominator!=1:raise ValueError('Bonus ratio must use positive integer terms')
 split=old/new;bonus=bn/bd;post=split*(1+bonus);pre_new=split+bonus
 if entitlement_basis not in ('POST_SPLIT_UNITS','OLD_UNITS_NEW_FACE_ALLOTMENT','OLD_UNITS_OLD_FACE_THEN_SPLIT','UNKNOWN'):raise ValueError('Unspecified entitlement basis')
 if basis_evidence_verified and (not source_hashes or any(len(s)!=64 or any(c not in '0123456789abcdef' for c in s) for s in source_hashes)):raise ValueError('Verified basis needs source hashes')
 verified=basis_evidence_verified and entitlement_basis!='UNKNOWN'
 factor=post if entitlement_basis in ('POST_SPLIT_UNITS','OLD_UNITS_OLD_FACE_THEN_SPLIT') else pre_new if entitlement_basis=='OLD_UNITS_NEW_FACE_ALLOTMENT' else None
 return dict(schema='compound-declared-entitlement-rule-v1',split_units_per_old_unit=rational(split),declared_bonus_ratio=rational(bonus),entitlement_basis=entitlement_basis,basis_evidence_verified=verified,declared_total_units_per_old_unit=rational(factor) if verified else None,candidate_total_units_per_old_unit=dict(post_split_bonus_basis=rational(post),old_units_new_face_allotment_basis=rational(pre_new),old_units_old_face_then_split=rational(post)),declared_order=['SPLIT','BONUS_ON_SUBDIVIDED_UNITS'] if verified and entitlement_basis=='POST_SPLIT_UNITS' else ['BONUS_ON_OLD_FACE_UNITS','SPLIT_ALL_OLD_FACE_UNITS'] if verified and entitlement_basis=='OLD_UNITS_OLD_FACE_THEN_SPLIT' else None,source_hashes=sorted(set(source_hashes)),price_factor_applied=False,backtesting_admitted=False,qualifications=['A unit entitlement is not an automatic historical price adjustment or execution admission.','Record, ex, allotment and credit dates retain their distinct source roles.','Fractional entitlements need their own settlement rule; no favourable rounding.'])


def entitlement_for_units(old_units,rule):
 if isinstance(old_units,bool) or not isinstance(old_units,int) or old_units<0:raise ValueError('Nonnegative whole old units required')
 if not rule.get('basis_evidence_verified') or rule.get('declared_total_units_per_old_unit') is None:raise ValueError('Unverified basis cannot produce a canonical entitlement')
 q=rule['declared_total_units_per_old_unit'];exact=old_units*Fraction(q['numerator'],q['denominator']);whole=exact.numerator//exact.denominator;fraction=exact-whole
 split=rule['split_units_per_old_unit'];split=Fraction(split['numerator'],split['denominator']);bonus=rule['declared_bonus_ratio'];bonus=Fraction(bonus['numerator'],bonus['denominator']);basis=rule['entitlement_basis']
 if basis=='POST_SPLIT_UNITS':stages=[('split_units',old_units*split),('bonus_new_face_units',old_units*split*bonus)]
 elif basis=='OLD_UNITS_OLD_FACE_THEN_SPLIT':stages=[('bonus_old_face_units',old_units*bonus),('split_all_units',old_units*(1+bonus)*split)]
 else:stages=[('split_units',old_units*split),('bonus_new_face_units',old_units*bonus)]
 fractional_stages=[dict(stage=name,exact_units=rational(v)) for name,v in stages if v.denominator!=1]
 return dict(old_units=old_units,total_exact_units=rational(exact),whole_units=whole,fractional_units=rational(fraction),fractional_intermediate_stages=fractional_stages,fractional_settlement_required=bool(fraction or fractional_stages),cash_in_lieu_assumed=False,prices_adjusted=False,backtesting_admitted=False)


def reconcile_declared_claims(claims):
 """Agree explicit terms without voting away conflicting primary statements."""
 if not claims:return dict(state='REVIEW',canonical_rule=None,reason='NO_SOURCE_CLAIMS')
 terms=set();bases=set();implemented=False;hashes=set()
 for claim in claims:
  hashes.update(claim.get('source_hashes',[]))
  if claim.get('explicit_terms'):
   t=claim['explicit_terms'];terms.add((positive_number(t['old_face']),positive_number(t['new_face']),positive_number(t['bonus_numerator'])/positive_number(t['bonus_denominator'])))
  basis=claim.get('entitlement_basis','UNKNOWN')
  if claim.get('basis_verified') and basis!='UNKNOWN':bases.add(basis)
  implemented|=claim.get('implementation_verified') is True
 if len(terms)!=1 or len(bases)!=1:return dict(state='REVIEW',canonical_rule=None,reason='CONFLICTING_OR_INCOMPLETE_PRIMARY_TERMS',distinct_term_sets=len(terms),distinct_basis_sets=len(bases))
 if not implemented:return dict(state='REVIEW',canonical_rule=None,reason='PROPOSAL_WITHOUT_IMPLEMENTATION_EVIDENCE')
 old,new,bonus=next(iter(terms));basis=next(iter(bases))
 # Decimal face values were already parsed exactly; pass their finite decimal strings.
 old_text=str(Decimal(old.numerator)/Decimal(old.denominator));new_text=str(Decimal(new.numerator)/Decimal(new.denominator))
 rule=compound_rule(old_text,new_text,bonus.numerator,bonus.denominator,entitlement_basis=basis,basis_evidence_verified=True,source_hashes=hashes)
 return dict(state='DECLARED_ENTITLEMENT_RULE_VERIFIED',canonical_rule=rule,reason=None)
