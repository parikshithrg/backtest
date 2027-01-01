#!/usr/bin/env python3
"""Price-only descriptive exploration of all stored RELIANCE daily closes."""
from pathlib import Path
from datetime import date
from statistics import mean,median
from collections import Counter,defaultdict
import csv,json,gzip,math,hashlib
R=Path(__file__).resolve().parents[1];OUT=R/'outputs/reliance-price-patterns-v1'
PACKET=R/'data/daily_delivery/versions/6b550b9d563e683e4e3d94f75cf9b6c1b22a664a646675e1a7a9d2e72e0f3b40/packets/RELIANCE.json.gz';CSV=R/'data/processed/RELIANCE/daily_prices_nse.csv'
BONUS={'2009-11-26':2,'2017-09-07':2,'2024-10-28':2}
BREAKS={'1997-11-05':'UNCERTAIN_1997_BONUS_PRICE_DISCONTINUITY','2000-01-03':'SOURCE_HANDOFF_PRE2000_CSV_TO_CURRENT_PACKET','2006-01-18':'DEMERGER','2020-05-13':'RIGHTS','2023-07-20':'DEMERGER'}
CONDITIONS=['DAILY_FALL_3','DAILY_FALL_5','DAILY_RISE_3','DAILY_RISE_5','FIVE_SESSION_FALL_10','FIVE_SESSION_RISE_10','THREE_DOWN_CLOSES','THREE_UP_CLOSES']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(n,rows):
 with (OUT/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else []);w.writeheader();w.writerows(rows)
def save(n,x):(OUT/n).write_text(json.dumps(x,indent=2)+'\n')
def era(day):return 'PRE2010' if day<'2010-01-01' else '2010_2019' if day<'2020-01-01' else '2020_ONWARD'
def make_segments(rows):
 groups=[];units=1;current=[]
 for row in rows:
  if row['session'] in BREAKS and current:groups.append(current);current=[];units=1
  units*=BONUS.get(row['session'],1);r=dict(row,unit_equivalent_close=row['close']*units)
  if current:
   r['daily_return_pct']=(r['unit_equivalent_close']/current[-1]['unit_equivalent_close']-1)*100
   prev=current[-1];up=prev.get('up_run',0)+1 if r['daily_return_pct']>0 else 0;down=prev.get('down_run',0)+1 if r['daily_return_pct']<0 else 0
  else:r['daily_return_pct']=None;up=down=0
  r.update(up_run=up,down_run=down,segment_id=len(groups)+1,segment_index=len(current),unit_event_multiplier=BONUS.get(row['session'],1));current.append(r)
 if current:groups.append(current)
 return groups

def matches(seg,i,name):
 required=5 if name.startswith('FIVE_') else 3 if name.startswith('THREE_') else 1
 if i<required:return False
 if name.startswith('DAILY_'):
  r=seg[i]['daily_return_pct']
  return r<=-3 if name=='DAILY_FALL_3' else r<=-5 if name=='DAILY_FALL_5' else r>=3 if name=='DAILY_RISE_3' else r>=5
 if name.startswith('FIVE_'):
  five=(seg[i]['unit_equivalent_close']/seg[i-5]['unit_equivalent_close']-1)*100
  return five<=-10 if name=='FIVE_SESSION_FALL_10' else five>=10
 return seg[i]['down_run']==3 if name=='THREE_DOWN_CLOSES' else seg[i]['up_run']==3

def study(segments,basis):
 baseline=[];events=[];summary=[]
 for h in [1,5,20,60]:
  eligible=[]
  for si,seg in enumerate(segments,1):
   for i in range(1,len(seg)-h):
    v=(seg[i+h]['unit_equivalent_close']/seg[i]['unit_equivalent_close']-1)*100
    eligible.append(dict(segment=si,index=i,session=seg[i]['session'],end=seg[i+h]['session'],horizon=h,ret=v,period=era(seg[i]['session']),endperiod=era(seg[i+h]['session'])))
  for period in ['FULL','PRE2010','2010_2019','2020_ONWARD']:
   base=[e for e in eligible if period=='FULL' or e['period']==e['endperiod']==period];bvals=[e['ret'] for e in base];baseline.append(dict(basis=basis,period=period,horizon=h,n=len(base),mean_return=mean(bvals),median_return=median(bvals),positive_pct=sum(v>0 for v in bvals)/len(bvals)*100))
   for name in CONDITIONS:
    selected=[e for e in base if matches(segments[e['segment']-1],e['index'],name)]
    for sampling in ['ALL','NONOVERLAPPING']:
     rr=[];last={}
     for e in selected:
      if sampling=='NONOVERLAPPING' and e['index']<last.get(e['segment'],-1):continue
      rr.append(e);last[e['segment']]=e['index']+h
     vals=[e['ret'] for e in rr]
     summary.append(dict(basis=basis,condition=name,period=period,horizon=h,sampling=sampling,n=len(rr),mean_return=mean(vals) if vals else '',median_return=median(vals) if vals else '',positive_pct=sum(v>0 for v in vals)/len(vals)*100 if vals else '',mean_vs_unconditional=mean(vals)-mean(bvals) if vals else '',unconditional_mean=mean(bvals),unconditional_positive_pct=sum(v>0 for v in bvals)/len(bvals)*100,worst_return=min(vals) if vals else '',best_return=max(vals) if vals else '',small_sample=len(rr)<30))
     if period=='FULL' and basis=='PRIMARY':
      for e in rr:
       seg=segments[e['segment']-1];p=seg[e['index']]['unit_equivalent_close'];path=[x['unit_equivalent_close'] for x in seg[e['index']+1:e['index']+h+1]]
       events.append(dict(condition=name,horizon=h,sampling=sampling,session=e['session'],outcome_session=e['end'],segment=e['segment'],forward_return_pct=e['ret'],largest_future_close_fall_pct=(min([p]+path)/p-1)*100,largest_future_close_rise_pct=(max([p]+path)/p-1)*100))
 return summary,baseline,events

def drawdowns(segments):
 records=[]
 for s in segments:
  peak=0;trough=None
  def record(recovery):
   records.append(dict(segment=s[0]['segment_id'],peak_date=s[peak]['session'],trough_date=s[trough]['session'],peak_to_trough_pct=(s[trough]['unit_equivalent_close']/s[peak]['unit_equivalent_close']-1)*100,observed_sessions_to_trough=trough-peak,recovery_date=s[recovery]['session'] if recovery is not None else '',observed_sessions_trough_to_recovery=recovery-trough if recovery is not None else '',observed_sessions_peak_to_recovery=recovery-peak if recovery is not None else '',recovery_state='RECOVERED_WITHIN_SEGMENT' if recovery is not None else 'UNRECOVERED_AT_SEGMENT_END',segment_end=s[-1]['session'],elapsed_calendar_days_peak_to_trough=(date.fromisoformat(s[trough]['session'])-date.fromisoformat(s[peak]['session'])).days))
  for i in range(1,len(s)):
   if s[i]['unit_equivalent_close']>=s[peak]['unit_equivalent_close']:
    if trough is not None:record(i)
    peak=i;trough=None
   elif trough is None or s[i]['unit_equivalent_close']<s[trough]['unit_equivalent_close']:trough=i
  if trough is not None:record(None)
 return sorted(records,key=lambda r:r['peak_to_trough_pct'])

def main():
 for p,h in json.loads((OUT/'preservation_pins.json').read_text()).items():assert sha(p)==h
 old=list(csv.DictReader(CSV.open()));oldmap={r['session_date']:r for r in old};packet=json.loads(gzip.decompress(PACKET.read_bytes()));fresh={r['session']:r for ep in packet['episodes'] for r in ep['rows']};rows=[];overlap=[]
 for day in sorted(set(oldmap)|set(fresh)):
  if day<'2000-01-01':r=oldmap[day];cl=float(r['close']);src='ORIGINAL_NSE_CSV_PRE2000'
  elif day in fresh:cl=float(fresh[day]['native_values']['close']);src='CURRENT_NSE_PACKET_NATIVE_CLOSE'
  else:raise ValueError('Unexpected missing current post2000row '+day)
  assert math.isfinite(cl) and cl>0
  rows.append(dict(session=day,close=cl,source=src))
  if day in fresh and day in oldmap and float(oldmap[day]['close'])!=cl:overlap.append(dict(session=day,primary_close=cl,legacy_close=float(oldmap[day]['close']),difference_pct=(cl/float(oldmap[day]['close'])-1)*100))
 assert len(rows)==len({r['session'] for r in rows});segments=make_segments(rows);alternate=make_segments([dict(r,close=float(oldmap[r['session']]['close']) if r['session'] in oldmap else r['close']) for r in rows]);summary,base,events=study(segments,'PRIMARY');a,b,_=study(alternate,'LEGACY_OVERLAP_SENSITIVITY');summary+=a;base+=b
 pricepath=[r for s in segments for r in s];daily=sorted([r for r in pricepath if r['daily_return_pct'] is not None],key=lambda r:r['daily_return_pct']);dd=drawdowns(segments);segrows=[dict(segment=s[0]['segment_id'],start=s[0]['session'],end=s[-1]['session'],rows=len(s),start_reason=BREAKS.get(s[0]['session'],'FIRST_OBSERVED_NSE_ROW')) for s in segments]
 write('price_path.csv',pricepath);write('source_differences.csv',overlap);write('segments.csv',segrows);write('conditional_results.csv',summary);write('unconditional_baselines.csv',base);write('event_outcomes.csv',events);write('drawdown_cycles.csv',dd);write('largest_daily_falls.csv',daily[:20]);write('largest_daily_rises.csv',list(reversed(daily[-20:])))
 save('summary.json',dict(symbol='RELIANCE',start=rows[0]['session'],end=rows[-1]['session'],rows=len(rows),segments=len(segments),comparable_daily_returns=len(daily),overlapping_source_close_differences=len(overlap),minimum_daily_return=daily[0],maximum_daily_return=daily[-1],largest_segment_drawdown=dd[0],bonus_dates=BONUS,excluded_boundary_dates=BREAKS,indicators_used=[],strategy_run=False,trading_costs_included=False,source_flags=packet['flags']))
 for p,h in json.loads((OUT/'preservation_pins.json').read_text()).items():assert sha(p)==h
 print(json.dumps(json.loads((OUT/'summary.json').read_text()),indent=2))
if __name__=='__main__':main()
