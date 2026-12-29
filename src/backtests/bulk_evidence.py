"""Intersect audited observations with dated evidence without execution admission."""
from bisect import bisect_right
from datetime import date
from .data_store import digest,encoded


def valid_day(value):
 if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value:raise ValueError('Noncanonical evidence date')
 return value


def capability_windows(observed_dates,baseline_windows,identity_segments,*,excluded_dates=(),unit_event_dates=(),barrier_dates=()):
 """Observed native-label segments; no gap filling or adjusted-return assertion.

 Identity segments must already be independently checked label-level segments.
 Every source-data, economic-continuity and event-coverage limit remains separate.
 """
 days=sorted(set(valid_day(d) for d in observed_dates));excluded=set(map(valid_day,excluded_dates));events=sorted(set(map(valid_day,unit_event_dates)));barriers=sorted(set(map(valid_day,barrier_dates)))
 bases=sorted(baseline_windows,key=lambda x:x['observed_from']);segments=sorted(identity_segments,key=lambda x:x['observed_from'])
 for ranges in (bases,segments):
  previous=None
  for r in ranges:
   left=valid_day(r['observed_from']);right=valid_day(r['observed_to'])
   if left>right or (previous is not None and left<=previous):raise ValueError('Overlapping or reversed candidate intervals')
   previous=right
 out=[];current=None;bi=si=0
 for day in days:
  while bi<len(bases) and bases[bi]['observed_to']<day:bi+=1
  while si<len(segments) and segments[si]['observed_to']<day:si+=1
  base=bi<len(bases) and bases[bi]['observed_from']<=day<=bases[bi]['observed_to']
  seg=segments[si] if si<len(segments) and segments[si]['observed_from']<=day<=segments[si]['observed_to'] else None
  eligible=base and seg is not None and seg.get('native_label_verified') is True and day not in excluded
  if not eligible:
   current=None;continue
  key=(bi,si,bisect_right(events,day),bisect_right(barriers,day))
  if current is None or current['_key']!=key:
   current=dict(_key=key,observed_from=day,observed_to=day,observations=1,raw_symbol=seg.get('raw_symbol'),raw_isin=seg.get('raw_isin'),trading_series=seg.get('trading_series'),price_basis=seg.get('price_basis'),capability='source_checked_native_labelled_price_observations',economic_continuity_certified=False,calendar_complete_certified=False,corporate_action_completeness_certified=False,adjusted_return_capability=False,backtesting_admitted=False);out.append(current)
  else:current['observed_to']=day;current['observations']+=1
 for window in out:window.pop('_key')
 return out


def evidence_dependency_key(baseline_result,identity,calendar,actions,code_hash):
 """Unrelated stocks and a new capture timestamp do not invalidate this result."""
 return digest(encoded(dict(baseline_result=baseline_result,identity=identity,calendar=calendar,actions=actions,code_hash=code_hash)))


def combine_stock_evidence(symbol,baseline,identity,calendar,actions,observed_dates):
 if any(x.get('symbol',symbol)!=symbol for x in (baseline,identity,calendar,actions)):raise ValueError('Evidence symbol mismatch')
 segments=identity['normalized_segments'];events=actions.get('unit_event_dates',[])
 windows=capability_windows(observed_dates,baseline['candidate_observed_windows'],segments,excluded_dates=calendar.get('excluded_observed_dates',[]),unit_event_dates=events,barrier_dates=calendar.get('barrier_dates',[]))
 return dict(schema='stock-bulk-evidence-capabilities-v1',symbol=symbol,observed_from=baseline['observed_from'],observed_to=baseline['observed_to'],ordinary_price_records=baseline['source_versions'],baseline_state=baseline['audit_state'],state='BLOCKED' if baseline['audit_state']=='BLOCKED' else 'REVIEW',native_labelled_observations=sum(w['observations'] for w in windows),native_labelled_windows=windows,known_events=len(actions.get('known_event_dates',[])),known_unit_event_dates=events,missing_reference_dates=calendar.get('missing_reference_dates',[]),native_identity_check=identity.get('native_identity_check','REVIEW'),economic_continuity_check='REVIEW',corporate_action_completeness_check='REVIEW',exhaustive_calendar_check='REVIEW',verified_study_windows=[],backtesting_admitted=False,limitations=['Native quoted identity labels do not prove historical economic continuity or adjustment factors.','Source-observed reference dates are not an exhaustive trading calendar.','API rows and existing event evidence do not certify complete corporate-action coverage.','These windows expose auditable raw observations; no strategies, prices or execution admissions are generated.'])
