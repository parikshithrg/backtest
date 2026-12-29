"""Shared capital confirmation; frozen annual admissions and unchanged core."""
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D,localcontext
import gzip,json,time,multiprocessing
from .product_shared import build_instruments,simulate_instruments
from .backtest_service import sha,atomic_json,csv_write,gzip_write
from .baseline_brackets_v2 import serial
from .execution_terms import context
from .four_arm_trend import allowed
from .mean_reversion import adapter_config
ARMS=['BASELINE','MARKET','SECTOR','BOTH','RSI2_PULLBACK']
def selected_on(rows,year):return any(str(r['year'])==year and r['selected'] for r in rows)
def build(root,arm):
 root=Path(root);mr=arm=='RSI2_PULLBACK';source=root/'outputs'/('mean-reversion-20261228' if mr else 'four-arm-trend-20261228');manifest=json.loads((source/'manifest.json').read_text());policy=manifest['policy'];config=adapter_config(policy) if mr else dict(policy['config']);profile=json.loads((root/manifest['profile']).read_text());instruments={};flags=[];selection={}
 for symbol in manifest['symbols']:
  result=json.loads(gzip.decompress((source/'stocks'/f'{symbol}.json.gz').read_bytes()));rows=result['selection_rows'] if mr else result['arms'][arm]['selection'];selection[symbol]=rows
  if not any(r['selected'] for r in rows):continue
  entry=profile['symbols'][symbol];packetpath=root/entry['path']
  if sha(packetpath)!=entry['sha256']:raise ValueError('Packet changed')
  packet=json.loads(gzip.decompress(packetpath.read_bytes()));built=build_instruments({symbol:packet},config,None)
  if symbol not in built:continue
  v=built[symbol];records=result['signals'] if mr else result['gate_crosses'];signalmap={r['order_session']:r['action'] for r in records} if mr else None;gates={r['session']:r for r in records} if not mr else None
  for day,row in v['observations'].items():
   if mr:row['action']=signalmap.get(day)
   elif row['action']=='BUY' and not allowed(arm,gates[day]):row['action']=None
   if row['action']=='BUY' and not selected_on(rows,day[:4]):row['action']=None
  instruments[symbol]=v;flags.append(dict(symbol=symbol,flags=packet.get('flags',[])))
 config.update(start='2016-01-01',end='2026-12-24',mode='SHARED',regime='NONE',max_positions=4,priority='SYMBOL_ASC')
 return instruments,config,selection,flags

def task(args):
 root,out,arm=args;out=Path(out);instruments,config,selection,flags=build(root,arm);summaries=[];stocks=[]
 for cost in ['CENTRAL','HEAVY']:
  for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
   key=f'{arm}_{cost}_{priority}';r=simulate_instruments(instruments,'control',cost,'STOP_FIRST',priority,config=config)
   with localcontext(context()):
    for f in r['fills']:
     if f['side']=='buy' and not selected_on(selection[f['symbol']],f['session'][:4]):raise ValueError('Nonselected entry')
    for m in r['marks']:
     if D(m['cash'])+D(m['active_mark'])+D(m['locked_claim_mark'])!=D(m['equity']):raise ValueError('Equity reconciliation')
   r['research_arm']=arm;r['annual_admission']='FROZEN_CENTRAL_SHADOW_EARLIER_ONLY';r['flags']=flags
   if arm=='RSI2_PULLBACK':
    for f in r['fills']:
     if f.get('reason')=='SMA_sticky_exit':f['execution_adapter_reason']=f['reason'];f['reason']='MEAN_REVERSION_STICKY_EXIT'
   gzip_write(out/'cases'/f'{key}.json.gz',r);rejections=Counter(x['reason'] for x in r['rejections']);summaries.append(dict(case=key,arm=arm,cost=cost,priority=priority,closed_trades=r['closed_trades'],ending_equity_reference=r['ending_equity'],ending_liquid_equity_mark=r['ending_liquid_equity_mark'],ending_locked_claim_mark=r['ending_locked_claim_mark'],max_drawdown_pct_reference=r['max_drawdown_pct'],locked_claims=len(r['locked_claims']),ending_positions=len(r['ending_positions']),capital_rejections=sum(rejections[x] for x in ['INSUFFICIENT_SHARED_SPENDABLE_CASH','MAX_SHARED_POSITIONS']),max_occupied_slots=max(m['occupied_slots'] for m in r['marks']),accounting_check='PASS'))
   by={s['symbol']:s for s in r['stock_metrics']}
   for symbol,rows in selection.items():
    row=by.get(symbol,dict(symbol=symbol,closed_trades=0,individual_stock_profit_factor='',closed_net_pnl='0',ending_claim_locked=False,rejections={},not_admitted_ever=not any(x['selected'] for x in rows)))
    stocks.append(serial(row)|dict(case=key,research_arm=arm,cost=cost,priority=priority))
   print(key+' complete',flush=True)
 return summaries,stocks

def run(root,out,workers=2):
 root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True);sources=[root/'outputs'/n/'manifest.json' for n in ['four-arm-trend-20261228','mean-reversion-20261228']];pins={str(p):sha(p) for p in sources+[root/'src/backtests/research_shared.py',root/'src/backtests/product_shared.py']}
 for n in ['four-arm-trend-20261228','mean-reversion-20261228']:
  for p in (root/'outputs'/n/'stocks').glob('*.json.gz'):pins[str(p)]=sha(p)
 policy=dict(cases=20,arms=ARMS,costs=['CENTRAL','HEAVY'],priorities=['SYMBOL_ASC','SYMBOL_DESC'],selection='UNCHANGED_EARLIER_ONLY_ANNUAL_CENTRAL_SHADOW',cash='100000',entry_budget='25000',max_positions=4,stop='.05',target='.10',branch='STOP_FIRST',path='NATIVE',start='2016-01-01',end='2026-12-24',pristine_oos=False,live_orders=False,priority_limitation='UNCHANGED_CORE_SUPPORTS_SYMBOL_ASC_DESC_ONLY_NO_DYNAMIC_TRAINING_PF_RANK',alternative_low='NOT_RUN_SHARED_NATIVE_ONLY',unresolved_claims='LOCK_CAPITAL_AND_SLOT_NO_RESET',pins=pins);dest=out/'manifest.json'
 if dest.exists():raise ValueError('Preserve attempts; use fresh output')
 atomic_json(dest,policy);start=time.monotonic()
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context("fork")) as pool:results=list(pool.map(task,[(str(root),str(out),a) for a in ARMS]))
 summaries=[r for x,_ in results for r in x];stocks=[r for _,x in results for r in x]
 for p,h in pins.items():
  if sha(Path(p))!=h:raise ValueError('Frozen source changed')
 csv_write(out/'portfolio_cases.csv',summaries);csv_write(out/'stock_results.csv',stocks);atomic_json(out/'summary.json',dict(status='COMPLETE_CONDITIONAL_RESEARCH',cases=20,stock_rows=len(stocks),elapsed_seconds=round(time.monotonic()-start,1),cases_summary=summaries,accounting_check='PASS',priority_limitation=policy['priority_limitation']))
