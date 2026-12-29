"""Descriptive reconstruction inventory constraints; no historical orders."""
from datetime import date
from fractions import Fraction


def reconstruction_inventory(units, session, *, covered_cohort_verified=False):
    """Evaluate only a specifically verified covered cohort, not generic buys.

    No threshold inference from a stock position: beneficial aggregate holdings,
    allotment cohort and contemporaneous evidence are separate input gates.
    The released date is documented by the issuer's actual depository filing.
    """
    if isinstance(units,bool) or not isinstance(units,int) or units<0:
        raise ValueError('Nonnegative whole units required')
    if date.fromisoformat(session).isoformat()!=session:
        raise ValueError('Canonical date required')
    base=dict(units=units,session=session,scheme_effective_on='2020-03-13',
        actual_release_on='2023-03-13',release_stage='START_OF_DAY',
        contemporaneous_knowledge_certified=False,execution_admitted=False,
        backtesting_admitted=False,ordinary_split_factor=None,
        holder_threshold_applied=False,locked_units=None,unrestricted_units=None)
    if session<'2020-03-13':
        return dict(base,state='OUTSIDE_RECONSTRUCTION_PERIOD')
    if session>='2023-03-13':
        return dict(base,state='THIS_DOCUMENTED_LOCKIN_RELEASED',
            locked_units={'numerator':0,'denominator':1},
            unrelated_holding_restrictions_cleared=False)
    if not covered_cohort_verified:
        return dict(base,state='REVIEW_HOLDER_COHORT_AND_THRESHOLD')
    locked=Fraction(units*3,4);free=Fraction(units,4)
    q=lambda v:dict(numerator=v.numerator,denominator=v.denominator)
    return dict(base,state='COVERED_COHORT_EXACT_CONSTRAINT_ONLY',
        locked_units=q(locked),unrestricted_units=q(free),
        fractional_settlement_required=locked.denominator!=1 or free.denominator!=1,
        rounding_applied=False)
