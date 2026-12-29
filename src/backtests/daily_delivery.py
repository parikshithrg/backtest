"""Exact-session research/execution join. Never treats adjusted prices as rupees."""
from copy import deepcopy
from decimal import Decimal

MODE='KITE_ADJUSTED_CLOSE_RESEARCH_V1'
FLAGS=['KITE_ADJUSTED_FEATURES_RAW_NSE_EXECUTION_EXPLORATORY',
       'PROVIDER_RETROSPECTIVE_ADJUSTMENT_NOT_POINT_IN_TIME_CERTIFIED',
       'DAILY_INTRADAY_RANGE_FLAGS_RETAINED_NO_INTRADAY_MIXING',
       'CROSS_PROVIDER_IDENTITY_AND_ADJUSTMENT_REVIEW',
       'INTERSECTION_ONLY_NO_FILL_OR_SOURCE_SUBSTITUTION']

def join_packet(packet,research_rows,source_tasks):
    """Keep raw execution rows byte-value equivalent, attaching research provenance.

    Missing rows, research window changes and original episode boundaries reset
    indicators. Raw rows absent from the join are not synthetic execution days.
    Even short windows remain published; strategy warm-up is a runtime concern.
    """
    packet=deepcopy(packet);research={};last=None
    for r in research_rows:
        day=r['timestamp'][:10]
        if last is not None and day<=last:raise ValueError('Unique ordered daily research dates required')
        last=day
        value=Decimal(r['close'])
        if not value.is_finite() or value<=0 or not r['window_id']:raise ValueError('Invalid daily research row')
        key=str(r['source_task_id']);source=source_tasks.get(key)
        if source is None or source['interval']!='day':raise ValueError('Unknown daily source task')
        research[day]=(r,source['sha'])
    research_order={day:i for i,day in enumerate(research)}
    output=[];excluded=[];used=set();new_boundaries=[];raw_count=0
    for ep in packet.get('episodes',[]):
        group=[];prior=None;last_window=None
        def flush():
            if not group:return
            start,end=group[0]['session'],group[-1]['session'];days={r['session'] for r in group}
            output.append(dict(episode_id=ep['episode_id']+'__KITE_'+start.replace('-','')+'_'+end.replace('-',''),
                window=[start,end],feature_price_mode=MODE,rows=list(group),
                events=[deepcopy(e) for e in ep['events'] if e['effective_on'] in days],
                low_variants={k:{d:v for d,v in vs.items() if d in days} for k,vs in ep['low_variants'].items()}))
            group.clear()
        for raw in ep['rows']:
            raw_count+=1;day=raw['session'];hit=research.get(day)
            if hit is None:
                flush();prior=None;last_window=None;excluded.append(day)
                new_boundaries.append(dict(session=day,effective_observed_session=day,reason='MISSING_PUBLISHED_DAILY_RESEARCH_ROW'))
                continue
            r,source_sha=hit
            # A skipped research observation is itself a discontinuity even if
            # raw NSE episodes silently omit that observed Kite session.
            if group and (r['window_id']!=last_window or research_order[day]!=prior+1):
                flush();new_boundaries.append(dict(session=day,effective_observed_session=day,reason='RESEARCH_WINDOW_OR_SOURCE_INTERSECTION_BOUNDARY'))
            row=deepcopy(raw);row['research_price']=dict(session=day,close=r['close'],source_task_id=str(r['source_task_id']),source_row_number=int(r['source_row_number']),source_sha256=source_sha,window_id=r['window_id'])
            group.append(row);used.add(day);prior=research_order[day];last_window=r['window_id']
        flush()
    packet['episodes']=output
    packet['flags']=sorted(set(packet.get('flags',[])+FLAGS))
    packet['barriers']=packet.get('barriers',[])+new_boundaries
    packet['retained_rows']=sum(len(e['rows']) for e in output)
    packet['daily_research_join']=dict(mode=MODE,raw_execution_rows=raw_count,research_rows=len(research),matched_rows=len(used),raw_rows_without_research=len(excluded),research_rows_without_execution=len(research)-len(used),windows=len(output),short_windows_under_52=sum(len(e['rows'])<52 for e in output),strict_historical_certification=False)
    if not output and packet.get('status')=='RESEARCH':packet['status']='NO_DAILY_EXECUTION_INTERSECTION'
    return packet
