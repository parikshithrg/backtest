"""Rerun frozen delivery leadership decisions with verified current fees only."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from concurrent.futures import ProcessPoolExecutor,as_completed
from collections import Counter
import json,gzip,multiprocessing,time
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,verify_pins
from .backtest_runtime import prepare_episode,RuntimeRules,path_metrics
from .verified_fee_kernel import simulate
from .execution_terms import context
from .execution_scenarios import SCENARIOS
from .baseline_brackets_v2 import serial
from .four_arm_trend import all_trades,boundary_claims
from .delivery_leadership_study import gate_actions,outcome_stats,outcome
from .individual_pf import trade_stats
from .exploratory_runner import audit_path
PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
def load(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def calculate(symbol,packet,prepared,config,book,cost):
 s=next(x for x in SCENARIOS if x['id']==cost);eps=[];decisions=[];audits=[]
 with localcontext(context()):
  for ep,b,a,ad in prepared:
   actions=gate_actions(a,[x.session for x in b.market],ad,book);paths={};metrics=[]
   for low,overrides in sorted(ep['low_variants'].items()):
    key=cost+'_STOP_FIRST_'+low;r=simulate(b,b.native,s,'STOP_FIRST',low,overrides,actions,rules=RuntimeRules(config),cost_profile=True);audits.append(dict(episode_id=ep['episode_id'],book=book,path=key,**audit_path(r)))
    for f in r['fills']:
     if f['side']=='buy':
      g=ad[f['session']];assert g[book.lower()] and f['signal_source_session']<f['session'];f['setup_admission']=g;f['setup_source_session']=f['signal_source_session']
    decisions.extend(serial(dict(episode_id=ep['episode_id'],book=book,path=key,**d)) for d in r['decisions']);r['marks']=r['marks'][b.evaluation_start_index:];metrics.append(serial(path_metrics(symbol,ep['episode_id'],key,r,config['initial_cash'])));r=serial(r);r['daily_marks_sha256']=digest(r['marks']);r['marks']=[];paths[key]=r
   eps.append(dict(episode_id=ep['episode_id'],window=[b.native[b.evaluation_start_index]['session'],b.native[-1]['session']],paths=paths,metrics=metrics))
 rows=[];claims=[];outcomes=[]
 for path in sorted({p for e in eps for p in e['paths']}) or [cost+'_STOP_FIRST_NATIVE']:
  ts=all_trades(eps,path);cs=boundary_claims(eps,packet,path,config['end']);blocked={c['episode_id'] for c in cs};ending=0
  for e in eps:
   r=e['paths'].get(path)
   if r is None:continue
   for t in r['trades']:outcomes.append(dict(symbol=symbol,book=book,path=path,episode_id=e['episode_id'],entry=t['entry']['session'],exit=t['exit']['session'],outcome=outcome(t),net_pnl=t['net_pnl']))
   if r['ending_position']:
    ending+=1;outcomes.append(dict(symbol=symbol,book=book,path=path,episode_id=e['episode_id'],entry=r['ending_position']['entry']['session'],exit='',outcome='UNRESOLVED_BOUNDARY' if e['episode_id'] in blocked else 'OPEN_AT_RETAINED_END',net_pnl=''))
  rows.append(dict(symbol=symbol,book=book,scenario=cost,path=path,cost_profile='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1',**trade_stats(ts),**outcome_stats(ts,ending),unresolved_boundary_claims=len(cs),terminal_open_entries=ending-len(cs),pf_screen_eligible=bool(eps) and not cs,status='UNRESOLVED_BOUNDARY_ACCOUNT' if cs else 'COMPLETE_CONDITIONAL' if eps else packet.get('status','EXCLUDED'),data_flags=packet.get('flags',[])+['CONSTANT_CURRENT_FEE_SCENARIO_NOT_HISTORICAL_FEES','SLIPPAGE_CAPACITY_AND_CASH_CREDIT_ASSUMPTIONS_UNCHANGED','SAME_DAY_CNC_RECLASSIFIED_INTRADAY_CHARGES','ROUNDING_CONTRACT_NOTE_AGGREGATION_NOT_CERTIFIED']))
  claims.extend(dict(symbol=symbol,book=book,path=path,**c) for c in cs)
 return eps,rows,claims,outcomes,decisions,audits

def worker(root,out,symbol,entry,oldhash,policy,h):
 root=Path(root);out=Path(out);dest=out/'stocks'/f'{symbol}.json.gz';oldp=root/'outputs/delivery-leadership-v1/stocks'/f'{symbol}.json.gz';assert sha(oldp)==oldhash;old=load(oldp);pp=root/entry['path'];assert sha(pp)==entry['sha256'];packet=load(pp);signals={(r['episode_id'],r['order_session']):r for r in old['signals']};prepared=[]
 for ep in packet.get('episodes',[]):
  b,a=prepare_episode(ep,policy['config'])
  if b is None:continue
  ad={}
  for i,(bar,action) in enumerate(zip(b.market,a)):
   if action=='BUY':
    g=signals[ep['episode_id'],bar.session];assert g['source_session']==b.market[i-1].session and g['engine_decision_allowed']==b.decision_allowed[i];ad[bar.session]=g
  prepared.append((ep,b,a,ad))
 details={};rows=[];claims=[];outcomes=[];decisions=[];audits=[];parity=[]
 for book in ['REFERENCE','SETUP']:
  for cost in policy['config']['costs']:
   e,rs,cs,os,ds,aa=calculate(symbol,packet,prepared,policy['config'],book,cost);details[book+'_'+cost]=e;rows+=rs;claims+=cs;outcomes+=os;decisions+=ds;audits+=aa
   # Compare native real executions, never assume fees cannot change funding.
   path=cost+'_STOP_FIRST_NATIVE';ot={t['entry']['session']:t for t in all_trades(old['details'][book+'_'+cost],path)};nt={t['entry']['session']:t for t in all_trades(e,path)};common=sorted(ot.keys()&nt.keys())
   for day in common:
    x,y=ot[day],nt[day]
    for k in ['gross_pnl','entry_notional','holding_observations']:assert x[k]==y[k],(symbol,book,cost,k)
    for side in ['entry','exit']:
     for k in ['session','quantity','price']:assert x[side][k]==y[side][k],(symbol,side,k)
   oldentries={f['session'] for ep in old['details'][book+'_'+cost] for f in ep['paths'][path]['fills'] if f['side']=='buy'};newentries={f['session'] for ep in e for f in ep['paths'][path]['fills'] if f['side']=='buy'}
   parity.append(dict(symbol=symbol,book=book,cost=cost,common_closed_trades=len(common),old_only_closed=len(ot.keys()-nt.keys()),new_only_closed=len(nt.keys()-ot.keys()),old_only_entries=len(oldentries-newentries),new_only_entries=len(newentries-oldentries),common_price_quantity_exit_gross_unchanged=True))
 result=dict(symbol=symbol,manifest_sha256=h,signals=old['signals'],details=details,stock_rows=rows,claims=claims,outcomes=outcomes,decisions=decisions,audits=audits,execution_comparison=parity,source_flags=packet.get('flags',[]));gzip_write(dest,result)
 return dict(symbol=symbol,sha256=sha(dest),manifest_sha256=h)
def run(root,out,workers=4):
 root=Path(root).resolve();out=Path(out).resolve();out.mkdir(exist_ok=True);oldmanifest=json.loads((root/'outputs/delivery-leadership-v1/manifest.json').read_text());policy=oldmanifest['policy'];profile=json.loads((root/oldmanifest['profile']).read_text());base=json.loads((out/'baseline_preservation_pins.json').read_text());pins={str(root/p):h for p,h in base.items()};pins.update({str(root/e['path']):e['sha256'] for e in profile['symbols'].values()})
 for p in [root/'config/research/zerodha_nse_equity_costs_v1.json',root/'src/backtests/verified_fee_kernel.py',root/'src/backtests/zerodha_delivery_costs.py',root/'src/backtests/verified_cost_study.py',root/'scripts/run_verified_cost_study.py',out/'source_validation.json']:pins[str(p)]=sha(p)
 manifest=dict(schema='UNCHANGED_DELIVERY_SETUP_VERIFIED_CURRENT_COST_RERUN_V1',strategy_policy=policy,fee_policy=json.loads((root/'config/research/zerodha_nse_equity_costs_v1.json').read_text()),profile=oldmanifest['profile'],symbols=oldmanifest['symbols'],pins=pins,workers=workers)
 target=out/'manifest.json';assert not target.exists(),'Preserve prior run attempts';verify_pins(pins);atomic_json(target,manifest);h=digest(manifest);start=time.monotonic();print('Frozen verified-cost rerun',h,flush=True)
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(worker,str(root),str(out),s,profile['symbols'][s],base[f'outputs/delivery-leadership-v1/stocks/{s}.json.gz'],policy,h) for s in manifest['symbols']]
  for i,f in enumerate(as_completed(fs),1):
   rec=f.result();atomic_json(out/'receipts'/f"{rec['symbol']}.json",rec)
   if i%50==0:print(i,'/',len(fs),flush=True);atomic_json(out/'progress.json',dict(completed=i,total=len(fs)))
 verify_pins(pins);rows=[];claims=[];outcomes=[];comparison=[];audits=[]
 for s in manifest['symbols']:
  r=load(out/'stocks'/f'{s}.json.gz');rows+=r['stock_rows'];claims+=r['claims'];outcomes+=r['outcomes'];comparison+=r['execution_comparison'];audits+=r['audits']
 for name,data in [('stock_wise_results.csv',rows),('primary_stock_results.csv',[r for r in rows if r['path'].endswith('_NATIVE')]),('unresolved_claims.csv',claims),('entry_outcomes.csv',outcomes),('execution_comparison.csv',comparison),('path_cash_audits.csv',audits)]:csv_write(out/name,data)
 summary=dict(status='COMPLETE_CONDITIONAL_RESEARCH',manifest_sha256=h,stocks=len(manifest['symbols']),primary_rows=sum(r['path'].endswith('_NATIVE') for r in rows),all_path_rows=len(rows),claim_rows=len(claims),all_source_and_strategy_pins_preserved=True,elapsed_seconds=round(time.monotonic()-start,1),same_signal_and_entry_rules=True,old_only_entries=sum(r['old_only_entries'] for r in comparison),new_only_entries=sum(r['new_only_entries'] for r in comparison),common_closed_trades=sum(r['common_closed_trades'] for r in comparison),same_price_quantity_and_gross_for_common_trades=True,fee_schedule='VERIFIED_CURRENT_CONSTANT_SCENARIO_NOT_HISTORICAL_BILLS',frontend_changes=False,live_orders=False)
 atomic_json(out/'summary.json',summary);print(json.dumps(summary),flush=True);return summary
