#!/usr/bin/env python3
"""Independent joins and direct-window arithmetic for a price-only exploration."""
from pathlib import Path
from statistics import mean,median
from collections import defaultdict,Counter
import csv,json,gzip,math,hashlib
R=Path(__file__).resolve().parents[1];O=R/'outputs/reliance-price-patterns-v1'
def read(p):return list(csv.DictReader(Path(p).open()))
def eq(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-9),(a,b)
def era(d):return 'PRE2010' if d<'2010-01-01' else '2010_2019' if d<'2020-01-01' else '2020_ONWARD'
def main():
 pins=json.loads((O/'preservation_pins.json').read_text())
 for p,h in pins.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
 path=read(O/'price_path.csv');seg=defaultdict(list);counts=Counter();summary=json.loads((O/'summary.json').read_text());old={x['session_date']:float(x['close']) for x in read(R/'data/processed/RELIANCE/daily_prices_nse.csv')};packet=json.loads(gzip.decompress(Path(next(p for p in pins if p.endswith('.json.gz'))).read_bytes()));fresh={x['session']:float(x['native_values']['close']) for e in packet['episodes'] for x in e['rows']}
 assert len(path)==7729 and len({x['session'] for x in path})==len(path)
 for r in path:
  expected=old[r['session']] if r['session']<'2000-01-01' else fresh[r['session']];eq(r['close'],expected);seg[int(r['segment_id'])].append(r);counts['source_close_rows']+=1
 for ss in seg.values():
  factor=1
  for i,r in enumerate(ss):
   factor*=summary['bonus_dates'].get(r['session'],1);eq(r['unit_equivalent_close'],float(r['close'])*factor)
   if i:eq(r['daily_return_pct'],100*(float(r['unit_equivalent_close'])/float(ss[i-1]['unit_equivalent_close'])-1));counts['daily_returns']+=1
   else:assert r['daily_return_pct']==''
 def conditional(ss,i,cond,values):
  required=5 if cond.startswith('FIVE_') else 3 if cond.startswith('THREE_') else 1
  if i<required:return False
  daily=values[i]/values[i-1]-1;five=values[i]/values[i-5]-1 if i>=5 else 0
  if cond=='DAILY_FALL_3':return daily<=-.03
  if cond=='DAILY_FALL_5':return daily<=-.05
  if cond=='DAILY_RISE_3':return daily>=.03
  if cond=='DAILY_RISE_5':return daily>=.05
  if cond=='FIVE_SESSION_FALL_10':return five<=-.1
  if cond=='FIVE_SESSION_RISE_10':return five>=.1
  sign=-1 if cond=='THREE_DOWN_CLOSES' else 1
  return all(sign*(values[j]-values[j-1])>0 for j in range(i-2,i+1)) and (i==3 or not (sign*(values[i-3]-values[i-4])>0))
 for row in read(O/'conditional_results.csv'):
  h=int(row['horizon']);v=[];base=[]
  for ss in seg.values():
   values=[float(r['unit_equivalent_close']) for r in ss]
   if row['basis']!='PRIMARY':
    factor=1;values=[]
    for r in ss:
     factor*=summary['bonus_dates'].get(r['session'],1);values.append(old.get(r['session'],float(r['close']))*factor)
   nextidx=-1
   for i in range(1,len(ss)-h):
    if row['period']!='FULL' and not era(ss[i]['session'])==era(ss[i+h]['session'])==row['period']:continue
    ret=100*(values[i+h]/values[i]-1);base.append(ret)
    if conditional(ss,i,row['condition'],values) and (row['sampling']=='ALL' or i>=nextidx):v.append(ret);nextidx=i+h
  assert int(row['n'])==len(v),(row['condition'],row['n'],len(v));eq(row['unconditional_mean'],mean(base))
  if v:
   for key,want in [('mean_return',mean(v)),('median_return',median(v)),('positive_pct',sum(x>0 for x in v)/len(v)*100),('worst_return',min(v)),('best_return',max(v)),('mean_vs_unconditional',mean(v)-mean(base))]:eq(row[key],want)
  counts['condition_horizon_period_sampling_rows']+=1
 lookup={r['session']:(int(r['segment_id']),int(r['segment_index'])) for r in path};last={}
 for e in read(O/'event_outcomes.csv'):
  s,i=lookup[e['session']];ss=seg[s];h=int(e['horizon']);assert ss[i+h]['session']==e['outcome_session'];values=[float(r['unit_equivalent_close']) for r in ss];assert conditional(ss,i,e['condition'],values);p=values[i];future=values[i+1:i+h+1];eq(e['forward_return_pct'],100*(values[i+h]/p-1));eq(e['largest_future_close_fall_pct'],100*(min([p]+future)/p-1));eq(e['largest_future_close_rise_pct'],100*(max([p]+future)/p-1))
  key=e['condition'],h,s
  if e['sampling']=='NONOVERLAPPING':assert i>=last.get(key,-1);last[key]=i+h
  counts['individual_event_windows']+=1
 # Independent exhaustive running-maximum check for the maximum drawdown.
 maximum=0;dates=None
 for ss in seg.values():
  peak=float(ss[0]['unit_equivalent_close']);pd=ss[0]['session']
  for r in ss[1:]:
   p=float(r['unit_equivalent_close'])
   if p>=peak:peak=p;pd=r['session']
   dd=100*(p/peak-1)
   if dd<maximum:maximum=dd;dates=(pd,r['session'])
 d=summary['largest_segment_drawdown'];eq(d['peak_to_trough_pct'],maximum);assert dates==(d['peak_date'],d['trough_date']);counts['maximum_drawdown_crosscheck']=1
 out=dict(status='PASS',counts=dict(counts),source_pins_preserved=len(pins),indicators_used=[],strategy_run=False)
 (O/'verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
