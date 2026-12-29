"""Purpose-specific accounting evidence gates, without simulation or admission.

Retrospective eligible-unit arithmetic is not an actual holder account, an
adjusted return series, a causal sample or a tradable-inventory claim.
"""
from fractions import Fraction

HYPOTHETICAL_SCOPE = {
    'kind':'HYPOTHETICAL_ELIGIBLE_FULLY_PAID_OLD_WHOLE_UNITS',
    'eligibility_assumed_for_arithmetic_only':True,
    'fractional_intermediate_units_preserved':True,
    'cash_or_credit_assumed':False,
    'actual_historical_holder_claim':False,
    'decision_or_signal_use':False,
}


def _scope_declared(scope):
    return isinstance(scope,dict) and all(scope.get(k)==v for k,v in HYPOTHETICAL_SCOPE.items())


def _ratio(value):
    if not isinstance(value,dict) or set(value)!= {'numerator','denominator'}:
        raise ValueError('Exact numerator/denominator required')
    n,d=value['numerator'],value['denominator']
    if type(n) is not int or type(d) is not int or n<=0 or d<=0:
        raise ValueError('Positive integral rational terms required')
    q=Fraction(n,d)
    return dict(numerator=q.numerator,denominator=q.denominator)


def case_applicability(case,evidence,*,scope=None):
    """Classify requirements by purpose; no private data are read or requested.

    ``evidence`` binds independently verified public facts to source hashes. No
    capability is inferred from a price jump, a date label or a non-null ratio.
    A caller may state a fixed hypothetical eligibility model for arithmetic;
    this is not evidence of an actual person owning any shares.
    """
    key=case['case_id'];symbol=case['symbol']
    if key.split('|')[0]!=symbol or evidence.get('case_id')!=key:
        raise ValueError('Exact evidence/case attribution required')
    if any(case.get(k) is True for k in ('backtesting_admitted','execution_admitted','price_factors_applied')):
        raise ValueError('This classifier cannot consume execution or edited-price admission')
    refs=sorted(set(evidence.get('source_hashes',[])))
    if any(len(h)!=64 or any(c not in '0123456789abcdef' for c in h) for h in refs):
        raise ValueError('Invalid public source hash')
    public=evidence.get('public_facts',{})
    basis=public.get('implemented_unit_basis') is True
    implementation=public.get('primary_implementation') is True
    if (basis or implementation or public.get('reconstruction_threshold')) and not refs:
        raise ValueError('Verified public facts need preserved source evidence')
    q=case.get('canonical_entitlement')
    if q is not None:q=_ratio(q)
    non_split=symbol=='YESBANK' and public.get('reconstruction_threshold') is True
    assumptions=_scope_declared(scope)
    missing=[]
    if not basis:missing.append('IMPLEMENTED_UNIT_DENOMINATION_AND_ORDER')
    if not implementation:missing.append('PRIMARY_IMPLEMENTATION')
    if q is None:missing.append('CANONICAL_EXACT_UNIT_RULE')
    if not assumptions:missing.append('EXPLICIT_HYPOTHETICAL_ELIGIBILITY_SCOPE')
    arithmetic_state='NOT_APPLICABLE_ORDINARY_UNIT_RATIO' if non_split else 'VERIFIED_FOR_EXPLICIT_HYPOTHETICAL_ARITHMETIC' if not missing else 'REVIEW'
    core_economic=['COMPLETE_APPLICABLE_CORPORATE_ACTION_COVERAGE','HISTORICAL_ECONOMIC_SECURITY_IDENTITY','EFFECTIVE_PRICE_UNIT_DATES','ECONOMIC_PRICE_OBSERVATIONS','DECLARED_CALENDAR_AND_RETURN_CLOCK','ADJUSTMENT_AND_NON_PRICE_CLAIM_ACCOUNTING']
    # Actual holder records are a purpose-specific input, not a perpetual gate
    # on generic research or a simulated account under a declared public model.
    profiles={
      'raw_observation_description':dict(state='ACCOUNTING_NOT_REQUIRED',required_public_evidence=[],required_model_contract=[],not_required=['ACTUAL_PRIVATE_HOLDER_RECORDS','HOLDER_CREDIT_OR_SELLABILITY','PRE_EVENT_PUBLICATION_TIMESTAMP'],external_data_integrity_requirements_still_apply=True),
      'retrospective_entitlement_arithmetic':dict(state=arithmetic_state,required_public_evidence=['IMPLEMENTED_UNIT_DENOMINATION_AND_ORDER','PRIMARY_IMPLEMENTATION'],required_model_contract=['EXPLICIT_HYPOTHETICAL_ELIGIBILITY_SCOPE','EXACT_FRACTIONS_NO_ROUNDING'],unresolved_requirements=[] if non_split else missing,not_required=['ACTUAL_PRIVATE_HOLDER_RECORDS','ACTUAL_CREDIT_DATE','LISTING_TRADABILITY','PRE_EVENT_PUBLICATION_TIMESTAMP'],retrospective_only=True),
      'mechanical_economic_return_inputs':dict(state='REVIEW',required_public_evidence=core_economic,required_model_contract=['RETROSPECTIVE_MECHANICAL_ACCOUNTING_POLICY','DECLARED_SAMPLE_SCOPE'],unresolved_requirements=list(core_economic),not_required=['ACTUAL_PRIVATE_HOLDER_RECORDS','HOLDER_LEVEL_SELLABILITY','PRE_EVENT_TIMESTAMP_IF_NOT_USED_FOR_DECISIONS_OR_SAMPLE_SELECTION']),
      'causal_signal_inputs':dict(state='REVIEW',required_public_evidence=core_economic+['DECISION_TIME_INFORMATION_AVAILABILITY','POINT_IN_TIME_OR_EXPLICIT_FIXED_UNIVERSE_SCOPE'],required_model_contract=['CAUSAL_DATA_TRANSFORM_POLICY','CAUSAL_SAMPLE_SELECTION_POLICY'],unresolved_requirements=core_economic+['DECISION_TIME_INFORMATION_AVAILABILITY','CAUSAL_TRANSFORM_AND_SELECTION_POLICY'],not_required=['ACTUAL_PRIVATE_HOLDER_RECORDS']),
      'synthetic_execution_inputs':dict(state='REVIEW',required_public_evidence=core_economic+['PUBLIC_ELIGIBILITY_AND_CUSTODY_RULES','CREDIT_SETTLEMENT_AND_TRADABILITY','CHOSEN_FRACTIONAL_IMPLEMENTATION','CAUSAL_INFORMATION_AVAILABILITY'],required_model_contract=['EXPLICIT_SIMULATED_INVENTORY_AND_SETTLEMENT_LEDGER','ELIGIBILITY_DERIVED_FROM_SIMULATED_HISTORY','EXECUTION_AND_CASH_CONTRACT'],unresolved_requirements=['PUBLIC_EVENT_AND_WINDOW_ACCOUNTING_COVERAGE','CREDIT_SETTLEMENT_AND_TRADABILITY','CHOSEN_FRACTIONAL_IMPLEMENTATION','CAUSAL_INFORMATION_AND_EXECUTION_CONTRACT'],not_required=['ACTUAL_PRIVATE_HOLDER_RECORDS']),
      'actual_account_reconciliation':dict(state='NOT_REQUESTED',required_public_evidence=['APPLICABLE_PUBLIC_RULES'],required_model_contract=['AUTHORIZED_ACTUAL_ACCOUNT_SCOPE'],required_private_evidence=['ACTUAL_AUTHORIZED_HOLDER_SNAPSHOT_AND_LEDGER'],private_records_loaded=False),
    }
    return dict(schema='accounting-gate-applicability-v1',case_id=key,symbol=symbol,canonical_entitlement=q if basis and implementation else None,source_hashes=refs,public_facts=public,hypothetical_scope=scope if assumptions else None,profiles=profiles,accounting_only_not_data_certification=True,pre_event_knowledge_required_for_predictive_or_selection_use=True,exact_fractions_do_not_certify_settlement=True,private_records_loaded=False,economic_study_windows_released=0,execution_admitted=False,backtesting_admitted=False,price_factors_applied=False)
