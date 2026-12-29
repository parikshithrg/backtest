"""Conditional YESBANK scheme constraints from verified final-scheme wording.

No holder record, account aggregation, rounding, allocation or actual trade is
invented. This supplements rather than changes prior frozen reconstruction rules.
"""
from datetime import date
from fractions import Fraction


def rational(value):
    return {'numerator':value.numerator,'denominator':value.denominator}


def holder_constraint(aggregate_snapshot_units, session, *,
                      shareholder_scope_verified=False,
                      cohort='UNKNOWN', custody='UNKNOWN'):
    """Statutory threshold for a verified existing shareholder's snapshot total.

    ``shareholder_scope_verified`` is an external evidence assertion: this
    function does not decide how multiple demat accounts/PANs must aggregate.
    A custody-specific allocation or a later secondary acquisition is not
    interchangeable with the aggregate existing-holder snapshot.
    """
    q=aggregate_snapshot_units
    if isinstance(q,bool) or not isinstance(q,int) or q<0:
        raise ValueError('Nonnegative whole snapshot units required')
    if not isinstance(session,str) or date.fromisoformat(session).isoformat()!=session:
        raise ValueError('Canonical session date required')
    base=dict(schema='yesbank-conditional-holder-constraint-v1',
        aggregate_snapshot_units=q,session=session,
        threshold_operator='GREATER_THAN_OR_EQUAL',threshold_units=100,
        threshold_source='FINAL_GAZETTE_CLAUSE_3_8_AND_ISSUER_2020_FILING',
        original_nse_summary_discrepancy_preserved=True,
        scheme_effective_on='2020-03-13',actual_release_on='2023-03-13',
        locked_units=None,unrestricted_by_this_scheme_units=None,
        account_allocation_inferred=False,aggregation_method_inferred=False,
        rounding_applied=False,fractional_settlement_rule_verified=False,
        historical_holder_record_certified=False,
        contemporaneous_knowledge_certified=False,
        unrelated_constraints_cleared=False,prices_adjusted=False,
        execution_admitted=False,backtesting_admitted=False)
    if session<'2020-03-13':
        return dict(base,state='OUTSIDE_SCHEME_PERIOD')
    if session>='2023-03-13':
        return dict(base,state='THIS_DOCUMENTED_LOCKIN_RELEASED',locked_units=rational(Fraction(0)))
    if not shareholder_scope_verified:
        return dict(base,state='REVIEW_SHAREHOLDER_SNAPSHOT_SCOPE')
    if cohort!='EXISTING_AT_SCHEME_COMMENCEMENT':
        return dict(base,state='REVIEW_COHORT_SPECIFIC_RULES')
    if custody!='ORDINARY_BENEFICIARY_FREE_BALANCE':
        return dict(base,state='REVIEW_CUSTODY_AND_CORPORATE_ACTION_ALLOCATION')
    if q<100:
        return dict(base,state='VERIFIED_SMALL_HOLDER_EXEMPTION_CONSTRAINT_ONLY',locked_units=rational(Fraction(0)),unrestricted_by_this_scheme_units=rational(Fraction(q)))
    locked,free=Fraction(q*3,4),Fraction(q,4)
    return dict(base,state='FRACTIONAL_IMPLEMENTATION_REVIEW' if locked.denominator!=1 else 'VERIFIED_THRESHOLD_EXACT_CONSTRAINT_ONLY',
        locked_units=rational(locked),unrestricted_by_this_scheme_units=rational(free),
        fractional_implementation_required=locked.denominator!=1)
