"""Prefix-safe conditional features and separate historical-evidence readiness."""
from datetime import date
from fractions import Fraction
import hashlib
import json
from .return_accounting import close_value, positive_ratio, ratio

POLICY = dict(schema='causal-input-policy-v1',decision_phase='BEFORE_NEXT_SOURCE_OBSERVED_SESSION_OPEN',
    price_lag_observations=1,warmup_observations=50,transform='FORWARD_ELIGIBLE_UNIT_CLOSE_EXCLUDING_CASH',
    availability_rule='VERIFIED_KNOWN_ON_STRICTLY_BEFORE_DECISION_DATE',
    conditional_assumptions=['CAPTURED_CLOSE_VERSION_AVAILABLE_BY_NEXT_OBSERVED_SESSION',
        'NO_UNKNOWN_HISTORICAL_PRICE_REVISION','CAPTURED_UNIT_TERMS_KNOWN_BY_EX_DATE'],
    sample_scope='FIXED_RETROSPECTIVE_STOCK_AND_WINDOW',backtesting_admitted=False,execution_admitted=False)

def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def event_fingerprint(event):
    return fingerprint({k:event[k] for k in ['event_id','effective_on','new_units_per_old_unit']})

def _day(s):
    d=date.fromisoformat(s)
    if d.isoformat()!=s:raise ValueError('Canonical date required')
    return d

def _availability(record, *, kind, target, not_before=None):
    """A shape check, not source authentication; integration must verify receipts."""
    if record is None:return None
    if (record.get('historically_verified') is not True or record.get('kind')!=kind or
        record.get('target_sha256')!=target or not record.get('references')):
        raise ValueError('Historically verified availability must bind exact source/terms')
    for ref in record['references']:
        h=ref.get('source_sha256','')
        if len(h)!=64 or any(c not in '0123456789abcdef' for c in h) or not ref.get('locator'):
            raise ValueError('Source/locator-bound availability evidence required')
    known=_day(record['known_on'])
    if not_before is not None and known<not_before:raise ValueError('Price known before observation')
    return known

def prepare_causal_inputs(rows,events,*,price_availability,event_availability,policy):
    """Prepare both lanes; unknown availability never becomes strict PASS."""
    if policy!=POLICY:raise ValueError('Exact declared causal policy required')
    if len(rows)<2:raise ValueError('At least two observed rows required')
    dates=[_day(r['session']) for r in rows]
    if dates!=sorted(set(dates)):raise ValueError('Unique ordered observations required')
    for r in rows:
        h=r.get('source_sha256','')
        if len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('Exact price source hash required')
    if set(price_availability)-{r['session'] for r in rows}:raise ValueError('Availability for unknown price row')
    if set(event_availability)-{e['event_id'] for e in events}:raise ValueError('Availability for unknown event')
    prices=[close_value(r['close']) for r in rows]
    pknown=[_availability(price_availability.get(r['session']),kind='PRICE_SOURCE_VERSION',target=r['source_sha256'],not_before=d) for r,d in zip(rows,dates)]
    schedule=[];seen=set()
    for e in events:
        d=_day(e['effective_on'])
        if e['event_id'] in seen or d<=dates[0]:raise ValueError('Unique events after initial-close basis required')
        seen.add(e['event_id'])
        q=positive_ratio(e['new_units_per_old_unit'])
        known=_availability(event_availability.get(e['event_id']),kind='UNIT_EVENT_TERMS',target=event_fingerprint(e))
        schedule.append((d,e['event_id'],q,known))
    schedule.sort()
    basis=Fraction(1);analytical=[];applied=[]
    for i,(d,p) in enumerate(zip(dates,prices)):
        for day,eid,q,known in schedule:
            if day==d:
                basis*=q;applied.append((eid,known))
            elif i and dates[i-1]<day<d:
                # Never silently bridge an unobserved operative event day.
                raise ValueError('Event effective date lacks observed CLOSE')
        analytical.append((p*basis,ratio(basis),list(applied)))
    output=[];w=policy['warmup_observations']
    for i,d in enumerate(dates):
        start=max(0,i-w);indices=list(range(start,i));warm=len(indices)==w
        applied_events=analytical[i-1][2] if i else []
        unknown_prices=[rows[j]['session'] for j in indices if pknown[j] is None]
        late_prices=[rows[j]['session'] for j in indices if pknown[j] is not None and pknown[j]>=d]
        unknown_events=[eid for eid,known in applied_events if known is None]
        late_events=[eid for eid,known in applied_events if known is not None and known>=d]
        strict_reasons=[];model_reasons=[]
        if not warm:strict_reasons.append('WARMUP_INCOMPLETE');model_reasons.append('WARMUP_INCOMPLETE')
        if unknown_prices:strict_reasons.append('PRICE_AVAILABILITY_UNKNOWN')
        if unknown_events:strict_reasons.append('ACTION_AVAILABILITY_UNKNOWN')
        if late_prices:strict_reasons.append('PRICE_NOT_KNOWN_BEFORE_DECISION');model_reasons.append('DOCUMENTED_LATE_PRICE_AVAILABILITY')
        if late_events:strict_reasons.append('ACTION_NOT_KNOWN_BEFORE_DECISION');model_reasons.append('DOCUMENTED_LATE_ACTION_AVAILABILITY')
        feature=ratio(analytical[i-1][0]) if i else None
        output.append(dict(decision_session=rows[i]['session'],decision_phase=policy['decision_phase'],
            source_window_start=rows[start]['session'] if indices else None,
            last_source_session=rows[i-1]['session'] if i else None,last_source_index=i-1 if i else None,
            usable_prior_observations=len(indices),warmup_complete=warm,
            applied_event_ids=[e[0] for e in applied_events],
            eligible_unit_basis=analytical[i-1][1] if i else None,
            conditional_state='CONDITIONAL_READY' if not model_reasons else 'NOT_READY',
            conditional_reasons=model_reasons,conditional_last_forward_close=feature if not model_reasons else None,
            strict_state='READY' if not strict_reasons else 'REVIEW',strict_reasons=strict_reasons,
            strict_last_forward_close=feature if not strict_reasons else None,
            unknown_price_availability=unknown_prices,late_price_availability=late_prices,
            unknown_event_availability=unknown_events,late_event_availability=late_events))
    return dict(schema='causal-price-input-preparation-v1',policy=json.loads(json.dumps(POLICY)),
        observations=len(rows),decision_records=len(output),rows=output,
        conditional_ready=sum(r['conditional_state']=='CONDITIONAL_READY' for r in output),
        strict_ready=sum(r['strict_state']=='READY' for r in output),
        historical_information_certified=all(r['strict_state']=='READY' for r in output[w:]) if len(output)>w else False,
        actual_strategy_signals_computed=False,backtesting_admitted=False,execution_admitted=False,
        point_in_time_universe_certified=False,full_session_calendar_certified=False)
