#!/usr/bin/env python3
"""Independent session-gate and closed-trade replay; does not import execution code."""
import argparse,csv,gzip,hashlib,json,multiprocessing
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime,timedelta
from decimal import Decimal as D,ROUND_CEILING,ROUND_FLOOR,ROUND_HALF_UP
from itertools import groupby
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def fees(q,p,side,a):
 v=q*p;rd=lambda n:n.quantize(D('.01'),rounding=ROUND_HALF_UP);b=rd(min(v*D(a['brokerage_fraction']),D(a['brokerage_cap_per_order'])));e=rd(v*D(a['nse_transaction_fraction']));s=rd(v*D(a['sebi_fraction']))
 parts=dict(brokerage=b,exchange=e,sebi=s,stt=rd(v*D(a['stt_sell_fraction'])) if side=='sell' else D(0),stamp=rd(v*D(a['stamp_buy_fraction'])) if side=='buy' else D(0),gst=rd((b+e+s)*D(a['gst_fraction'])))
 return {k:str(x) for k,x in parts.items()},sum(parts.values(),D(0))
def mprice(p,side,c):
 tick=D(c['tick']);return (p*(1+D(c['slippage_fraction']) if side=='buy' else 1-D(c['slippage_fraction']))/tick).to_integral_value(rounding=ROUND_CEILING if side=='buy' else ROUND_FLOOR)*tick
def job(args):
 symbol,folder,version,raw_entry,member,c,a=args;folder=Path(folder);stock=folder/'stocks'/symbol;summary=load(stock/'summary.json');version=Path(version)
 with gzip.open(ROOT/raw_entry['path'],'rt') as f:raw=json.load(f)
 nse={r['session']:r for e in raw['episodes'] for r in e['rows']};assessment=load(version/'stocks'/symbol/'assessment.json');differences=load(version/'stocks'/symbol/'basis_differences.json');bad={r['session'] for r in differences}|{r['session'] for r in assessment['known_collection_flags'] if r['code']=='DAILY_INTRADAY_RANGE_DIFFERENCE_REVIEW'};sources={str(t['id']):t['sha'] for t in assessment['source_tasks'] if t['interval']=='5minute'}
 trades=defaultdict(list)
 with gzip.open(stock/'trades.jsonl.gz','rt') as f:
  for line in f:
   t=json.loads(line);trades[t['session']].append(t)
 with gzip.open(stock/'sessions.jsonl.gz','rt') as f:diagnostics={r['session']:r for r in map(json.loads,f)}
 statecounts=Counter();total_rows=total_trades=admitted=0;pathstate={r['path']:dict(equity=D(c['initial_cash']),fees=D(0),gains=D(0),losses=D(0),count=0,long=0,short=0,last_exit=None) for r in summary['results']};entry_checked=0;locked_by_day=defaultdict(list)
 for stat in summary['results']:
  if stat['unresolved_claim']:locked_by_day[stat['unresolved_claim']['session']].append(stat)
 def check_entry(t,rows,bytime,closes,idx,st):
  nonlocal entry_checked
  e=t['entry'];i=idx[e['timestamp']];r=rows[i];q=t['quantity'];direction=t['direction'];side='buy' if direction=='LONG' else 'sell';p=D(e['price']);previous=rows[i-1]
  assert e['side']==side and e['timestamp'][11:16]<=c['last_entry'] and i>c['slow']
  assert e['signal_bar_start']==previous['timestamp'] and e['signal_available_at']==e['timestamp']
  j=i-1;fast=c['fast'];slow=c['slow'];diff=sum(closes[j-fast+1:j+1])*slow-sum(closes[j-slow+1:j+1])*fast;prior=sum(closes[j-fast:j])*slow-sum(closes[j-slow:j])*fast
  assert prior<=0<diff if direction=='LONG' else prior>=0>diff
  assert q==int((min(st['equity'],D(c['allocation_notional']))/mprice(D(previous['close']),side,c)).to_integral_value(rounding=ROUND_FLOOR))
  assert q<=int(D(previous['volume'])*D(c['entry_volume_fraction'])) and q>0
  assert int(previous['volume'])==e['prior_volume'] and D(previous['close'])==D(e['prior_close'])
  assert D(e['quote'])==D(r['open']) and p==mprice(D(r['open']),side,c) and D(r['low'])<=p<=D(r['high']) and D(r['volume'])>0 and D(r['high'])>D(r['low'])
  assert str(e['source_task_id'])==str(r['source_task_id']) and str(e['source_row_number'])==str(r['source_row_number'])
  # Closed ledgers inline the payload SHA. Open unresolved claims retain the
  # task/row reference and resolve the same SHA through the pinned assessment.
  if 'exit' in t:assert e['source_sha256']==sources[str(r['source_task_id'])]
  else:assert t['reason']=='MANDATORY_EXIT_UNFILLABLE_NO_OVERNIGHT_ASSUMPTION' and len(sources[str(r['source_task_id'])])==64
  components,fee=fees(q,p,side,a);assert e['costs']['components']==components and D(e['costs']['total'])==fee
  assert q*p+fee<=min(st['equity'],D(c['allocation_notional']))
  tick=D(c['tick']);rounding=ROUND_CEILING if direction=='LONG' else ROUND_FLOOR;stop=((p*(1-D(c['stop_fraction']) if direction=='LONG' else 1+D(c['stop_fraction'])))/tick).to_integral_value(rounding=rounding)*tick;target=((p*(1+D(c['target_fraction']) if direction=='LONG' else 1-D(c['target_fraction'])))/tick).to_integral_value(rounding=rounding)*tick
  assert D(e['stop'])==stop and D(e['target'])==target
  if st['last_exit']:assert st['last_exit']<e['timestamp']
  entry_checked+=1;return p,fee,stop,target
 entrypath=version/'stocks'/symbol/'5minute_usable.csv.gz'
 with gzip.open(entrypath,'rt',newline='') as f:
  for day,group in groupby(csv.DictReader(f),lambda r:r['timestamp'][:10]):
   rows=list(group)
   if not c['start']<=day<=c['end']:continue
   total_rows+=len(rows)
   if member['Series']!='EQ':state='CURRENT_SERIES_'+member['Series']+'_INTRADAY_BLOCKED'
   elif c['eligibility_policy']=='STRICT_RECORDED':state='NO_DATED_HISTORICAL_ELIGIBILITY_EVIDENCE'
   else:
    assert len(rows)==75
    first=datetime.fromisoformat(rows[0]['timestamp']);assert first.strftime('%H:%M')=='09:15' and first.utcoffset()==timedelta(hours=5,minutes=30)
    for i,row in enumerate(rows):assert datetime.fromisoformat(row['timestamp'])==first+timedelta(minutes=5*i)
    n=nse.get(day)
    if n is None:state='NO_PREPARED_RAW_NSE_SESSION'
    elif day in bad:state='KNOWN_DAILY_INTRADAY_BASIS_DISCREPANCY'
    else:
     v=n['native_values'];ohl=[D(rows[0]['open']),max(D(r['high']) for r in rows),min(D(r['low']) for r in rows)]
     state='RAW_NSE_OHL_BASIS_UNRECONCILED' if any(abs(x-D(v[k]))>D('.05') for x,k in zip(ohl,['open','high','low'])) else 'CONDITIONAL_OHL_ANCHORED_PRICE_HYPOTHESIS_NOT_CERTIFIED'
   diag=diagnostics.pop(day);assert state==diag['state'],(symbol,day,state,diag['state']);statecounts[state]+=1
   if state.startswith('CONDITIONAL_'):admitted+=1
   if day not in trades and day not in locked_by_day:continue
   assert state.startswith('CONDITIONAL_');idx={r['timestamp']:i for i,r in enumerate(rows)};bytime={r['timestamp']:r for r in rows};closes=[D(r['close']) for r in rows]
   for t in sorted(trades.pop(day,[]),key=lambda t:(t['book'],t['branch'],t['entry']['timestamp'])):
    path=t['book']+'_'+t['branch'];st=pathstate[path];p,fee,stop,target=check_entry(t,rows,bytime,closes,idx,st);x=t['exit'];r=bytime[x['timestamp']];direction=t['direction'];q=t['quantity'];side='sell' if direction=='LONG' else 'buy';ep=D(x['price']);quote=D(x['quote']);reason=x['reason']
    assert x['side']==side and t['entry']['timestamp']<=x['timestamp'] and x['timestamp'][11:16]<=c['flatten'] and D(r['volume'])>0 and D(r['high'])>D(r['low'])
    assert t['entry']['timestamp'][:10]==x['timestamp'][:10]==day
    if 'TARGET_LIMIT' in reason:
     assert ep==quote==target
     if reason.startswith('OPEN'):assert D(r['open'])>target if direction=='LONG' else D(r['open'])<target
     else:assert D(r['high'])>target if direction=='LONG' else D(r['low'])<target
     if t['branch']=='STOP_FIRST' and reason.startswith('INTRABAR'):assert D(r['low'])>stop if direction=='LONG' else D(r['high'])<stop
    else:
     assert ep==mprice(quote,side,c)
     if reason=='INTRABAR_STOP':
      assert quote==stop and (D(r['low'])<=stop if direction=='LONG' else D(r['high'])>=stop)
      if t['branch']=='TARGET_FIRST':assert D(r['high'])<=target if direction=='LONG' else D(r['low'])>=target
     else:assert quote==D(r['open'])
     if reason=='SCHEDULED_MANUAL_FLATTEN':assert x['timestamp'][11:16]==c['flatten']
     if reason=='OPEN_GAP_STOP':assert quote<=stop if direction=='LONG' else quote>=stop
    assert str(x['source_task_id'])==str(r['source_task_id']) and str(x['source_row_number'])==str(r['source_row_number']) and x['source_sha256']==sources[str(r['source_task_id'])]
    components,exitfee=fees(q,ep,side,a);assert components==x['costs']['components'] and exitfee==D(x['costs']['total']);gross=q*(ep-p)*(1 if direction=='LONG' else -1);net=gross-fee-exitfee
    assert net==D(t['net_pnl']) and gross==D(t['gross_pnl']) and fee+exitfee==D(t['costs']);st['equity']+=net;st['fees']+=fee+exitfee;st['gains']+=max(net,D(0));st['losses']+=max(-net,D(0));st['count']+=1;st[direction.lower()]+=1;st['last_exit']=x['timestamp'];assert st['equity']==D(t['equity_after']);total_trades+=1
   for stat in locked_by_day.pop(day,[]):
    lock=stat['unresolved_claim'];st=pathstate[stat['path']];p,fee,_,_=check_entry(lock,rows,bytime,closes,idx,st);r=bytime[lock['timestamp']];assert D(r['volume'])==0 or D(r['high'])==D(r['low']);assert lock['timestamp'][11:16]==c['flatten'];st['equity']-=p*lock['quantity']+fee;st['fees']+=fee;st['last_exit']=lock['timestamp'];assert stat['ending_equity'] is None
 assert not diagnostics and not trades and not locked_by_day
 assert dict(statecounts)==summary['session_states'] and admitted==summary['conditional_basis_sessions']
 for stat in summary['results']:
  st=pathstate[stat['path']];assert st['equity']==D(stat['ending_cash']) and st['fees']==D(stat['model_costs']) and st['count']==stat['closed_trades'] and st['long']==stat['long_trades'] and st['short']==stat['short_trades']
  assert st['gains']-st['losses']==D(stat['closed_net_pnl'])
  if st['losses']:assert D(stat['individual_stock_profit_factor'])==st['gains']/st['losses']
  if stat['unresolved_claim']:assert stat['status']=='UNRESOLVED_EXECUTION'
 return dict(symbol=symbol,status='PASS',rows_checked=total_rows,sessions_checked=sum(statecounts.values()),admitted_sessions=admitted,trades_replayed=total_trades,entries_checked=entry_checked,locked_paths=sum(r['unresolved_claim'] is not None for r in summary['results']))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run-id',required=True);ap.add_argument('--run-root',default='outputs/intraday-engine-20261227/runs');ap.add_argument('--output',default='outputs/intraday-engine-20261227/independent_verification.json');a=ap.parse_args();folder=ROOT/a.run_root/a.run_id;manifest=load(folder/'manifest.json');assert hashlib.sha256(json.dumps(manifest,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()==a.run_id
 for p,h in manifest['pins'].items():assert sha(p)==h,p
 for p,h in load(folder/'artifacts.json').items():assert sha(folder/p)==h,p
 five=next(Path(p) for p in manifest['pins'] if p.endswith('/5minute_profile.json'));version=five.parent;rawpath=next(Path(p) for p,h in manifest['pins'].items() if h==manifest['raw_profile_sha256']);raw=load(rawpath);profile=load(five);anchor=load(ROOT/'config/intraday_cost_anchor_v1.json');args=[]
 for s in manifest['symbols']:
  member=load(version/profile['symbols'][s]['assessment'])['member'];args.append((s,str(folder),str(version),raw['symbols'][s],member,manifest['spec'],anchor))
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:results=list(pool.map(job,args,chunksize=1))
 report=dict(status='PASS',run_id=a.run_id,symbols=len(results),total_rows_checked=sum(r['rows_checked'] for r in results),sessions_checked=sum(r['sessions_checked'] for r in results),conditional_admitted_sessions=sum(r['admitted_sessions'] for r in results),closed_trades_replayed=sum(r['trades_replayed'] for r in results),entries_checked=sum(r['entries_checked'] for r in results),locked_paths=sum(r['locked_paths'] for r in results),scope='ALL_SESSION_GATES_AND_ALL_RECORDED_TRADES_REPLAYED_NOT_SECOND_STRATEGY_RESIMULATION',strict_historical_certification=False,stocks=results)
 p=ROOT/a.output;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='stocks'},indent=2))
if __name__=='__main__':main()
