#!/usr/bin/env python3
"""Independent CSV/source/assignment arithmetic audit; no strategy execution imports."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from collections import defaultdict,Counter
import csv,json,gzip,hashlib,random,statistics
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/stock-selection-repeatability-v1'
def read(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 getcontext().prec=60;m=json.loads((OUT/'manifest.json').read_text());pins=m['pins']
 for p,h in pins.items():assert sha(Path(p))==h,p
 train=read(OUT/'annual_training.csv');tx={(r['symbol'],int(r['selection_year'])):r for r in train};assign=read(OUT/'assignments.csv');chosen=defaultdict(set)
 for r in assign:chosen[r['book']].add((r['symbol'],int(r['selection_year'])))
 cells=defaultdict(list)
 for r in train:
  if int(r['training_closed_trades'])>=5 and int(r['known_prior_boundary_claims'])==0:cells[int(r['selection_year']),r['sector']].append(r)
 selected={(r['symbol'],int(r['selection_year'])) for r in train if r['selected']=='True'};assert selected==chosen['SELECTED5'];drawchecks=0
 for i in range(199):
  expected=set()
  for (year,sec),rr in sorted(cells.items()):
   k=sum(r['selected']=='True' for r in rr);pool=sorted(r['symbol'] for r in rr);rng=random.Random(int.from_bytes(hashlib.sha256(f"{m['policy']['seed']}|{i}|{year}|{sec}".encode()).digest(),'big'));expected.update((s,year) for s in rng.sample(pool,k));drawchecks+=1
  assert expected==chosen[f'RANDOM_{i:03d}'];assert len(expected)==175
 active={(y,sec) for (y,sec),rr in cells.items() if any(r['selected']=='True' for r in rr)}
 assert chosen['UNSELECTED_MATCHED']=={(r['symbol'],int(r['selection_year'])) for r in train if int(r['training_closed_trades'])>=5 and int(r['known_prior_boundary_claims'])==0 and r['selected']!='True' and (int(r['selection_year']),r['sector']) in active}
 raw=defaultdict(list);pending=defaultdict(list);fills=trades=financialpaths=clocks=0;stockdata={};trainingchecks=0;cachechecks=0;clockchecks=0
 for sym in m['symbols']:
  old=json.loads(gzip.decompress((ROOT/m['policy']['source']/'stocks'/f'{sym}.json.gz').read_bytes()));shadow=[t for e in old['details']['SETUP_CENTRAL'] for t in e['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades']];claims=[c for c in old['claims'] if c['book']=='SETUP' and c['path']=='CENTRAL_STOP_FIRST_NATIVE'];basegates={(r['episode_id'],r['order_session']):r for r in old['signals']}
  for y in range(2016,2027):
   r=tx[sym,y];cut=f'{y}-01-01';tt=[t for t in shadow if t['entry']['session']<cut and t['exit']['session']<cut];prior=[c for c in claims if c['known_on']<cut];ps=[D(t['net_pnl']) for t in tt];g=sum((v for v in ps if v>0),D(0));l=-sum((v for v in ps if v<0),D(0));assert int(r['training_closed_trades'])==len(tt);assert int(r['known_prior_boundary_claims'])==len(prior);assert (r['selected']=='True')==(len(tt)>=5 and g>l and not prior);trainingchecks+=1
  d=json.loads(gzip.decompress((OUT/'stocks'/f'{sym}.json.gz').read_bytes()));stockdata[sym]=d
  relevant={int(g['order_session'][:4]) for g in old['signals'] if g['setup'] and g['order_session']>='2016-01-01'}
  for b,key in d['assignments'].items():
   years={y for s,y in chosen[b] if s==sym};assert set(d['yearsets'][b])==years;assert key==(','.join(map(str,sorted(years&relevant))) or 'EMPTY');cachechecks+=1
  prior=json.loads(gzip.decompress((ROOT/m['policy']['walkforward_source']/'stocks'/f'{sym}.json.gz').read_bytes()))
  for key,cs in d['results'].items():
   allowed=set(map(int,key.split(','))) if key!='EMPTY' else set()
   for cost,data in cs.items():
    assert all(a['state']=='PASS' for a in data['audits'])
    for e in data['execution_paths']:
     for path,r in e['paths'].items():
      units=0
      for day in sorted({f['session'] for f in r['fills']}|{ev['session'] for ev in r['events']}):
       for ev in [ev for ev in r['events'] if ev['session']==day]:
        units=int(D(units)*D(str(ev['factor'])));assert units==ev['position_units_after']
       for ff in [ff for ff in r['fills'] if ff['session']==day]:
        units+=ff['quantity'] if ff['side']=='buy' else -ff['quantity']
       assert units>=0
      expected_units=units
      for f in r['fills']:
       fills+=1;assert D(f['costs']['total'])>=0
       if f['side']=='buy':
        day=f['session'];g=basegates[e['episode_id'],day];assert g['setup'];assert int(day[:4]) in allowed;assert f['signal_source_session']==g['source_session']<day;clocks+=1
      assert expected_units==(r['ending_position']['quantity'] if r['ending_position'] else 0)
      for t in r['trades']:
       en=t['entry'];ex=t['exit'];gross=D(ex['price'])*ex['quantity']-D(t['entry_notional']);fee=D(en['costs']['total'])+D(ex['costs']['total']);assert gross==D(t['gross_pnl']);assert gross-fee==D(t['net_pnl']);assert fee==D(t['model_costs']);trades+=1
      if key==d['assignments']['SELECTED5']:
       pe=next(x for x in prior['details']['SELECTED5_'+cost] if x['episode_id']==e['episode_id']);assert pe['paths'][path]['daily_marks_sha256']==r['daily_marks_sha256'];financialpaths+=1
    for t in data['trades']:
     assert D(t['net_R'])==D(t['net_pnl'])/D(t['initial_risk']);assert t['source_session']<t['entry']<=t['exit']
  for b,key in d['assignments'].items():
   for cost,data in d['results'][key].items():
    for t in data['trades']:
     assert (sym,int(t['entry'][:4])) in chosen[b];raw[b,cost].append(t);clockchecks+=1
    pending[b,cost].extend(data['pending'])
 book=read(OUT/'book_results.csv');bookchecks=0
 for r in book:
  tt=raw[r['book'],r['cost']];ps=pending[r['book'],r['cost']];net=sum((D(t['net_pnl']) for t in tt),D(0));nr=sum((D(t['net_R']) for t in tt),D(0));assert int(r['closed_trades'])==len(tt);assert D(r['net_pnl'])==net;assert D(r['sum_net_R'])==nr;assert D(r['net_R_per_assigned_stock_year'])==nr/len(chosen[r['book']]);assert int(r['unresolved_entries'])==sum(p['outcome']=='UNRESOLVED_BOUNDARY' for p in ps);bookchecks+=1
 yearchecks=0
 for r in read(OUT/'yearly_results.csv'):
  tt=[t for t in raw[r['book'],r['cost']] if t['entry'][:4]==r['entry_year']];assert int(r['closed_trades'])==len(tt);assert D(r['sum_net_R'])==sum((D(t['net_R']) for t in tt),D(0));assert D(r['net_pnl'])==sum((D(t['net_pnl']) for t in tt),D(0));yearchecks+=1
 omissionchecks=0
 for r in read(OUT/'all_year_omissions.csv'):
  tt=[t for t in raw[r['book'],r['cost']] if t['entry'][:4]!=r['omitted_entry_year']];assert int(r['closed_trades'])==len(tt);assert D(r['sum_net_R'])==sum((D(t['net_R']) for t in tt),D(0));assert D(r['net_pnl'])==sum((D(t['net_pnl']) for t in tt),D(0));omissionchecks+=1
 stockchecks=0
 for r in read(OUT/'stock_wise_later_results.csv'):
  tt=[t for t in raw[r['book'],r['cost']] if t['symbol']==r['symbol']];g=sum((D(t['net_pnl']) for t in tt if D(t['net_pnl'])>0),D(0));l=-sum((D(t['net_pnl']) for t in tt if D(t['net_pnl'])<0),D(0));assert r['PF']==(str(g/l) if l else 'INF' if g else '');assert int(r['closed_trades'])==len(tt);stockchecks+=1
 # Recompute all conditional ranks from saved independent trade totals.
 for r in read(OUT/'matched_random_comparisons.csv'):
  omit=r['period'][5:] if r['period'].startswith('OMIT_') else None;vals={}
  for b in chosen:
   if b not in ['SELECTED5'] and not b.startswith('RANDOM_'):continue
   tt=[t for t in raw[b,r['cost']] if omit is None or t['entry'][:4]!=omit];den=sum(str(y)!=omit for s,y in chosen[b]);vals[b]=sum((D(t['net_R']) for t in tt),D(0))/den
  greater=sum(v>=vals['SELECTED5'] for b,v in vals.items() if b!='SELECTED5');assert greater==int(r['random_at_least_selected']);assert D(r['conditional_tail_rank_plus_one'])==D(greater+1)/200
 # Independently standardize unselected cell outcomes to selected annual sector weights.
 standardchecks=0
 for r in read(OUT/'selected_unselected_standardized.csv'):
  cost=r['cost'];omit=r['omitted_entry_year'];den=0;sv=uv=D(0)
  for (year,sec),rr in cells.items():
   if str(year)==omit:continue
   k=sum(x['selected']=='True' for x in rr)
   if not k:continue
   n=len(rr)-k;assert n>0;den+=k
   sr=sum((D(t['net_R']) for t in raw['SELECTED5',cost] if t['sector']==sec and t['entry'][:4]==str(year)),D(0))
   ur=sum((D(t['net_R']) for t in raw['UNSELECTED_MATCHED',cost] if t['sector']==sec and t['entry'][:4]==str(year)),D(0))
   sv+=sr;uv+=ur*k/n
  assert abs(D(r['selected_R_per_slot'])-sv/den)<D('1e-55')
  assert abs(D(r['unselected_standardized_R_per_slot'])-uv/den)<D('1e-55')
  standardchecks+=1
 result=dict(status='PASS',source_pins_preserved=len(pins),independent_training_checks=trainingchecks,random_sector_year_draw_checks=drawchecks,assignment_cache_checks=cachechecks,actual_unique_schedule_fills=fills,actual_unique_schedule_closed_trades=trades,actual_buy_clocks=clocks,expanded_closed_permission_checks=clockchecks,selected_exact_financial_paths=financialpaths,book_totals=bookchecks,yearly_rows=yearchecks,year_omission_rows=omissionchecks,stock_PF_rows=stockchecks,random_ranks=24,standardized_comparisons=standardchecks,setup_unchanged=True,independent_second_execution_engine=False,fresh_OOS=False,validated_edge=False)
 (OUT/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
