"""Keep corporate-action dates and first-observed native identifiers distinct."""
import json
from datetime import date
from .data_store import digest,encoded


def boundary_id(case):
 return '|'.join(case[k] for k in ('symbol','old_isin','new_isin','new_native_date'))


def _candidate(record):
 result=json.loads(json.dumps(record))
 for term in result.get('explicit_terms',[]):
  if 'terms_as_printed' in term:term['normalized_term_fragment']=term.pop('terms_as_printed')
 return result


def resolve_boundary(case,direct,alias,source):
 key=boundary_id(case)
 if any(r.get('case_id')!=key for r in (direct,alias,source)):raise ValueError('Boundary evidence key mismatch')
 left=date.fromisoformat(case['previous_native_date']);right=date.fromisoformat(case['new_native_date'])
 if left>=right:raise ValueError('Reversed boundary')
 if not alias.get('native_boundary_context_matches'):raise ValueError('Native boundary differs from frozen identity evidence')
 exact=[_candidate(r) for r in direct.get('exact_previous_native_date_unit_candidates',[])]
 inside=[_candidate(r) for r in direct.get('exact_interval_unit_candidates',[])]
 nearby=[_candidate(r) for r in direct.get('nearby_unit_candidates_review_only',[])]
 for r in exact:
  if date.fromisoformat(r['ex_date'])!=left:raise ValueError('Left endpoint candidate date mismatch')
 for r in inside:
  if not left<date.fromisoformat(r['ex_date'])<=right:raise ValueError('Strict interval candidate date mismatch')
 for r in nearby:
  if left<=date.fromisoformat(r['ex_date'])<=right:raise ValueError('Nearby record is inside date interval')
 primary=source.get('primary_boundary_evidence');primary_ok=False
 if primary:
  if primary.get('new_isin')!=case['new_isin']:raise ValueError('Primary new ISIN mismatch')
  sha=primary.get('source_sha256','')
  if len(sha)!=64 or any(c not in '0123456789abcdef' for c in sha):raise ValueError('Invalid primary source hash')
  primary_ok=primary.get('dealing_effective_on')==case['new_native_date']
 if primary_ok:state='PRIMARY_NON_SPLIT_IDENTIFIER_BOUNDARY_EXPLAINED';located=True;events=[]
 elif direct.get('conflicting_explicit_term_variants'):state='CONFLICTING_UNIT_TERMS_REVIEW';located=False;events=inside+exact
 elif inside:state='SOURCE_UNIT_EVENT_IN_NATIVE_LABEL_INTERVAL';located=any(x.get('explicit_terms') for x in inside);events=inside
 elif exact:state='SOURCE_UNIT_EVENT_ON_LAST_OLD_LABEL_DATE';located=any(x.get('explicit_terms') for x in exact);events=exact
 elif nearby:state='EARLIER_OR_NEARBY_UNIT_EVENT_TIMING_REVIEW';located=False;events=[]
 else:state='UNRESOLVED_UNIT_BOUNDARY';located=False;events=[]
 if state.startswith('SOURCE_UNIT_EVENT') and not located:state='UNIT_EVENT_TERMS_REVIEW'
 return dict(schema='unit-boundary-evidence-resolution-v1',case_id=key,symbol=case['symbol'],original_case=case,state=state,source_event_evidence_located=located,source_event_dates=sorted({x['ex_date'] for x in events}),unit_event_candidates=events,nearby_candidates_review_only=nearby,primary_identifier_evidence=primary,first_new_native_isin_date=case['new_native_date'],last_old_native_isin_date=case['previous_native_date'],compound_terms_sequence_review=bool(direct.get('combined_terms_need_sequence_review')),alias_ambiguities=alias.get('ambiguous_alias_candidates',[]),source_dates_shifted=False,raw_prices_changed=False,ratio_factors_applied=False,economic_continuity_certified=False,backtesting_admitted=False,resolution_scope='Published event evidence and observed native identifier timeline only; not execution or full economic continuity',limitations=['Source ex-date, price-unit change and first new native ISIN label are distinct timeline facts.','Printed API ISIN/current face value does not certify historical identity or unit terms.','Nearby dates are review context and are never moved to force an interval match.','All reconstructed holding constraints, compound-event order and execution accounting remain separately gated.'])


def resolution_key(case,direct,alias,source,code_hash):
 return digest(encoded(dict(case=case,direct=direct,alias=alias,source=source,code_hash=code_hash)))
