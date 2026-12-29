"""Conservative per-case accounting capabilities over immutable event evidence."""
from datetime import date
from fractions import Fraction

CAPABILITIES = ('declared_entitlement_basis','primary_implementation',
                'holder_fraction_settlement','credit_timing',
                'listing_tradability','historical_knowledge_time')


def validate_followup(packet):
    if not packet.get('case_id') or not packet.get('symbol'):
        raise ValueError('Exact case and symbol required')
    if any(packet.get(k) is True for k in ('execution_admitted','prices_adjusted','price_factors_applied','economic_continuity_certified')):
        raise ValueError('Evidence review cannot assert execution, edits or continuity')
    if packet.get('backtesting_admitted') is not False:
        raise ValueError('Evidence review cannot admit backtesting')
    if packet['case_id'].split('|')[0]!=packet['symbol']:
        raise ValueError('Case symbol mismatch')
    evidence = packet.get('primary_evidence', [])
    for e in evidence:
        h=e.get('source_sha256','')
        if len(h)!=64 or any(c not in '0123456789abcdef' for c in h):
            raise ValueError('Primary evidence hash required')
    caps={k:packet.get('verified_capabilities',{}).get(k,'REVIEW') for k in CAPABILITIES}
    if any(v not in ('PASS','REVIEW','BLOCKED','NOT_APPLICABLE') for v in caps.values()):
        raise ValueError('Unknown accounting capability state')
    if any(v=='PASS' for v in caps.values()) and not evidence:
        raise ValueError('PASS requires preserved primary evidence')
    q=packet.get('canonical_entitlement')
    if q is not None:
        if caps['declared_entitlement_basis']!='PASS':
            raise ValueError('Canonical entitlement needs verified basis')
        if type(q.get('numerator')) is not int or type(q.get('denominator')) is not int or min(q['numerator'],q['denominator'])<=0:
            raise ValueError('Positive integer rational required')
        if packet.get('primary_ratio_conflict_unresolved'):
            raise ValueError('Unresolved primary conflict cannot have canonical ratio')
        f=Fraction(q['numerator'],q['denominator']);q=dict(numerator=f.numerator,denominator=f.denominator)
    for fact in packet.get('dated_facts',[]):
        d=fact.get('date')
        if not isinstance(d,str) or date.fromisoformat(d).isoformat()!=d or not fact.get('role'):
            raise ValueError('Dated fact requires canonical date and distinct role')
    # This only enumerates source-qualified capabilities, not universal holding
    # coverage. All applicability/causality and full-series checks remain live.
    return dict(case_id=packet['case_id'],symbol=packet['symbol'],
        verified_capabilities=caps,canonical_entitlement=q,
        remaining_capability_reviews=[k for k,v in caps.items() if v in ('REVIEW','BLOCKED')],
        applicability_qualifications=packet.get('applicability_qualifications',[]),
        capability_qualifiers=packet.get('capability_qualifiers',packet.get('capability_scopes',{})),
        verified_non_ratio_facts=packet.get('verified_non_ratio_facts',{}),
        dated_facts=packet.get('dated_facts',[]),
        primary_evidence=evidence,backtesting_admitted=False,
        execution_admitted=False,price_factors_applied=False)
