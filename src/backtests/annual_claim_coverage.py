"""Join explicitly reviewed annual-report evidence; never infer event absence.

Primary-section assertions are human/source-qualified. This module checks their
scope, attribution, provenance, event applicability and chronological union; it
cannot infer the semantic truth or completeness of a PDF from its hash or words.
"""
from datetime import date,datetime,timedelta
from decimal import Decimal,InvalidOperation
from pathlib import Path
import hashlib,json

CLAIM_KINDS=('split','bonus','rights','demerger','merger','consolidation',
             'capital_reduction','other_held_unit_or_claim_change')
REVIEW_METHOD='PRIMARY_SECTIONS_AND_POSITIVE_EVENT_RECONCILIATION'
HOLDER_SCOPE='ELIGIBLE_PUBLIC_FULLY_PAID_ORDINARY_NON_TREASURY_NO_VOLUNTARY_ELECTIONS'
SECURITY_CLASS='ORDINARY_FULLY_PAID_EQUITY'
EVENT_ROLES=('MANDATORY_EXISTING_HOLDER_UNIT_CHANGE','MANDATORY_EXISTING_HOLDER_CLAIM_CHANGE',
 'INCOMING_HOLDER_ALLOTMENT','VOLUNTARY_OFFER','TREASURY_OR_SUBSIDIARY_ONLY','CASH_DIVIDEND')


def _day(value):
 if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value:raise ValueError('Canonical ISO date required')
 return value


def _hash(value):
 if not isinstance(value,str) or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):raise ValueError('Source hash required')
 return value


def _encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()


def _refs(claim):
 refs=claim.get('references',[])
 if not isinstance(refs,list):raise ValueError('Reference list required')
 for r in refs:
  _hash(r.get('source_sha256'));pages=r.get('pdf_pages',[])
  if (not pages and r.get('source_format')!='JSON') or any(type(p) is not int or p<1 for p in pages) or not isinstance(r.get('locator'),str) or not r['locator'].strip():raise ValueError('Primary PDF pages and locator required')
 return refs


def _positive_face(value):
 if isinstance(value,bool):raise ValueError('Invalid face value')
 try:q=Decimal(str(value))
 except (InvalidOperation,TypeError,ValueError) as e:raise ValueError('Invalid face value') from e
 if not q.is_finite() or q<=0:raise ValueError('Positive face value required')
 return q


def interval_gaps(start,end,intervals):
 """Inclusive date union; no inferred market sessions/holidays."""
 start,end=_day(start),_day(end)
 if start>end:raise ValueError('Reversed candidate')
 cursor=date.fromisoformat(start);last=date.fromisoformat(end);gaps=[]
 for a,b in sorted(intervals):
  a,b=date.fromisoformat(_day(a)),date.fromisoformat(_day(b))
  if a>b:raise ValueError('Reversed source interval')
  if b<cursor or a>last:continue
  if a>cursor:gaps.append({'from':cursor.isoformat(),'to':min(last,a-timedelta(days=1)).isoformat()})
  cursor=max(cursor,b+timedelta(days=1))
  if cursor>last:break
 if cursor<=last:gaps.append({'from':cursor.isoformat(),'to':last.isoformat()})
 return gaps


def join_annual_claim_coverage(request,year_packets,source_proof):
 """Return source-qualified interval evidence or explicit REVIEW/BLOCKED gates.

 The input profile excludes cash dividends only, never unknown noncash claims.
 No voluntary corporate election is modelled, but mandatory rights entitlements
 remain claims regardless of exercise. Source years may extend outside the
 requested endpoints; their positive events retain effective dates or intervals.
 """
 start,end=_day(request['actual_from']),_day(request['actual_to'])
 if start>=end:raise ValueError('Distinct ordered endpoints required')
 if request.get('holder_scope')!=HOLDER_SCOPE or request.get('security_class')!=SECURITY_CLASS or request.get('currency')!='INR' or request.get('cash_distributions_excluded') is not True:raise ValueError('Exact public eligible ordinary holder/profile scope required')
 if any(request.get(k) is True for k in ('backtesting_admitted','execution_admitted','total_return_admitted','noncash_claims_excluded')):raise ValueError('Unsupported requested admission/claim exclusion')
 _positive_face(request['face_value_inr']);series=request['series_id']
 if not isinstance(series,str) or ':' not in series:raise ValueError('Exact exchange/issuer series required')
 if not isinstance(year_packets,list):raise ValueError('Annual packets list required')
 seen=set();allrefs=[];gates=[];blocked=[];coverage=[];identity=[];events={};reviewed_years=[]
 required_years=set(range(date.fromisoformat(start).year+(start[5:]>'03-31'),date.fromisoformat(end).year+(end[5:]>'03-31')+1))
 fiscal_years=set()
 for p in year_packets:
  year=p['year_id']
  if year in seen:raise ValueError('Duplicate annual source-year packet')
  seen.add(year);left,right=_day(p['coverage_from']),_day(p['coverage_to'])
  if left>right:raise ValueError('Reversed fiscal report scope')
  if right<start or left>end:continue
  reviewed_years.append(year)
  # Fiscal-year scope is explicit; a single report cannot impersonate a multi-year inventory.
  fy=p.get('fiscal_year_end')
  if type(fy) is not int or (left,right)!=(f'{fy-1}-04-01',f'{fy}-03-31'):
   gates.append('EXACT_FISCAL_YEAR_SCOPE:'+str(year))
  elif fy in fiscal_years:raise ValueError('Duplicate fiscal report period')
  else:fiscal_years.add(fy)
  if p.get('series_id')!=series or p.get('security_class')!=SECURITY_CLASS or p.get('currency')!='INR':blocked.append('SOURCE_YEAR_SECURITY_ATTRIBUTION:'+year)
  if _positive_face(p['face_value_inr'])!=_positive_face(request['face_value_inr']):gates.append('FACE_VALUE_SCOPE_CHANGE:'+year)
  if p.get('source_kind')!='ISSUER_FULL_ANNUAL_REPORT' or p.get('full_annual_report_verified') is not True:gates.append('FULL_PRIMARY_REPORT:'+year)
  refs=_refs(p);allrefs+=refs
  if not refs or any(r.get('source_format')=='JSON' for r in refs):gates.append('PRIMARY_ANNUAL_REFERENCES:'+year)
  annual_hashes={r['source_sha256'] for r in refs if r.get('source_format')!='JSON'}
  ir=p.get('identity_review',{});allrefs+=_refs(ir)
  if not annual_hashes.intersection(r['source_sha256'] for r in _refs(ir)):gates.append('ANNUAL_IDENTITY_REFERENCE_BINDING:'+year)
  if ir.get('state')=='SOURCE_BOUNDED_RECONCILED' and ir.get('review_method')==REVIEW_METHOD and _refs(ir) and ir.get('review_rationale') and not ir.get('unresolved_requirements'):
   identity.append((left,right))
  else:gates.append('PRIMARY_YEAR_CLASS_CONTINUITY:'+year)
  cats=p.get('category_reviews',{});complete=True
  for kind in CLAIM_KINDS:
   review=cats.get(kind,{})
   if not isinstance(review,dict):raise ValueError('Claim category assertion must be an object')
   cr=_refs(review);allrefs+=cr
   if not annual_hashes.intersection(r['source_sha256'] for r in cr):gates.append('ANNUAL_CATEGORY_REFERENCE_BINDING:'+year+':'+kind)
   if review.get('state')!='SOURCE_BOUNDED_RECONCILED' or review.get('review_method')!=REVIEW_METHOD or not cr or not review.get('review_rationale') or review.get('unresolved_requirements'):
    gates.append('PRIMARY_CATEGORY_RECONCILIATION:'+year+':'+kind);complete=False
  if p.get('unresolved_claims') or p.get('unresolved_requirements'):gates.append('OPEN_SOURCE_YEAR_CLAIM:'+year);complete=False
  if complete and refs and p.get('full_annual_report_verified') is True:coverage.append((left,right))
  for e in p.get('events',[]):
   eid=e.get('event_id')
   if not isinstance(eid,str) or not eid:raise ValueError('Stable event ID required')
   er=_refs(e);allrefs+=er
   if not er:gates.append('PRIMARY_EVENT_REFERENCE:'+eid)
   if not isinstance(e.get('review_rationale'),str) or not e['review_rationale'].strip():gates.append('PRIMARY_EVENT_HOLDER_SCOPE_RATIONALE:'+eid)
   if e.get('temporal_source_requirement') and not e.get('temporal_source_requirement_resolved'):gates.append('PRIMARY_EVENT_TEMPORAL_SOURCE:'+eid)
   if e.get('series_id',series)!=series:blocked.append('EVENT_SECURITY_ATTRIBUTION:'+eid)
   role=e.get('existing_holder_role');kind=e.get('kind')
   if role not in EVENT_ROLES:gates.append('UNCLASSIFIED_EXISTING_HOLDER_EFFECT:'+eid)
   if kind not in CLAIM_KINDS and role!='CASH_DIVIDEND':gates.append('UNCLASSIFIED_EVENT_KIND:'+eid)
   effective=e.get('effective_on');interval=e.get('effective_interval')
   if effective is not None:
    effective=_day(effective);in_scope=start<effective<=end
   elif interval:
    a,b=_day(interval['from']),_day(interval['to'])
    if a>b:raise ValueError('Reversed event date scope')
    in_scope=a<=end and start<b
    if in_scope and role in ('MANDATORY_EXISTING_HOLDER_UNIT_CHANGE','MANDATORY_EXISTING_HOLDER_CLAIM_CHANGE'):gates.append('EXACT_MANDATORY_EVENT_EFFECTIVE_DATE:'+eid)
   else:
    in_scope=True
    if role not in ('CASH_DIVIDEND',):gates.append('EVENT_TEMPORAL_SCOPE:'+eid)
   for r in er:
    if r.get('source_format')=='JSON':
     row=r.get('raw_api_row',{})
     if row.get('symbol')!=series.split(':',1)[1] or row.get('series')!='EQ':blocked.append('EX_DATE_NATIVE_SECURITY_ATTRIBUTION:'+eid)
     if effective is not None:
      try:raw_ex=datetime.strptime(row.get('exDate',''),'%d-%b-%Y').date().isoformat()
      except (ValueError,TypeError):raw_ex=None
      if raw_ex!=effective:blocked.append('EX_DATE_NATIVE_ROW_MISMATCH:'+eid)
   canonical={k:e.get(k) for k in ('kind','existing_holder_role','effective_on','effective_interval','new_units_per_old_unit','implementation_verified','public_non_electing_holder_units_unchanged')}
   if eid in events:
    previous=events[eid]['assertion']
    if previous!=canonical:blocked.append('CONFLICTING_EVENT_ASSERTIONS:'+eid)
    events[eid]['references']+=er
   else:events[eid]=dict(event_id=eid,assertion=canonical,in_candidate_scope=in_scope,references=er,source_years=[],implementation_verified=e.get('implementation_verified') is True)
   events[eid]['source_years'].append(year)
   if not in_scope:continue
   if role=='MANDATORY_EXISTING_HOLDER_UNIT_CHANGE':
    if e.get('public_non_electing_holder_units_unchanged') is True:gates.append('CONTRADICTORY_MANDATORY_UNIT_HOLDER_SCOPE:'+eid)
    q=e.get('new_units_per_old_unit')
    if kind not in ('bonus','split') or not isinstance(q,dict) or set(q)!={'numerator','denominator'} or any(type(q[k]) is not int or q[k]<=0 for k in q) or e.get('implementation_verified') is not True:gates.append('IMPLEMENTED_MANDATORY_UNIT_RULE:'+eid)
   if role=='MANDATORY_EXISTING_HOLDER_CLAIM_CHANGE':gates.append('NONCASH_CLAIM_ACCOUNTING_REQUIRED:'+eid)
   if role in ('INCOMING_HOLDER_ALLOTMENT','TREASURY_OR_SUBSIDIARY_ONLY','VOLUNTARY_OFFER') and e.get('public_non_electing_holder_units_unchanged') is not True:gates.append('PUBLIC_HOLDER_EFFECT_NOT_RECONCILED:'+eid)
 for fy in sorted(required_years-fiscal_years):gates.append('MISSING_PRIMARY_FISCAL_YEAR:'+str(fy))
 identity_gaps=interval_gaps(start,end,identity);claim_gaps=interval_gaps(start,end,coverage)
 if identity_gaps:gates.append('PRIMARY_CLASS_COVERAGE_GAPS')
 if claim_gaps:gates.append('PRIMARY_HELD_CLAIM_COVERAGE_GAPS')
 required={r['source_sha256'] for r in allrefs};verified={}
 for h in sorted(required):
  try:
   proof=source_proof[h];path=Path(proof.get('native_path') or proof.get('frozen_path'));body=path.read_bytes()
   if hashlib.sha256(body).hexdigest()!=h or proof.get('bytes')!=len(body):raise ValueError('Native source integrity failed')
   source_refs=[r for r in allrefs if r['source_sha256']==h]
   if any(r.get('source_format')!='JSON' for r in source_refs) and not body.startswith(b'%PDF-'):raise ValueError('Primary PDF required')
   if any(r.get('source_format')=='JSON' for r in source_refs):
    rows=json.loads(body)
    for r in source_refs:
     if r.get('source_format')!='JSON':continue
     n=r.get('source_row_number')
     if type(n) is not int or n<1 or not isinstance(rows,list) or n>len(rows) or rows[n-1]!=r.get('raw_api_row'):raise ValueError('Exact native action row required')
   captures=[proof[k] for k in ('capture','capture_metadata','original_capture_metadata') if k in proof]
   if not captures or any(not isinstance(c,dict) for c in captures):raise ValueError('Capture metadata required')
   for cap in captures:
    if cap.get('sha256')!=h or cap.get('bytes')!=len(body) or cap.get('status',cap.get('status_code'))!=200:raise ValueError('Capture mismatch')
    if not cap.get('url') or not cap.get('retrieved_at_utc'):raise ValueError('Capture URL and timestamp required')
    if 'capture_id' in cap and hashlib.sha256(_encoded({k:v for k,v in cap.items() if k!='capture_id'})).hexdigest()!=cap['capture_id']:raise ValueError('Capture ID mismatch')
   count=proof.get('pdf_pages_count')
   if any(r.get('source_format')!='JSON' for r in source_refs) and (type(count) is not int or count<1 or any(page>count for r in source_refs for page in r.get('pdf_pages',[]))):raise ValueError('Missing native page count or out-of-range primary page')
   verified[h]=dict(bytes=len(body),native_path=str(path))
  except (KeyError,TypeError,ValueError,OSError):blocked.append('PRIMARY_SOURCE_PROVENANCE_OR_PAGE:'+h)
 reconciled={}
 for eid,event in sorted(events.items()):
  a=event['assertion']
  # Do not deduplicate undated uncertain events by a shared empty date.
  key=_encoded(a) if a.get('effective_on') else _encoded(dict(event_id=eid,assertion=a))
  if key in reconciled:
   existing=reconciled[key];existing['source_event_ids'].append(eid)
   existing['references']+=event['references'];existing['source_years']+=event['source_years']
  else:reconciled[key]=dict(event,source_event_ids=[eid])
 events={e['event_id']:e for e in reconciled.values()}
 source_gates=sorted(set(gates));source_blockers=sorted(set(blocked))
 state='BLOCKED' if source_blockers else 'REVIEW' if source_gates else 'SOURCE_BOUNDED_RECONCILED'
 result=dict(schema='annual-held-claim-coverage-join-v1',series_id=series,actual_from=start,actual_to=end,holder_scope=HOLDER_SCOPE,cash_distributions_excluded=True,noncash_claims_excluded=False,state=state,reviewed_source_years=sorted(reviewed_years),required_fiscal_year_ends=sorted(required_years),reviewed_fiscal_year_ends=sorted(fiscal_years),identity_coverage_gaps=identity_gaps,held_claim_coverage_gaps=claim_gaps,missing_requirements=source_gates,blockers=source_blockers,event_inventory=[events[k] for k in sorted(events)],verified_primary_source_hashes=sorted(verified),source_bounded_not_absolute_undisclosed_event_absence=True,source_semantics_manually_reviewed_not_inferred_from_hash=True,full_inception_coverage_certified=False,economic_returns_computed=False,total_return_admitted=False,execution_admitted=False,backtesting_admitted=False,prices_modified=False)
 result['annual_review_assertions']=year_packets
 result['primary_references']=allrefs
 result['join_code_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
 result['join_id']=hashlib.sha256(_encoded(dict(request=request,years=year_packets,source_hashes=sorted(required),schema=result['schema'],join_code_sha256=result['join_code_sha256']))).hexdigest()
 return result


def endpoint_evidence_from_annual_join(result):
 """Export conservative existing endpoint schemas, retaining every join gate.

 Only mandatory holder events enter the endpoint event adapter. Incoming issuer
 allotments and voluntary offers stay in the joined source inventory.
 """
 refs=[]
 for r in result.get('primary_references',[]):
  if r not in refs:refs.append(r)
 verified=result['state']=='SOURCE_BOUNDED_RECONCILED'
 common=dict(series_id=result['series_id'],security_class=SECURITY_CLASS,
  valid_from=result['actual_from'],valid_to=result['actual_to'],references=refs,
  state='VERIFIED' if verified else result['state'],annual_join_id=result['join_id'],
  missing_requirements=result['missing_requirements'],blockers=result['blockers'],
  source_bounded_not_absolute_undisclosed_event_absence=True,
  annual_review_assertions=result.get('annual_review_assertions',[]),
  cash_distributions_excluded=True,noncash_claims_excluded=False)
 identity=dict(common,schema='endpoint-economic-identity-evidence-v1',currency='INR',
  historical_economic_identity_supported=verified)
 events=[]
 for e in result['event_inventory']:
  a=e['assertion']
  if not e['in_candidate_scope'] or a['existing_holder_role'] not in EVENT_ROLES[:2]:continue
  events.append(dict(event_id=e['event_id'],kind=a['kind'],effective_on=a['effective_on'],
   new_units_per_old_unit=a['new_units_per_old_unit'],implemented=e.get('implementation_verified') is True,
   references=e['references']))
 action=dict(common,schema='endpoint-unit-action-coverage-v1',
  coverage_completeness='PRIMARY_SOURCE_BOUNDED_RECONCILIATION' if verified else 'UNRESOLVED',
  coverage_kinds=list(CLAIM_KINDS),events=events)
 return identity,action
