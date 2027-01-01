#!/usr/bin/env python3
"""Source/OHLC joins and independent direct-window event arithmetic."""
from pathlib import Path
from collections import defaultdict,Counter
from statistics import mean,median
import csv,json,gzip,math,hashlib
R=Path(__file__).resolve().parents[1];O=R/'outputs/reliance-price-patterns-v2';LOW='2017-07-10'
def read(p):return list(csv.DictReader(Path(p).open()))
def eq(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-9),(a,b)
def era(d):return 'PRE2010' if d<'2010-01-01' else '2010_2019' if d<'2020-01-01' else '2020_ONWARD'
def main():
 pins=json.loads((O/'preservation_pins.json').read_text())
 for p,h in pins.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
 old={x['session_date']:x for x in read(R/'data/processed/RELIANCE/daily_prices_nse.csv')};packet=json.loads(gzip.decompress(Path(next(p for p in pins if p.endswith('.json.gz'))).read_bytes()));fresh={x['session']:x['native_values'] for e in packet['episodes'] for x in e['rows']};bonus=json.loads((R/'outputs/reliance-price-patterns-v1/summary.json').read_text())['bonus_dates'];prices=read(O/'ohlc_price_path.csv');assert len(prices)==7729;groups={b:defaultdict(list) for b in ['PRIMARY','LEGACY_OVERLAP_SENSITIVITY']};counts=Counter()
 for basis in groups:
  factors={}
  for x in prices:
   sid=int(x['segment']);factor=factors.get(sid,1)*bonus.get(x['session'],1);factors[sid]=factor;raw=old[x['session']] if (basis!='PRIMARY' or x['session']<'2000-01-01') and x['session'] in old else fresh[x['session']];z=dict(session=x['session'],**{k:float(raw[k])*factor for k in ['open','high','low','close']});groups[basis][sid].append(z)
   if basis=='PRIMARY':
    for k in ['open','high','low','close']:eq(x[k],z[k]);counts['source_ohlc_fields']+=1
 def classify(ss,i,n):
  needed=1 if n.startswith('GAP_') else 0 if 'BODY' in n else 21 if n.startswith('FRESH_') else 20 if n.startswith('FAILED_') else 5 if n.startswith('FIRST_') else 2
  if i<needed:return None
  x=ss[i];valid=lambda r:r['low']<=min(r['open'],r['close'])<=max(r['open'],r['close'])<=r['high']
  if n.startswith('GAP_'):
   gap=x['open']/ss[i-1]['close']-1
   if n=='GAP_UP_2':return gap>=.02
   if n=='GAP_DOWN_2':return gap<=-.02
   if n=='GAP_UP_2_FADED':return gap>=.02 and x['close']<x['open']
   return gap<=-.02 and x['close']>x['open']
  if 'BODY' in n:
   if not valid(x) or x['session']==LOW or x['high']==x['low']:return None
   body=x['close']/x['open']-1;q=(x['close']-x['low'])/(x['high']-x['low'])
   return body>=.02 and q>=.75 if n.startswith('UP_') else body<=-.02 and q<=.25
  if n.startswith('FRESH_'):
   closes=[r['close'] for r in ss[i-21:i+1]]
   return closes[-1]>max(closes[1:-1]) and closes[-2]<=max(closes[:-2]) if n.endswith('HIGH') else closes[-1]<min(closes[1:-1]) and closes[-2]>=min(closes[:-2])
  if n.startswith('FAILED_'):
   rr=ss[i-20:i+1]
   if any(not valid(r) for r in rr):return None
   if n.endswith('LOW') and any(r['session']==LOW for r in rr):return None
   if n.endswith('HIGH'):
    level=max(r['high'] for r in rr[:-1]);return x['high']>level and x['open']<=level and x['close']<level
   level=min(r['low'] for r in rr[:-1]);return x['low']<level and x['open']>=level and x['close']>level
  if n.startswith('FIRST_'):
   direction=-1 if n.endswith('DOWN') else 1;run=0;j=i
   while j>0 and direction*(ss[j]['close']-ss[j-1]['close'])>0:run+=1;j-=1
   return run==5
  prior=ss[i-1]
  if not valid(x) or not valid(prior) or x['session']==LOW or prior['session']==LOW:return None
  inside=x['high']<prior['high'] and x['low']>prior['low'];move=prior['close']-ss[i-2]['close'];return inside and move>0 if n.endswith('UP') else inside and move<0
 prepared={}
 names=json.loads((O/'analysis_plan.json').read_text())['conditions']
 for basis,gg in groups.items():
  for sid,ss in gg.items():
   for i in range(len(ss)):prepared[basis,sid,i]={n:classify(ss,i,n) for n in names}
 for r in read(O/'conditional_results.csv'):
  h=int(r['horizon']);base=[];ret=[]
  for sid,ss in groups[r['basis']].items():
   until=-1
   for i in range(len(ss)-h):
    flag=prepared[r['basis'],sid,i][r['condition']]
    if flag is None or (r['period']!='FULL' and not era(ss[i]['session'])==era(ss[i+h]['session'])==r['period']):continue
    v=100*(ss[i+h]['close']/ss[i]['close']-1);base.append(v)
    if flag and (r['sampling']=='ALL' or i>=until):ret.append(v);until=i+h
  assert int(r['n'])==len(ret) and int(r['eligible_dates'])==len(base)
  if ret:
   for key,value in [('mean_return',mean(ret)),('median_return',median(ret)),('positive_pct',100*sum(x>0 for x in ret)/len(ret)),('negative_pct',100*sum(x<0 for x in ret)/len(ret)),('worst_return',min(ret)),('best_return',max(ret)),('mean_minus_baseline',mean(ret)-mean(base))]:eq(r[key],value)
  eq(r['unconditional_eligible_mean'],mean(base));counts['all_summary_rows']+=1
 for r in read(O/'gap_day_results.csv'):
  vals=[];fill=reverse=0
  for sid,ss in groups[r['basis']].items():
   for i in range(1,len(ss)):
    if (r['period']!='FULL' and era(ss[i]['session'])!=r['period']) or not prepared[r['basis'],sid,i][r['condition']]:continue
    v=100*(ss[i]['close']/ss[i]['open']-1);vals.append(v);up=r['condition']=='GAP_UP_2';reverse+=(v<0 if up else v>0);fill+=(ss[i]['close']<=ss[i-1]['close'] if up else ss[i]['close']>=ss[i-1]['close'])
  assert int(r['n'])==len(vals)
  if vals:
   eq(r['mean_return'],mean(vals));eq(r['median_return'],median(vals));eq(r['gap_direction_reversed_open_to_close_pct'],100*reverse/len(vals));eq(r['gap_fully_closed_by_close_pct'],100*fill/len(vals))
  counts['gap_day_rows']+=1
 last={}
 for e in read(O/'event_outcomes.csv'):
  sid=int(e['segment']);i=int(e['index']);h=int(e['horizon']);ss=groups['PRIMARY'][sid];assert ss[i]['session']==e['session'] and ss[i+h]['session']==e['outcome_session'];assert prepared['PRIMARY',sid,i][e['condition']];p=ss[i]['close'];forward=[r['close'] for r in ss[i+1:i+h+1]];eq(e['forward_return_pct'],100*(ss[i+h]['close']/p-1));eq(e['max_future_close_fall_pct'],100*(min([p]+forward)/p-1));eq(e['max_future_close_rise_pct'],100*(max([p]+forward)/p-1));key=e['condition'],h,sid
  if e['sampling']=='NONOVERLAPPING':assert i>=last.get(key,-1);last[key]=i+h
  counts['event_windows']+=1
 assert counts['all_summary_rows']==896 and counts['gap_day_rows']==16 and counts['event_windows']==31688
 for p,h in pins.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
 v=dict(status='PASS',counts=dict(counts),source_and_previous_study_pins_preserved=len(pins),indicators_used=[],strategy_run=False,calibrated_statistical_significance_claim=False);(O/'verification.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
if __name__=='__main__':main()
