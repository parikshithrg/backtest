"""Observation coverage diagnostics, not a certified exchange calendar."""
from bisect import bisect_left,bisect_right
from collections import defaultdict
from decimal import Decimal
import json


def coverage_row(symbol,dates,reference_dates,listing_date=None):
    dates=sorted(set(dates));reference=sorted(set(reference_dates));observed=set(dates)
    if not dates:
        return dict(symbol=symbol,observations=0,first=None,last=None,missing_within_observed_span=0,
                    missing_intervals=[],unpriced=True,coverage_certified=False)
    expected=reference[bisect_left(reference,dates[0]):bisect_right(reference,dates[-1])]
    intervals=[];active=None
    for session in expected:
        if session in observed:active=None;continue
        if active is None:
            active=dict(start=session,end=session,reference_sessions=1);intervals.append(active)
        else:active['end']=session;active['reference_sessions']+=1
    before_first=[]
    if listing_date and reference:
        start=max(listing_date,reference[0])
        before_first=reference[bisect_left(reference,start):bisect_left(reference,dates[0])]
    return dict(symbol=symbol,observations=len(dates),first=dates[0],last=dates[-1],unpriced=False,
                missing_within_observed_span=sum(r['reference_sessions'] for r in intervals),missing_intervals=intervals,
                reference_sessions_after_master_listing_before_first=len(before_first),
                observations_before_current_master_listing=sum(d<listing_date for d in dates) if listing_date else None,
                coverage_certified=False,
                classification='No collected stock observation on dates observed elsewhere in NSE sources; reason unclassified.')


def audit(connection,summary):
    dates=defaultdict(list)
    for sid,session in connection.execute("SELECT DISTINCT series_id,session FROM observations WHERE series_id LIKE 'NSE:%' ORDER BY series_id,session"):
        dates[sid].append(session)
    reference=sorted({d for values in dates.values() for d in values})
    current=[r for r in summary['series'] if r.get('asset_class')=='equity' and r.get('current_constituent',True)]
    rows=[coverage_row(r['symbol'],dates[r['series_id']],reference,r.get('listing_date')) for r in current]
    segments=[]
    for sid,raw,status,n,first,last in connection.execute('''SELECT series_id,json_extract(payload,'$.raw_symbol'),
       json_extract(payload,'$.identity_status'),COUNT(DISTINCT session),MIN(session),MAX(session)
       FROM observations WHERE series_id LIKE 'NSE:%' GROUP BY series_id,2,3'''):
        segments.append(dict(series_id=sid,raw_symbol=raw,identity_status=status,observations=n,first=first,last=last))
    conflicts=[]
    for sid,session,values in connection.execute('''SELECT series_id,session,GROUP_CONCAT(DISTINCT value)
       FROM observations GROUP BY series_id,session HAVING COUNT(DISTINCT value)>1'''):
        unique={Decimal(v) for v in values.split(',')}
        if len(unique)>1:conflicts.append(dict(series_id=sid,session=session,source_values=sorted(map(str,unique))))
    return dict(scope='Collection coverage only; not trading-session certification or corporate-identity admission',
                reference_basis='Union of dates observed in collected NSE security quotes',reference_sessions=len(reference),
                reference_first=reference[0] if reference else None,reference_last=reference[-1] if reference else None,
                instruments_audited=len(rows),unpriced=[r['symbol'] for r in rows if r['unpriced']],
                instruments_with_internal_observation_gaps=sum(r['missing_within_observed_span']>0 for r in rows),
                total_internal_observation_gaps=sum(r['missing_within_observed_span'] for r in rows),
                coverage=rows,identity_segments=segments,same_date_value_disagreements=conflicts)
