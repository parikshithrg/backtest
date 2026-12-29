"""Scoped raw descriptive capabilities; never an economic/execution clearance."""
from bisect import bisect_left,bisect_right
from collections import defaultdict
from datetime import date
from .data_store import digest,encoded


def valid_day(value):
 if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value:raise ValueError('Noncanonical date')
 return value


def study_windows(symbol,rows,baseline,calendar,actions):
 """Partition actual source rows by frozen structural ranges and dated barriers.

 Blank native labels remain visible with REVIEW identity; all windows describe
 raw observations only. A known event on the first row prevents a prior-day
 return from being smuggled across that event. It does not clear missing events.
 """
 if any(p.get('symbol',symbol)!=symbol for p in (baseline,calendar,actions)):raise ValueError('Stock mismatch')
 bases=baseline['candidate_observed_windows'];prev=None
 for b in bases:
  left,right=valid_day(b['observed_from']),valid_day(b['observed_to'])
  if left>right or prev is not None and left<=prev:raise ValueError('Overlapping/reversed structural windows')
  prev=right
 grouped=defaultdict(list)
 for r in rows:grouped[valid_day(r['session'])].append(r)
 barriers=[]
 def barrier(day,kind,identifier,**extra):
  barriers.append(dict(date=valid_day(day),kind=kind,barrier_id=identifier,**extra))
 for e in actions.get('events',[]):barrier(e['ex_date'],'PUBLISHED_ACTION_EX_DATE',e['event_id'],kinds=e['kinds'])
 for d in calendar.get('unresolved_calendar_dates',[]):barrier(d,'UNRESOLVED_CALENDAR','calendar:'+d)
 for d in calendar.get('missing_reference_dates',[]):barrier(d,'MISSING_OBSERVED_REFERENCE','reference:'+symbol+':'+d)
 for d in calendar.get('calendar_conflict_dates',[]):barrier(d,'CALENDAR_CONFLICT','calendar-conflict:'+d)
 for n,b in enumerate(bases):
  barrier(b['observed_from'],'STRUCTURAL_RANGE_START','structure:'+symbol+':'+str(n))
 dates=sorted({x['date'] for x in barriers});bydate=defaultdict(list)
 for b in barriers:bydate[b['date']].append(b)
 excluded=set(calendar.get('excluded_observed_dates',[]))|set(calendar.get('calendar_conflict_dates',[]))
 windows=[];current=None;bi=0;selected=0;bad_source_days=[]
 for day,versions in sorted(grouped.items()):
  while bi<len(bases) and bases[bi]['observed_to']<day:bi+=1
  eligible=bi<len(bases) and bases[bi]['observed_from']<=day<=bases[bi]['observed_to'] and day not in excluded
  if not eligible:current=None;continue
  # Source-version equivalence was checked in the baseline. Preserve selection
  # only if actual raw label/series/basis also agrees across equivalent versions.
  labels={(r.get('raw_symbol') or '',r.get('raw_isin') or '',r.get('trading_series') or '',r.get('price_basis') or '') for r in versions}
  if len(labels)!=1:bad_source_days.append(day);current=None;continue
  label=next(iter(labels));bucket=bisect_right(dates,day);key=(bi,label,bucket)
  if current is None or current['_key']!=key:
   current=dict(_key=key,symbol=symbol,observed_from=day,observed_to=day,observations=0,raw_symbol=label[0],raw_isin=label[1],trading_series=label[2],price_basis=label[3],barrier_before=bydate[dates[bucket-1]] if bucket else [],barrier_after=bydate[dates[bucket]] if bucket<len(dates) else [],known_events_at_start=[x for x in bydate.get(day,[]) if x['kind']=='PUBLISHED_ACTION_EX_DATE'],capabilities=dict(raw_observation_description='PASS' if baseline['checks']['source_versions_and_conflicts']=='PASS' else 'REVIEW',native_label='PASS' if label[0] and label[1] and label[2] else 'REVIEW',observed_reference_coverage='REVIEW',exhaustive_exchange_calendar='REVIEW',historical_economic_identity='REVIEW',corporate_action_completeness='REVIEW',adjusted_returns='REVIEW',execution_accounting='REVIEW'),return_observation_pairs=0,backtesting_admitted=False,price_factors_applied=False);windows.append(current)
  current['observed_to']=day;current['observations']+=1;selected+=1
 missing=sorted(set(calendar.get('missing_reference_dates',[])))
 for w in windows:
  w.pop('_key');w['return_observation_pairs']=max(w['observations']-1,0)
  lo=bisect_left(missing,w['observed_from']);hi=bisect_right(missing,w['observed_to'])
  w['capabilities']['observed_reference_coverage']='REVIEW' if hi>lo else 'PASS'
  w['missing_reference_dates_within']=missing[lo:hi]
  w['window_id']=digest(encoded({k:w[k] for k in ('symbol','observed_from','observed_to','raw_symbol','raw_isin','trading_series','price_basis')}))
  w['study_profiles']={'raw_observation_description':w['capabilities']['raw_observation_description'],'economic_return_study':'REVIEW','total_return_study':'REVIEW','execution_simulation':'REVIEW'}
 return dict(schema='scoped-study-windows-v1',symbol=symbol,state='REVIEW',windows=windows,barriers=sorted(barriers,key=lambda x:(x['date'],x['barrier_id'])),source_sessions=len(grouped),structurally_selected_rows=selected,blank_native_label_rows=sum(w['observations'] for w in windows if not w['raw_isin']),native_label_rows=sum(w['observations'] for w in windows if w['raw_isin']),inconsistent_label_source_days=bad_source_days,known_events=len(actions.get('events',[])),backtesting_admitted=False,verified_economic_study_windows=[],limitations=['PASS raw descriptions cover source integrity and structural observations only, never profits or tradeable continuity.','Event barriers use captured retrospective ex-dates; no pre-event knowledge or complete action coverage is inferred.','Missing-reference and calendar exceptions are dated, while exhaustive calendar and economic identity remain uncertified.','Raw descriptive windows do not join observations across barriers; their first row has no admitted prior-window return.','Current constituent universe has survivorship and historical membership limits.','Later matched-boundary, special reconstruction and compound overlays are not consumed by this base partition.'])
