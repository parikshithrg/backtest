#!/usr/bin/env python3
"""Fixed raw-OHLC event scan, retaining continuation/reversal and null outcomes."""
from pathlib import Path
from collections import defaultdict
from statistics import mean,median
import csv,json,gzip,math,hashlib
R=Path(__file__).resolve().parents[1];O=R/'outputs/reliance-price-patterns-v2';V1=R/'outputs/reliance-price-patterns-v1';BONUS={'2009-11-26':2,'2017-09-07':2,'2024-10-28':2};LOW_CONFLICT='2017-07-10'
NAMES=json.loads((O/'analysis_plan.json').read_text())['conditions'];LOOKBACK={n:1 if n.startswith('GAP_') else 0 if 'BODY' in n else 21 if n.startswith('FRESH_') else 20 if n.startswith('FAILED_') else 5 if n.startswith('FIRST_') else 2 for n in NAMES}
def read(p):return list(csv.DictReader(Path(p).open()))
def write(n,rows):
 with (O/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else []);w.writeheader();w.writerows(rows)
def save(n,x):(O/n).write_text(json.dumps(x,indent=2)+'\n')
def era(day):return 'PRE2010' if day<'2010-01-01' else '2010_2019' if day<'2020-01-01' else '2020_ONWARD'
def pins():
 for p,h in json.loads((O/'preservation_pins.json').read_text()).items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h

def build(basis):
 path=read(V1/'price_path.csv');old={x['session_date']:x for x in read(R/'data/processed/RELIANCE/daily_prices_nse.csv')};packetfile=next(p for p in json.loads((O/'preservation_pins.json').read_text()) if p.endswith('.json.gz'));pkt=json.loads(gzip.decompress(Path(packetfile).read_bytes()));fresh={x['session']:x['native_values'] for ep in pkt['episodes'] for x in ep['rows']};groups=defaultdict(list);factor=1;last=None
 for p in path:
  day=p['session'];sid=int(p['segment_id'])
  if sid!=last:factor=1;last=sid
  factor*=BONUS.get(day,1);native=old[day] if (day<'2000-01-01' or basis!='PRIMARY') and day in old else fresh[day];v={k:float(native[k])*factor for k in ['open','high','low','close']};assert all(math.isfinite(x) and x>0 for x in v.values());ss=groups[sid];row=dict(session=day,segment=sid,index=len(ss),**v,ohlc_valid=v['low']<=min(v['open'],v['close'])<=max(v['open'],v['close'])<=v['high'],low_reliable=day!=LOW_CONFLICT)
  prior=ss[-1] if ss else None;row['up_run']=prior['up_run']+1 if prior and v['close']>prior['close'] else 0;row['down_run']=prior['down_run']+1 if prior and v['close']<prior['close'] else 0;ss.append(row)
 return dict(groups)

def event(ss,i,n):
 if i<LOOKBACK[n]:return None
 r=ss[i];p=ss[i-1] if i else None
 if n.startswith('GAP_'):
  gap=r['open']/p['close']-1;up=gap>=.02;down=gap<=-.02
  if n=='GAP_UP_2':return up
  if n=='GAP_DOWN_2':return down
  if n=='GAP_UP_2_FADED':return up and r['close']<r['open']
  return down and r['close']>r['open']
 if 'BODY' in n:
  if not r['ohlc_valid'] or not r['low_reliable'] or r['high']==r['low']:return None
  body=r['close']/r['open']-1;location=(r['close']-r['low'])/(r['high']-r['low'])
  return body>=.02 and location>=.75 if n=='UP_BODY_2_UPPER_QUARTER' else body<=-.02 and location<=.25
 if n.startswith('FRESH_'):
  prior=[x['close'] for x in ss[i-20:i]];older=[x['close'] for x in ss[i-21:i-1]]
  return r['close']>max(prior) and p['close']<=max(older) if n=='FRESH_20_CLOSE_HIGH' else r['close']<min(prior) and p['close']>=min(older)
 if n.startswith('FAILED_'):
  period=ss[i-20:i+1]
  if any(not x['ohlc_valid'] for x in period):return None
  if n=='FAILED_20_LOW' and any(not x['low_reliable'] for x in period):return None
  if n=='FAILED_20_HIGH':
   level=max(x['high'] for x in period[:-1]);return r['open']<=level<r['high'] and r['close']<level
  level=min(x['low'] for x in period[:-1]);return r['open']>=level>r['low'] and r['close']>level
 if n.startswith('FIRST_'):return r['down_run']==5 if n=='FIRST_5_DOWN' else r['up_run']==5
 if any(not x['ohlc_valid'] or not x['low_reliable'] for x in [r,p]):return None
 inside=r['high']<p['high'] and r['low']>p['low'];direction=p['close']-ss[i-2]['close']
 return inside and direction>0 if n=='INSIDE_AFTER_UP' else inside and direction<0

def stats(vals):return dict(n=len(vals),mean_return=mean(vals) if vals else '',median_return=median(vals) if vals else '',positive_pct=sum(v>0 for v in vals)/len(vals)*100 if vals else '',negative_pct=sum(v<0 for v in vals)/len(vals)*100 if vals else '',worst_return=min(vals) if vals else '',best_return=max(vals) if vals else '',small_sample=len(vals)<30)

def main():
 pins();summary=[];events=[];gaprows=[];basispaths=[]
 for basis in ['PRIMARY','LEGACY_OVERLAP_SENSITIVITY']:
  groups=build(basis);prepared={}
  for sid,ss in groups.items():
   for i,r in enumerate(ss):
    prepared[sid,i]={n:event(ss,i,n) for n in NAMES}
    if basis=='PRIMARY':basispaths.append(r)
  for name in ['GAP_UP_2','GAP_DOWN_2']:
   for period in ['FULL','PRE2010','2010_2019','2020_ONWARD']:
    selected=[(ss,i) for sid,ss in groups.items() for i in range(1,len(ss)) if prepared[sid,i][name] and (period=='FULL' or era(ss[i]['session'])==period)];vals=[100*(ss[i]['close']/ss[i]['open']-1) for ss,i in selected];base=[100*(r['close']/r['open']-1) for ss in groups.values() for i,r in enumerate(ss) if i>=1 and (period=='FULL' or era(r['session'])==period)]
    fill=sum(ss[i]['close']<=ss[i-1]['close'] if name=='GAP_UP_2' else ss[i]['close']>=ss[i-1]['close'] for ss,i in selected);reverse=sum(v<0 if name=='GAP_UP_2' else v>0 for v in vals)
    gaprows.append(dict(basis=basis,condition=name,period=period,**stats(vals),mean_gap_pct=mean([100*(ss[i]['open']/ss[i-1]['close']-1) for ss,i in selected]) if selected else '',gap_direction_reversed_open_to_close_pct=reverse/len(vals)*100 if vals else '',gap_fully_closed_by_close_pct=fill/len(vals)*100 if vals else '',ordinary_open_to_close_mean=mean(base),outcome='SAME_DAY_OPEN_TO_CLOSE_NOT_NEXT_DAY_CLOSE_RETURN'))
  for name in NAMES:
   for h in [1,5,20,60]:
    for period in ['FULL','PRE2010','2010_2019','2020_ONWARD']:
     candidates=[];base=[]
     for sid,ss in groups.items():
      for i in range(LOOKBACK[name],len(ss)-h):
       flag=prepared[sid,i][name]
       if flag is None or (period!='FULL' and not era(ss[i]['session'])==era(ss[i+h]['session'])==period):continue
       ret=100*(ss[i+h]['close']/ss[i]['close']-1);base.append(ret)
       if flag:candidates.append((sid,i,ret))
     for sampling in ['ALL','NONOVERLAPPING']:
      accepted=[];nextidx={}
      for sid,i,ret in candidates:
       if sampling=='NONOVERLAPPING' and i<nextidx.get(sid,-1):continue
       accepted.append((sid,i,ret));nextidx[sid]=i+h
      vals=[v for _,_,v in accepted];s=stats(vals);s.update(basis=basis,condition=name,horizon=h,period=period,sampling=sampling,unconditional_eligible_mean=mean(base) if base else '',mean_minus_baseline=mean(vals)-mean(base) if vals and base else '',eligible_dates=len(base));summary.append(s)
      if basis=='PRIMARY' and period=='FULL':
       for sid,i,v in accepted:
        ss=groups[sid];future=[x['close'] for x in ss[i+1:i+h+1]];c=ss[i]['close'];events.append(dict(condition=name,horizon=h,sampling=sampling,session=ss[i]['session'],outcome_session=ss[i+h]['session'],segment=sid,index=i,event_open=ss[i]['open'],event_high=ss[i]['high'],event_low=ss[i]['low'],event_close=c,forward_return_pct=v,max_future_close_fall_pct=100*(min([c]+future)/c-1),max_future_close_rise_pct=100*(max([c]+future)/c-1)))
 write('ohlc_price_path.csv',basispaths);write('conditional_results.csv',summary);write('gap_day_results.csv',gaprows);write('event_outcomes.csv',events);save('summary.json',dict(status='COMPLETE_EXPLORATORY_SCAN',rows=len(basispaths),start=basispaths[0]['session'],end=basispaths[-1]['session'],conditions=NAMES,result_rows=len(summary),gap_rows=len(gaprows),event_records=len(events),ohlc_invalid_rows=sum(not r['ohlc_valid'] for r in basispaths),known_low_conflict=LOW_CONFLICT,indicators_used=[],strategy_run=False,costs_applied=False,new_unseen_data=False));pins();print(json.dumps(json.loads((O/'summary.json').read_text())))
if __name__=='__main__':main()
