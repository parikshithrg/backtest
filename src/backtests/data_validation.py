"""Provider-independent daily-bar validation. Warnings are never corrections."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class MarketBar:
    session: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int
    previous_close: Decimal | None
    symbol: str
    series: str
    source_sha256: str
    data_origin: str = 'historical'


def decimal(value):
    if isinstance(value,bool):raise ValueError('boolean price/quantity')
    try:result=Decimal(str(value))
    except InvalidOperation as error:raise ValueError('invalid numeric value') from error
    if not result.is_finite():raise ValueError('nonfinite numeric value')
    return result


def normalise(row,instrument,start,end,completed_through):
    day=date.fromisoformat(row['session'])
    if not start<=day<=end:raise ValueError('bar outside requested window')
    if day>completed_through:raise ValueError('bar beyond completed-session cutoff')
    if row['symbol']!=instrument['symbol'] or row['series']!=instrument['series']:
        raise ValueError('bar instrument/series mismatch')
    prices={name:decimal(row[name]) for name in ('open','high','low','close')}
    if min(prices.values())<=0 or not prices['low']<=min(prices['open'],prices['close'])<=max(prices['open'],prices['close'])<=prices['high']:
        raise ValueError('invalid positive OHLC range')
    volume=decimal(row['volume'])
    if volume<0 or volume!=volume.to_integral_value():raise ValueError('volume must be whole and nonnegative')
    previous=row.get('previous_close')
    previous=None if previous in (None,'','-') else decimal(previous)
    if previous is not None and previous<=0:raise ValueError('invalid previous close')
    return dict(session=day.isoformat(),symbol=instrument['symbol'],series=instrument['series'],
        **{name:str(value) for name,value in prices.items()},volume=int(volume),
        previous_close=str(previous) if previous is not None else None,source_sha256=row['source_sha256'])


def validate(rows,instrument,start,end,completed_through,calendar,known_issues=()):
    errors=[];warnings=[];by_day={};duplicates=[];quarantined=[]
    for index,row in enumerate(rows):
        try:r=normalise(row,instrument,start,end,completed_through)
        except (ValueError,KeyError,TypeError) as error:
            errors.append(dict(code='INVALID_BAR',row=index,detail=str(error)))
            quarantined.append(dict(index=index,row=row));continue
        prior=by_day.get(r['session'])
        if prior:
            same=all(prior[k]==r[k] for k in r if k!='source_sha256')
            duplicates.append(dict(session=r['session'],identical=same))
            if not same:errors.append(dict(code='CONFLICTING_DUPLICATE',session=r['session']))
        else:by_day[r['session']]=r
    bars=[by_day[k] for k in sorted(by_day)]
    if not bars:errors.append(dict(code='NO_BARS'))
    observed=set(by_day)
    expected={d for d in calendar.get('sessions',[]) if start<=date.fromisoformat(d)<=end}
    missing=sorted(expected-observed)
    extra=sorted(observed-expected) if expected else []
    if missing:warnings.append(dict(code='MISSING_REFERENCE_SESSIONS',sessions=missing))
    if extra:warnings.append(dict(code='EXTRA_SESSIONS_REQUIRE_REVIEW',sessions=extra))
    if calendar.get('basis')!='verified_exchange_calendar':
        warnings.append(dict(code='CALENDAR_NOT_AUTHORITATIVELY_VERIFIED'))
    for i,r in enumerate(bars):
        if r['volume']==0:warnings.append(dict(code='ZERO_VOLUME',session=r['session']))
        if r['previous_close'] is None:warnings.append(dict(code='PREVIOUS_CLOSE_MISSING',session=r['session']))
        if i:
            prior=Decimal(bars[i-1]['close'])
            if r['previous_close'] is not None and Decimal(r['previous_close'])!=prior:
                warnings.append(dict(code='PREVIOUS_CLOSE_DISCONTINUITY',session=r['session']))
            if abs(Decimal(r['open'])/prior-1)>Decimal('.30'):
                warnings.append(dict(code='LARGE_OVERNIGHT_MOVE_REVIEW_ACTIONS',session=r['session']))
    conflicts=[]
    for issue in known_issues:
        if (issue['symbol']==instrument['symbol'] and issue.get('exchange','NSE')==instrument['exchange']
                and start<=date.fromisoformat(issue['session'])<=end):
            conflicts.append(issue)
            warnings.append(dict(code='KNOWN_SOURCE_CONFLICT',session=issue['session'],fields=issue['fields']))
    report=dict(schema='daily-data-validation-v1',status='REJECTED' if errors else 'VALIDATED_WITH_REVIEW' if warnings else 'VALIDATED',
        errors=errors,warnings=warnings,rows_received=len(rows),rows_stored=len(bars),duplicates=duplicates,
        quarantined_rows=quarantined,first_session=bars[0]['session'] if bars else None,
        last_session=bars[-1]['session'] if bars else None,missing_reference_sessions=missing,
        extra_sessions=extra,known_conflicts=conflicts,
        capabilities=dict(daily_ohlcv=bool(bars) and not errors,unadjusted_prices=True,
            verified_calendar=calendar.get('basis')=='verified_exchange_calendar' and not missing and not extra and bool(expected),
            corporate_action_replay_ready=False,historical_execution_enabled=False))
    return bars,report


def as_market_bar(row):
    return MarketBar(row['session'],*(Decimal(row[k]) for k in ('open','high','low','close')),
        row['volume'],Decimal(row['previous_close']) if row['previous_close'] is not None else None,
        row['symbol'],row['series'],row['source_sha256'])
