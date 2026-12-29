"""Inventory execution inputs without generating orders or admitting real fills."""
from decimal import Decimal
from datetime import date

PROFILES={'NEXT_OPEN_MARKET':['open','close','volume'],
          'DAILY_BRACKET':['open','high','low','close','volume']}

def prepare_execution_handoff(causal,native_rows,requirements):
    if causal.get('backtesting_admitted') is not False or causal.get('execution_admitted') is not False:
        raise ValueError('Unadmitted causal input packet required')
    if len(native_rows)!=causal['observations'] or len(causal['rows'])!=len(native_rows):raise ValueError('Exact native/decision count binding required')
    sessions=[r['session'] for r in native_rows]
    if sessions!=sorted(set(sessions)) or any(date.fromisoformat(s).isoformat()!=s for s in sessions):raise ValueError('Canonical ordered native dates required')
    output=[]
    for i,(bar,decision) in enumerate(zip(native_rows,causal['rows'])):
        if decision['decision_session']!=bar['session']:raise ValueError('Exact decision/execution session binding required')
        if i and decision['last_source_session']!=sessions[i-1]:raise ValueError('Previous source-observed signal CLOSE required')
        values=bar['native_values'];prices={k:Decimal(values[k]) for k in ['open','high','low','close']};volume=Decimal(values['volume'])
        if any(not v.is_finite() or v<=0 for v in prices.values()) or not volume.is_finite() or volume<0 or volume!=volume.to_integral_value():raise ValueError('Valid native execution fields required')
        if not prices['low']<=min(prices['open'],prices['close'])<=max(prices['open'],prices['close'])<=prices['high']:raise ValueError('Invalid native OHLC')
        profiles={}
        for name,fields in PROFILES.items():
            conflicts=[c for c in bar['retained_source_conflicts'] if c.get('status','unresolved')=='unresolved' and (not c.get('fields') or set(str(f).lower() for f in c['fields']) & set(fields))]
            reasons=[k for k,v in requirements.items() if v['state']=='REVIEW' and k not in ['LOW_SOURCE_CONFLICT']]
            if conflicts:reasons.append('REQUIRED_FIELD_SOURCE_CONFLICT')
            if decision['conditional_state']!='CONDITIONAL_READY':reasons.append('CAUSAL_WARMUP_OR_INFORMATION_NOT_READY')
            if not volume:reasons.append('ZERO_VOLUME_NO_FILL')
            profiles[name]=dict(required_fields=fields,native_fields_present=True,required_field_conflicts=conflicts,
                field_scope_state='REVIEW' if conflicts else 'SOURCE_FIELDS_AVAILABLE',
                conditional_input_ready=decision['conditional_state']=='CONDITIONAL_READY',
                historical_execution_state='REVIEW',unresolved_requirements=sorted(set(reasons)))
        output.append(dict(session=bar['session'],signal_source_session=decision['last_source_session'],
            source_sha256=bar['source_sha256'],data_origin='historical_source_inventory',
            next_session_mapping='NEXT_SOURCE_OBSERVED_NOT_COMPLETE_EXCHANGE_CERTIFIED',profiles=profiles,
            historical_execution_admitted=False,orders_generated=0))
    summary={name:dict(native_field_rows=len(output),field_scope_unconflicted_rows=sum(r['profiles'][name]['field_scope_state']=='SOURCE_FIELDS_AVAILABLE' for r in output),conditional_and_field_scope_available_rows=sum(r['profiles'][name]['field_scope_state']=='SOURCE_FIELDS_AVAILABLE' and r['profiles'][name]['conditional_input_ready'] for r in output),historical_execution_ready_rows=0) for name in PROFILES}
    return dict(schema='execution-input-handoff-v1',state='SOURCE_INPUTS_INVENTORIED_HISTORICAL_EXECUTION_REVIEW',
        rows=output,summary=summary,requirements=requirements,actual_orders_generated=0,
        actual_fills_computed=0,historical_execution_admitted=False,backtesting_admitted=False)
