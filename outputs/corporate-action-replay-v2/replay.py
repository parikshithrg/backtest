"""Run from an isolated folder. Existing frozen study is always read-only."""
from pathlib import Path
import gzip,json,sys,csv,os,hashlib
from decimal import Decimal as D,localcontext
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
ROOT=Path.home()/'Documents/Backtests'
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from run_zerodha_shared_cash import SOURCE,OUT,load,build_instruments,SettlementCalendar,sha
from backtests.backtest_runtime import prepare_episode,RuntimeRules
from backtests.execution_terms import context
from backtests.execution_scenarios import SCENARIOS
from backtests.delivery_leadership_study import gate_actions
from backtests.baseline_brackets_v2 import serial
from backtests.verified_fee_kernel import simulate
from zerodha_shared_cash_adapter import simulate_instruments
M=load(SOURCE/'manifest.json')
P=load(ROOT/M['profile'])
C=M['policy']['config']
assert C==load(ROOT/'config/research/sector_nonpositive_rs_v1.json')['config']
A='NONPOSITIVE_RS';B='SECTOR200_LEADER'
def inputs(s):
 e=P['symbols'][s];p=ROOT/e['path'];assert sha(p)==e['sha256']
 return load(p),load(SOURCE/'stocks'/(s+'.json.gz'))
def signature(r):
 return [(f.get('symbol'),f['session'],f['side'],int(f['quantity']),D(f['price']),D(f['costs']['total'])) for f in r['fills']]
def write(p,v):
 with gzip.open(p,'wt') as f:json.dump(serial(v),f)
def compact(r):
 return {k:r[k] for k in ('fills','trades','ending_position','events')}
def individual(s):
 packet,old=inputs(s);res=[]
 gates={(r['episode_id'],r['order_session']):r for r in old['signals']}
 for ep in packet.get('episodes',[]):
  b,a=prepare_episode(ep,C)
  if b is None:continue
  eid=ep['episode_id'];days=[x.session for x in b.market]
  for label,book in [('SETUP',A),('REFERENCE',B)]:
   actions=gate_actions(a,days,{day:gates[eid,day] for day,x in zip(days,a) if x=='BUY'},label)
   for cost in C['costs']:
    orig=next(x for x in old['details'][label+'_'+cost] if x['episode_id']==eid)['paths'][cost+'_STOP_FIRST_NATIVE']
    scenario=next(x for x in SCENARIOS if x['id']==cost)
    with localcontext(context()):
     args=(b,b.native,scenario,'STOP_FIRST','NATIVE',ep['low_variants']['NATIVE'],actions)
     kw=dict(rules=RuntimeRules(C),cost_profile=True)
     if mode=='control':
      r=simulate(*args,**kw);assert signature(r)==signature(orig),(s,eid)
      assert [D(x['net_pnl']) for x in orig['trades']]==[x['net_pnl'] for x in r['trades']]
      log=[]
     else:
      from accounting import Journal
      from independent import run
      j=Journal();r=run(*args,**kw,journal=j,symbol=s);log=j.log
     res.append(dict(symbol=s,episode=eid,book=book,cost=cost,last=days[-1],journal=log,**compact(r)))
 write(dest/(s+'.gz'),res)
def shared(book):
 config=dict(C,mode='SHARED',max_positions=4,priority='SYMBOL_ASC',start='2024-01-01')
 instruments={}
 for s in M['symbols']:
  packet,old=inputs(s);built=build_instruments({s:packet},config,None)
  if s not in built:continue
  inst=built[s];gates={(r['episode_id'],r['order_session']):r for r in old['signals']}
  for day,row in inst['observations'].items():
   if row['action']=='BUY':
    g=gates[row['episode_id'],day];assert g['engine_decision_allowed'] and g['source_session']==row['dates'][row['index']-1]<day
    if not g['setup' if book==A else 'reference']:row['action']=None
  instruments[s]=inst
 for cost in C['costs']:
  for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
   name=f'ALL_IN_25K_{book}_{cost}_{priority}'
   args=(instruments,'control',cost,'STOP_FIRST',priority)
   kw=dict(config=config,cost_profile=True,funding_calendar=SettlementCalendar(load(OUT/'settlement_calendar.json')),allocation_mode='ALL_IN_25K')
   if mode=='control':
    r=simulate_instruments(*args,**kw);o=load(OUT/'cases'/(name+'.json.gz'))
    assert signature(r)==signature(o) and r['marks']==o['marks'] and r['trades']==o['trades'],name
    r['journal']=[]
   else:
    from accounting import Journal
    from shared import run
    j=Journal();r=run(*args,**kw,journal=j);r['journal']=j.log
   write(dest/(name+'.gz'),r);print(name,flush=True)
if __name__=='__main__':
 mode=sys.argv[1];assert mode in ('control','conditional')
 dest=Path(mode);dest.mkdir()
 with ProcessPoolExecutor(max_workers=5,mp_context=__import__('multiprocessing').get_context('fork')) as pool:
  tasks=[pool.submit(shared,b) for b in [A,B]]
  for i,_ in enumerate(pool.map(individual,M['symbols']),1):
   if i%100==0:print(i,flush=True)
  for t in tasks:t.result()
