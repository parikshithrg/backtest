"""Source-bounded endpoint share-value input preparation, never execution.

This narrow retrospective profile uses exactly two observed CLOSE values and
implemented held-unit changes between them. Cash distributions are excluded;
there is no total-return, path, signal, causally selected sample or fill claim.
Human-reviewed primary evidence assertions remain source/locator-bound. Reading
source bytes here checks integrity and raw quotes, not PDF semantic truth.
"""
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
import csv
import hashlib
import io
import json
import zipfile

PROFILE = 'retrospective_endpoint_close_share_value_inputs_excluding_cash_distributions'
SECURITY_CLASS = 'ORDINARY_FULLY_PAID_EQUITY'
COVERAGE_KINDS = frozenset(('split','bonus','rights','demerger','merger',
    'consolidation','capital_reduction','other_held_unit_or_claim_change'))


def _day(value):
    if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value:
        raise ValueError('Canonical ISO date required')
    return value


def _hash(value):
    if not isinstance(value,str) or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):
        raise ValueError('Content hash required')
    return value


def _encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()


def _number(value):
    if isinstance(value,bool):raise ValueError('Close cannot be boolean')
    try:v=Decimal(str(value))
    except (InvalidOperation,ValueError,TypeError) as e:raise ValueError('Invalid close') from e
    if not v.is_finite() or v<=0:raise ValueError('Positive finite close required')
    return v


def _references(claim):
    refs=claim.get('references',[])
    if not isinstance(refs,list):raise ValueError('Evidence references must be a list')
    for ref in refs:
        _hash(ref.get('source_sha256'))
        if not isinstance(ref.get('locator'),str) or not ref['locator'].strip():
            raise ValueError('Exact evidence locator required')
    return refs


def _scope(claim,request,start,end,kind):
    expected_schema='endpoint-economic-identity-evidence-v1' if kind=='identity' else 'endpoint-unit-action-coverage-v1'
    if claim.get('schema')!=expected_schema:return False
    if claim.get('series_id')!=request['series_id'] or claim.get('security_class')!=SECURITY_CLASS:return False
    left,right=claim.get('valid_from'),claim.get('valid_to')
    if left is None or right is None:return False
    if _day(left)>start or _day(right)<end:return False
    if claim.get('state')!='VERIFIED' or not _references(claim):return False
    if kind=='identity':return claim.get('currency')=='INR' and claim.get('historical_economic_identity_supported') is True
    return (claim.get('coverage_completeness')=='PRIMARY_SOURCE_BOUNDED_RECONCILIATION'
        and COVERAGE_KINDS<=set(claim.get('coverage_kinds',[])))


def _source_bodies(proof,hashes):
    bodies={};failures=[]
    for sha in sorted(hashes):
        try:
            p=proof[sha];path=Path(p.get('native_path') or p.get('frozen_path') or p.get('path'))
            body=path.read_bytes()
            if hashlib.sha256(body).hexdigest()!=sha or type(p.get('bytes')) is not int or len(body)!=p['bytes']:
                raise ValueError('Source integrity mismatch')
            cap=p.get('capture')
            if cap is not None:
                if cap.get('sha256')!=sha or cap.get('bytes')!=len(body) or cap.get('status')!=200:
                    raise ValueError('Source capture mismatch')
                if 'capture_id' in cap and hashlib.sha256(_encoded({k:v for k,v in cap.items() if k!='capture_id'})).hexdigest()!=cap['capture_id']:
                    raise ValueError('Source capture ID mismatch')
            bodies[sha]=body
        except (KeyError,TypeError,ValueError,OSError):failures.append(sha)
    return bodies,failures


def _native_quote(endpoint,body):
    """Verify selected frozen CSV row; never use previous-close as endpoint close."""
    member=endpoint.get('source_member');line=endpoint.get('source_csv_line')
    if not isinstance(member,str) or not member.lower().endswith('.csv') or type(line) is not int or line<2:
        raise ValueError('Exact native CSV member/line required')
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        rows=list(csv.DictReader(io.StringIO(archive.read(member).decode('utf-8-sig'))))
    row=rows[line-2]
    stamp=row.get('TIMESTAMP',row.get('TradDt'))
    fmt='%d-%b-%Y' if 'TIMESTAMP' in row else '%Y-%m-%d'
    observed=datetime.strptime(stamp,fmt).date().isoformat()
    if observed!=endpoint['session']:raise ValueError('Endpoint date differs from native source')
    if row.get('SYMBOL',row.get('TckrSymb'))!=endpoint.get('raw_symbol') or row.get('SERIES',row.get('SctySrs'))!=endpoint.get('trading_series'):
        raise ValueError('Endpoint raw security label differs')
    if row.get('ISIN','')!=(endpoint.get('raw_isin') or ''):raise ValueError('Endpoint ISIN differs from native source')
    if _number(row.get('CLOSE',row.get('ClsPric')))!=_number(endpoint['close']):raise ValueError('Endpoint close differs from native source')
    return dict(session=endpoint['session'],source_sha256=endpoint['source_sha256'],source_member=member,source_csv_line=line,
        close=endpoint['close'],raw_symbol=endpoint['raw_symbol'],trading_series=endpoint['trading_series'],raw_isin=endpoint.get('raw_isin') or '',native_close_verified=True)


def prepare_endpoint_inputs(request,endpoints,identity_evidence,action_evidence,source_proof,*,conflicts=()):
    """Prepare narrowly scoped inputs or return explicit REVIEW/BLOCKED gates.

    Request needs profile, series_id, requested_from, requested_through,
    endpoint_sessions (two explicit observed dates), endpoint_selection equal
    EXPLICIT_FROZEN_OBSERVATIONS and retrospective_only=True. It never selects
    replacement quotes or extrapolates from an unobserved requested boundary.

    Evidence intervals cover the *actual* endpoint range. Changes apply on
    (initial-close-session, final-close-session]; first-close units are already
    denominated in that session's quoted unit. Only implemented splits/bonuses
    are supported. Unsupported changes do not become neutral factors.
    """
    conflicts=list(conflicts)
    if request.get('profile')!=PROFILE or request.get('endpoint_selection')!='EXPLICIT_FROZEN_OBSERVATIONS' or request.get('retrospective_only') is not True:
        raise ValueError('Explicit retrospective endpoint profile/selection required')
    if not isinstance(request.get('series_id'),str) or ':' not in request['series_id']:raise ValueError('Exact exchange series required')
    if request.get('required_fields',['close'])!=['close']:raise ValueError('This contract verifies CLOSE only')
    if any(request.get(k) is True for k in ('backtesting_admitted','execution_admitted','total_return_requested','causal_sample_selection_admitted')):
        raise ValueError('Unsupported economic/causal/execution scope')
    rf,rt=_day(request['requested_from']),_day(request['requested_through'])
    sessions=request.get('endpoint_sessions',[])
    if len(sessions)!=2 or len(endpoints)!=2:raise ValueError('Exactly two explicit endpoints required')
    start,end=map(_day,sessions)
    if not rf<=start<end<=rt:raise ValueError('Endpoints must be ordered inside requested range')
    if [p.get('session') for p in endpoints]!=sessions or any(p.get('series_id')!=request['series_id'] for p in endpoints):raise ValueError('Endpoint/request attribution mismatch')
    exchange,ticker=request['series_id'].split(':',1)
    if exchange!='NSE':raise ValueError('This native-source adapter supports NSE ordinary EQ quotes only')
    for p in endpoints:
        _number(p.get('close'));_hash(p.get('source_sha256'))
        # The scope is deliberately exact-ticker EQ. A future alias/series
        # bridge requires its own dated, source-supported adapter contract.
        if p.get('raw_symbol')!=ticker or p.get('trading_series')!='EQ':
            raise ValueError('Endpoint raw symbol/series outside declared security selection')
    gates=[];blockers=[]
    if not _scope(identity_evidence,request,start,end,'identity'):gates.append('BOUNDED_PRIMARY_ECONOMIC_IDENTITY')
    if not _scope(action_evidence,request,start,end,'actions'):gates.append('BOUNDED_PRIMARY_HELD_UNIT_AND_CLAIM_ACTION_COVERAGE')
    references=_references(identity_evidence)+_references(action_evidence)
    schedule=[];seen=set();outside=[]
    for event in action_evidence.get('events',[]):
        event_id=event.get('event_id')
        if not event_id or event_id in seen:raise ValueError('Unique action identity required')
        seen.add(event_id)
        effective=event.get('effective_on')
        if effective is None:
            gates.append('EVENT_EFFECTIVE_PRICE_UNIT_DATE:'+event_id);continue
        effective=_day(effective)
        if not start<effective<=end:
            outside.append(event_id);continue
        refs=_references(event);references+=refs
        if not refs or event.get('implemented') is not True:gates.append('IMPLEMENTED_PRIMARY_EVENT_TERMS:'+event_id)
        kind=event.get('kind')
        if kind not in ('split','bonus'):
            blockers.append('UNSUPPORTED_HELD_UNIT_OR_CLAIM_EVENT:'+event_id);continue
        q=event.get('new_units_per_old_unit')
        if not isinstance(q,dict) or set(q)!={'numerator','denominator'} or any(type(q[k]) is not int or q[k]<=0 for k in q):
            gates.append('EXACT_EVENT_UNIT_RULE:'+event_id);continue
        ratio=Fraction(q['numerator'],q['denominator'])
        schedule.append(dict(event_id=event_id,kind=kind,effective_on=effective,new_units_per_old_unit=dict(numerator=ratio.numerator,denominator=ratio.denominator),references=refs))
    action_days={}
    for event in schedule:action_days.setdefault(event['effective_on'],[]).append(event['event_id'])
    gates+=['MULTIPLE_UNIT_EVENTS_REQUIRE_COMBINED_IMPLEMENTED_BASIS:'+d for d,ids in action_days.items() if len(ids)>1]
    required={r['source_sha256'] for r in references}|{p['source_sha256'] for p in endpoints}
    bodies,bad=_source_bodies(source_proof,required)
    blockers+=['SOURCE_PROVENANCE_OR_INTEGRITY:'+h for h in bad]
    verified_endpoints=[]
    for p in endpoints:
        if p['source_sha256'] not in bodies:continue
        try:verified_endpoints.append(_native_quote(p,bodies[p['source_sha256']]))
        except (ValueError,KeyError,IndexError,UnicodeError,zipfile.BadZipFile,TypeError):blockers.append('NATIVE_CLOSE_ENDPOINT_MISMATCH:'+p['session'])
    relevant=[];retained=[]
    exchange,symbol=request['series_id'].split(':',1)
    for conflict in conflicts:
        if conflict.get('exchange',exchange)!=exchange or conflict.get('symbol',symbol)!=symbol:continue
        if conflict.get('status','unresolved')!='unresolved':continue
        day=conflict.get('session')
        if day is None:
            gates.append('UNDATED_RELEVANT_SOURCE_CONFLICT');retained.append(conflict);continue
        day=_day(day)
        if not start<=day<=end:retained.append(dict(conflict,endpoint_scope_disposition='OUTSIDE_ACTUAL_ENDPOINT_INTERVAL'));continue
        fields=set(conflict.get('fields',[]))
        if fields&{'economic_identity','unit_basis'} or day in sessions and (not fields or 'close' in fields):
            blockers.append('REQUIRED_FIELD_SOURCE_CONFLICT:'+day);relevant.append(conflict)
        else:retained.append(dict(conflict,endpoint_scope_disposition='NOT_A_REQUIRED_ENDPOINT_FIELD_OR_OBSERVATION'))
    state='BLOCKED' if blockers else 'REVIEW' if gates else 'INPUTS_READY'
    result=dict(schema='endpoint-share-value-input-readiness-v1',profile=PROFILE,state=state,series_id=request['series_id'],requested_from=rf,requested_through=rt,actual_endpoint_from=start,actual_endpoint_through=end,explicit_boundary_selection=request['endpoint_selection'],raw_security_selection_policy='EXACT_REQUEST_TICKER_EQ',endpoints=verified_endpoints,implemented_unit_events=sorted(schedule,key=lambda e:(e['effective_on'],e['event_id'])),events_outside_actual_endpoint_interval=sorted(outside),missing_requirements=sorted(set(gates)),blockers=sorted(set(blockers)),retained_nonblocking_conflicts=retained,blocking_conflicts=relevant,required_source_hashes=sorted(required),cash_distributions_included=False,noncash_unsupported_claims_ignored=False,exhaustive_session_calendar_certified=False,daily_path_certified=False,actual_private_holder_records_required=False,holder_credit_or_sellability_certified=False,causal_sample_selection_certified=False,economic_returns_computed=False,total_return_admitted=False,execution_admitted=False,backtesting_admitted=False,prices_modified=False)
    result['capabilities']=dict(source_verified_close_endpoints='PASS' if len(verified_endpoints)==2 and not bad else 'REVIEW',bounded_primary_economic_identity='PASS' if _scope(identity_evidence,request,start,end,'identity') else 'REVIEW',bounded_primary_held_unit_and_claim_coverage='PASS' if _scope(action_evidence,request,start,end,'actions') else 'REVIEW',implemented_unit_events_prepared=len(schedule))
    result['contract_code_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    binding=dict(contract_code_sha256=result['contract_code_sha256'],request=request,endpoints=endpoints,identity_evidence=identity_evidence,action_evidence=action_evidence,source_hashes=sorted(required),conflicts=list(conflicts),contract_schema=result['schema'])
    result['preparation_id']=hashlib.sha256(_encoded(binding)).hexdigest()
    return result
