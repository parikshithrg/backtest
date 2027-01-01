#!/usr/bin/env python3
"""Assign fixed market regimes to saved SETUP entries; never simulate a filtered strategy."""
from pathlib import Path
from decimal import Decimal as D,localcontext,getcontext
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
import sys,json,csv,gzip,hashlib,shutil,multiprocessing,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.delivery_market_labels import build_labels,attach_label,TREND_LABELS,VOL_LABELS,JOINT_LABELS
from analyse_delivery_latest_losses import aggregate,writecsv
OUT=ROOT/'outputs/delivery-year-regimes-v1';_PLAN=_LABELS=_TRADES=_PENDING=None
AXES={'TREND':('trend',TREND_LABELS+('UNKNOWN',)),'VOLATILITY':('volatility',VOL_LABELS+('UNKNOWN',)),'JOINT':('joint',JOINT_LABELS+('UNKNOWN',))}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def worker(sym):
 getcontext().prec=60
 plan=_PLAN;data=json.loads(gzip.decompress((ROOT/plan['source']/'stocks'/f'{sym}.json.gz').read_bytes()));ts=[];ps=[];reg=[];years=[];scopes=[]
 signals={(g['episode_id'],g['order_session']):g for g in data['signals']}
 for cost in ['CENTRAL','HEAVY']:
  fills={}
  for ep in data['details']['SETUP_'+cost]:
   for f in ep['paths'][cost+'_STOP_FIRST_NATIVE']['fills']:
    if f['side']=='buy':fills[ep['episode_id'],f['session']]=f
  for original,isclosed in [(t,True) for t in _TRADES[sym,cost]]+[(p,False) for p in _PENDING[sym,cost]]:
   r=dict(original);en=fills[r['episode_id'],r['entry']];source=en['setup_source_session'];signal=signals[r['episode_id'],r['entry']];assert signal['source_session']==source and signal['setup'];r.update(attach_label(r['entry'],source,_LABELS));r['entry_year']=r['entry'][:4]
   if r['trend']!='UNKNOWN':assert r['trend'].startswith('ABOVE_'),(sym,cost,r['entry'],r['trend'])
   (ts if isclosed else ps).append(r)
  tt=[t for t in ts if t['cost']==cost];pp=[p for p in ps if p['cost']==cost]
  for axis,(field,labels) in AXES.items():
   for label in labels:
    a=[t for t in tt if t[field]==label];b=[p for p in pp if p[field]==label];reg.append(dict(symbol=sym,cost=cost,axis=axis,regime=label,**aggregate(a,b),source_flags=json.dumps(data['source_flags'])))
   for year in range(2000,2027):
    a=[t for t in tt if t['entry_year']==str(year)];b=[p for p in pp if p['entry_year']==str(year)]
    for label in labels:
     aa=[t for t in a if t[field]==label];bb=[p for p in b if p[field]==label]
     if aa or bb:years.append(dict(symbol=sym,cost=cost,entry_year=year,axis=axis,regime=label,**aggregate(aa,bb),source_flags=json.dumps(data['source_flags'])))
  for name,(start,end) in json.loads((ROOT/plan['policy']).read_text())['cohorts'].items():
   a=[t for t in tt if start<=t['entry']<=end];b=[p for p in pp if start<=p['entry']<=end]
   for label in AXES['JOINT'][1]:
    aa=[t for t in a if t['joint']==label];bb=[p for p in b if p['joint']==label]
    if aa or bb:scopes.append(dict(symbol=sym,cost=cost,cohort=name,axis='JOINT',regime=label,**aggregate(aa,bb),source_flags=json.dumps(data['source_flags'])))
 return ts,ps,reg,years,scopes

def summarise(ts,ps,**tags):
 with localcontext() as ctx:
  ctx.prec=60
  r=aggregate(ts,ps);r.pop('PF');stock=defaultdict(list)
  for t in ts:stock[t['symbol']].append(t)
  r.update(stocks_with_closed=len(stock),stocks_closed_profitable=sum(sum((D(t['net_pnl']) for t in tt),D(0))>0 for tt in stock.values()),stocks_fewer5=sum(len(tt)<5 for tt in stock.values()))
  return dict(**tags,**r)

def main():
 global _PLAN,_LABELS,_TRADES,_PENDING
 started=time.time();plan=json.loads((OUT/'analysis_plan.json').read_text());policy=json.loads((ROOT/plan['policy']).read_text())
 for p,h in plan['pins'].items():assert sha(ROOT/p)==h,p
 shutil.copy2(Path(__file__),OUT/'executed_analysis.py');bp=json.loads((ROOT/policy['benchmark_profile']).read_text());candidate=json.loads((ROOT/policy['benchmark_candidates']).read_text());assert sha(ROOT/policy['benchmark_candidates'])==bp['candidate_sha256']
 labels=build_labels(candidate['rows'],policy,bp['blocked_regime_dates']);writecsv(OUT/'benchmark_labels.csv',list(labels.values()));src=ROOT/plan['diagnostic_source'];tr=read(src/'trade_diagnostics.csv');pe=read(src/'pending_entries.csv');_PLAN=plan;_LABELS=labels;_TRADES=defaultdict(list);_PENDING=defaultdict(list)
 for t in tr:_TRADES[t['symbol'],t['cost']].append(t)
 for t in pe:_PENDING[t['symbol'],t['cost']].append(t)
 symbols=sorted(r['symbol'] for r in read(src/'stock_findings.csv'));assert len(symbols)==500
 tr=[];pe=[];stock=[];year=[];cohort=[]
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as ex:
  for a,b,c,d,e in ex.map(worker,symbols):tr+=a;pe+=b;stock+=c;year+=d;cohort+=e
 yearly=[];regsum=[];yearreg=[];cohreg=[]
 for cost in ['CENTRAL','HEAVY']:
  tt=[t for t in tr if t['cost']==cost];pp=[p for p in pe if p['cost']==cost]
  for y in range(2000,2027):yearly.append(summarise([t for t in tt if t['entry_year']==str(y)],[p for p in pp if p['entry_year']==str(y)],cost=cost,entry_year=y))
  for axis,(field,ls) in AXES.items():
   for label in ls:
    a=[t for t in tt if t[field]==label];b=[p for p in pp if p[field]==label];regsum.append(summarise(a,b,cost=cost,axis=axis,regime=label))
    for y in range(2000,2027):yearreg.append(summarise([t for t in a if t['entry_year']==str(y)],[p for p in b if p['entry_year']==str(y)],cost=cost,axis=axis,regime=label,entry_year=y))
  for name,(start,end) in policy['cohorts'].items():
   for label in AXES['JOINT'][1]:cohreg.append(summarise([t for t in tt if start<=t['entry']<=end and t['joint']==label],[p for p in pp if start<=p['entry']<=end and p['joint']==label],cost=cost,axis='JOINT',cohort=name,regime=label))
 for f,rs in [('labelled_trades.csv',tr),('labelled_pending.csv',pe),('stock_regime_results.csv',stock),('stock_year_regime_results.csv',year),('stock_cohort_regime_results.csv',cohort),('yearly_results.csv',yearly),('regime_results.csv',regsum),('year_regime_results.csv',yearreg),('cohort_regime_results.csv',cohreg)]:writecsv(OUT/f,rs)
 # Preserve dense500x27x2 yearly view directly; no-row regime-years are not losses.
 shutil.copy2(src/'stock_yearly.csv',OUT/'stock_yearly_results.csv')
 for p,h in plan['pins'].items():assert sha(ROOT/p)==h,p
 summary=dict(status='COMPLETE_DESCRIPTIVE_REGIME_STUDY',stocks=500,benchmark_dates=len(labels),closed_trades=len(tr),pending_entries=len(pe),unknown_label_closed=sum(t['joint']=='UNKNOWN' for t in tr),unknown_label_pending=sum(p['joint']=='UNKNOWN' for p in pe),regime_counts=dict(Counter(t['joint'] for t in tr)),source_pins_preserved=len(plan['pins']),stock_regime_rows=len(stock),stock_year_regime_rows=len(year),information_clock_checks=len(tr)+len(pe),rules_changed=False,engine_rerun=False,filter_resimulation=False,frontend_changed=False,validated_edge=False,elapsed_seconds=round(time.time()-started,2))
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(OUT/'execution_manifest.json').write_text(json.dumps(dict(executed_code_sha256=sha(OUT/'executed_analysis.py'),classifier_code_sha256=sha(ROOT/'src/backtests/delivery_market_labels.py'),plan_sha256=sha(OUT/'analysis_plan.json'),workers=4),indent=2)+'\n');print(json.dumps(summary))
if __name__=='__main__':main()
