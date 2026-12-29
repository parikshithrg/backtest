"""Source-qualified reference terms; never an all-in execution fee schedule."""
from datetime import date
from decimal import Decimal

REQUIRED_COST_COMPONENTS=('STT','BROKERAGE','EXCHANGE','SEBI','INDIRECT_TAX','STAMP_DUTY','DP')

def _day(value):
    d=date.fromisoformat(value)
    if d.isoformat()!=value:raise ValueError('Canonical ISO date required')
    return value

def validate_reference_terms(terms):
    seen=set();groups={}
    for term in terms:
        if term['id'] in seen:raise ValueError('Duplicate historical term id')
        seen.add(term['id'])
        a,b=_day(term['valid_from']),_day(term['valid_through'])
        if a>b or term['state']!='SOURCE_SUPPORTED_REFERENCE' or not term['references']:
            raise ValueError('Source-supported bounded reference term required')
        for ref in term['references']:
            h=ref.get('source_sha256','')
            if len(h)!=64 or any(c not in '0123456789abcdef' for c in h) or not ref.get('locator'):
                raise ValueError('Exact source hash and locator required')
        if term['kind']=='COST_COMPONENT':
            if term['component'] not in REQUIRED_COST_COMPONENTS or term['basis']!='TURNOVER':raise ValueError('Explicit reference cost basis required')
            q=Decimal(term['rate_fraction'])
            if not q.is_finite() or q<0:raise ValueError('Nonnegative finite reference rate required')
            if tuple(term['sides'])!=('buy','sell'):raise ValueError('Both delivery sides explicitly required')
        elif term['kind']=='SETTLEMENT_REGIME':
            if term['cycle']!='T_PLUS_2_CLEARING_WORKING_DAYS' or term.get('client_cash_release_certified') is not False:
                raise ValueError('Nominal regime must not certify client release')
        else:raise ValueError('Unsupported historical reference term')
        key=(term['kind'],term.get('component'),term['scope']);groups.setdefault(key,[]).append((a,b))
    for intervals in groups.values():
        ordered=sorted(intervals)
        if any(a[1]>=b[0] for a,b in zip(ordered,ordered[1:])):raise ValueError('Overlapping reference intervals')
    return True

def lookup_reference_term(terms,*,kind,on,scope,component=None):
    validate_reference_terms(terms);_day(on)
    matches=[t for t in terms if t['kind']==kind and t['scope']==scope and t.get('component')==component and t['valid_from']<=on<=t['valid_through']]
    if len(matches)!=1:return dict(state='REVIEW',reason='NO_MATCHING_SOURCE_QUALIFIED_REFERENCE',term=None)
    return dict(state='SOURCE_SUPPORTED_REFERENCE',term=matches[0],execution_admitted=False)

def delivery_cost_coverage(terms,*,on,brokerage_scope):
    """Missing components remain unknown. No totals or contract-note rounding."""
    _day(on);found={};missing=[]
    for component in REQUIRED_COST_COMPONENTS:
        scope=brokerage_scope if component=='BROKERAGE' else 'RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY'
        record=lookup_reference_term(terms,kind='COST_COMPONENT',on=on,scope=scope,component=component)
        if record['state']=='SOURCE_SUPPORTED_REFERENCE':found[component]=record['term']['id']
        else:missing.append(component)
    return dict(state='REFERENCE_COMPONENTS_ONLY_EXECUTION_REVIEW',known_component_ids=found,
        missing_components=missing,all_in_cost_certified=False,rounding_aggregation_certified=False,
        tax_delivery_classification_required=True,execution_admitted=False)
