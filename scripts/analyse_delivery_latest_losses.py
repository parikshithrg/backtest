#!/usr/bin/env python3
"""Read-only diagnostics of frozen corrected-cost delivery ledgers; no engine imports."""
from pathlib import Path
from decimal import Decimal as D, localcontext
from collections import defaultdict, Counter
from concurrent.futures import ProcessPoolExecutor
import csv, gzip, hashlib, json, statistics, shutil, time, multiprocessing
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/delivery-latest-losses-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def writecsv(p,rs):
 fields=sorted(set().union(*(r.keys() for r in rs))) if rs else []
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(rs)
def flag(n):return 'NO_CLOSED_TRADES' if n==0 else '1_TO4' if n<5 else '5_TO9' if n<10 else '10_TO19' if n<20 else '20_PLUS'
def group_reason(r):return 'STOP' if 'stop' in r else 'TARGET' if 'target' in r else 'TREND' if r=='SMA_sticky_exit' else 'OTHER'
def aggregate(ts,ps=()):
 n=len(ts);net=sum((D(t['net_pnl']) for t in ts),D(0));g=sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])>0),D(0));l=-sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])<0),D(0))
 def total(k):return sum((D(t[k]) for t in ts),D(0))
 win=[t for t in ts if D(t['net_pnl'])>0];lose=[t for t in ts if D(t['net_pnl'])<0];st=[t for t in ts if t['exit_group']=='STOP'];ct=Counter(p['outcome'] for p in ps)
 res=dict(closed_trades=n,sample_flag=flag(n),filled_entries=n+len(ps),open_entries=ct['OPEN_AT_RETAINED_END'],unresolved_entries=ct['UNRESOLVED_BOUNDARY'],net_pnl=str(net),PF=str(g/l) if l else 'INF' if g else '',net_winners=len(win),net_losers=len(lose),net_flats=n-len(win)-len(lose),net_win_pct=str(D(100)*len(win)/n) if n else '',mean_net_R=str(total('net_R')/n) if n else '',mean_gross_R=str(total('gross_R')/n) if n else '',mean_charge_R=str(total('charge_R')/n) if n else '',sum_net_R=str(total('net_R')),sum_gross_R=str(total('gross_R')),sum_charge_R=str(total('charge_R')),avg_net_winner_R=str(sum((D(t['net_R']) for t in win),D(0))/len(win)) if win else '',avg_net_loser_R=str(sum((D(t['net_R']) for t in lose),D(0))/len(lose)) if lose else '',gross_winners_turned_net_losses=sum(D(t['gross_pnl'])>0>D(t['net_pnl']) for t in ts),stops=len(st),targets=sum(t['exit_group']=='TARGET' for t in ts),trend_exits=sum(t['exit_group']=='TREND' for t in ts),fast_stops=sum(int(t['holding_observations'])<=5 for t in st),opening_gap_stops=sum(t['exit_reason']=='opening_gap_stop' for t in ts),pending_stop_markets=sum(t['exit_reason']=='pending_stop_market' for t in ts),gross_losers=sum(D(t['gross_pnl'])<0 for t in ts))
 return res

def worker(args):
 sym,plan=args;src=ROOT/plan['source']/'stocks'/f'{sym}.json.gz';assert sha(src)==plan['pins'][str(src.relative_to(ROOT))];d=json.loads(gzip.decompress(src.read_bytes()));tr=[];pending=[];period=[];years=[];breaks=[]
 with localcontext() as ctx:
  ctx.prec=60
  for cost in plan['costs']:
   path=cost+'_STOP_FIRST_NATIVE';ts=[]
   for ep in d['details']['SETUP_'+cost]:
    for t in ep['paths'][path]['trades']:
     en=t['entry'];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));assert risk>0
     admission=en.get('setup_admission',{})
     r=dict(symbol=sym,cost=cost,episode_id=ep['episode_id'],entry=en['session'],exit=t['exit']['session'],exit_reason=t['exit']['reason'],exit_group=group_reason(t['exit']['reason']),net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],charges=t['model_costs'],gross_R=str(D(t['gross_pnl'])/risk),charge_R=str(D(t['model_costs'])/risk),net_R=str(D(t['net_pnl'])/risk),initial_risk=str(risk),holding_observations=t['holding_observations'],holding_calendar_days=t['holding_calendar_days'],same_day=t['same_day_exit'],source_flags=json.dumps(d['source_flags']),stock_return=admission.get('stock_return',''),peer_return=admission.get('peer_return',''))
     assert D(r['gross_pnl'])-D(r['charges'])==D(r['net_pnl']);ts.append(r)
   ps=[dict(symbol=sym,cost=cost,**{k:o[k] for k in ['entry','exit','outcome','episode_id']}) for o in d['outcomes'] if o['book']=='SETUP' and o['path']==path and not o['exit']];pending+=ps;tr+=ts
   scopes=list(plan['periods'].items())+[(f'YEAR_{y}',[f'{y}-01-01',f'{y}-12-31']) for y in range(2000,2027)]
   for name,(start,end) in scopes:
    tt=[t for t in ts if start<=t['entry']<=end];pp=[p for p in ps if start<=p['entry']<=end];row=dict(symbol=sym,cost=cost,period=name,**aggregate(tt,pp),source_flags=json.dumps(d['source_flags']))
    (years if name.startswith('YEAR_') else period).append(row)
    if name in ['PRIOR_2020_2023','LATEST_2024_2026','MATURE_2024_2025']:
     dimensions={'exit_group':lambda t:t['exit_group'],'exit_reason':lambda t:t['exit_reason'],'duration_band':lambda t:'0_TO5' if int(t['holding_observations'])<=5 else '6_TO20' if int(t['holding_observations'])<=20 else '21_PLUS'}
     for dim,key in dimensions.items():
      groups=defaultdict(list)
      for t in tt:groups[key(t)].append(t)
      for value,gg in groups.items():breaks.append(dict(symbol=sym,cost=cost,period=name,dimension=dim,group=value,**aggregate(gg)))
 return tr,pending,period,years,breaks

def main():
 start=time.time();plan=json.loads((OUT/'analysis_plan.json').read_text())
 for p,h in plan['pins'].items():assert sha(ROOT/p)==h,p
 shutil.copy2(Path(__file__),OUT/'executed_analysis.py');symbols=sorted(p.stem.replace('.json','') for p in (ROOT/plan['source']/'stocks').glob('*.gz'));assert len(symbols)==500
 tr=[];pending=[];period=[];years=[];breaks=[]
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context("fork")) as ex:
  for a,b,c,d,e in ex.map(worker,[(s,plan) for s in symbols]):tr+=a;pending+=b;period+=c;years+=d;breaks+=e
 with localcontext() as ctx:
  ctx.prec=60
  lookup={(r['symbol'],r['cost'],r['period']):r for r in period};cards=[];matched=[]
  for sym in symbols:
   card={'symbol':sym};findings=[]
   for cost in plan['costs']:
    for name in plan['periods']:
     r=lookup[sym,cost,name]
     for k,v in r.items():
      if k not in ['symbol','cost','period','source_flags']:card[cost.lower()+'_'+name.lower()+'_'+k]=v
    a,b=lookup[sym,cost,'PRIOR_2020_2023'],lookup[sym,cost,'LATEST_2024_2026'];both=int(a['closed_trades'])>0 and int(b['closed_trades'])>0
    state='NO_BOTH_PERIOD_EVIDENCE' if not both else ('PROFIT' if D(a['net_pnl'])>0 else 'NONPROFIT')+'_TO_'+('PROFIT' if D(b['net_pnl'])>0 else 'NONPROFIT')
    card[cost.lower()+'_prior_latest_transition']=state
    if both:matched.append(dict(symbol=sym,cost=cost,prior_closed=a['closed_trades'],latest_closed=b['closed_trades'],prior_mean_net_R=a['mean_net_R'],latest_mean_net_R=b['mean_net_R'],change_in_stock_mean_R=str(D(b['mean_net_R'])-D(a['mean_net_R'])),transition=state,prior_PF=a['PF'],latest_PF=b['PF'],source_flags=a['source_flags']))
    if int(b['closed_trades'])<5:findings.append(cost+':LATEST_FEWER_THAN5_CLOSED' if int(b['closed_trades']) else cost+':LATEST_NO_CLOSED_EVIDENCE')
    if b['mean_gross_R'] and D(b['mean_gross_R'])<0:findings.append(cost+':LATEST_NEGATIVE_BEFORE_CHARGES_AFTER_FILLS')
    elif b['mean_net_R'] and D(b['mean_net_R'])<0:findings.append(cost+':CHARGES_ERASE_POSITIVE_GROSS_MEAN')
    if int(b['open_entries']) or int(b['unresolved_entries']):findings.append(cost+':LATEST_INCOMPLETE_OUTCOMES')
   card['findings']=' | '.join(findings);card['all_samples_below20']=all(int(lookup[sym,c,'FULL']['closed_trades'])<20 for c in plan['costs']);card['source_flags']=lookup[sym,'CENTRAL','FULL']['source_flags'];cards.append(card)
  sums=[];ysums=[];breaksums=[]
  for cost in plan['costs']:
   for name,bounds in list(plan['periods'].items())+[(f'YEAR_{y}',[f'{y}-01-01',f'{y}-12-31']) for y in range(2000,2027)]:
    tt=[t for t in tr if t['cost']==cost and bounds[0]<=t['entry']<=bounds[1]];pp=[p for p in pending if p['cost']==cost and bounds[0]<=p['entry']<=bounds[1]];rows=[r for r in (years if name.startswith('YEAR_') else period) if r['cost']==cost and r['period']==name];active=[r for r in rows if int(r['closed_trades'])];st=aggregate(tt,pp);st.pop('PF') # no universe pooled PF
    row=dict(cost=cost,period=name,stocks_with_closed=len(active),stocks_net_profitable=sum(D(r['net_pnl'])>0 for r in active),stocks_fewer5=sum(int(r['closed_trades'])<5 for r in active),stocks_atleast5=sum(int(r['closed_trades'])>=5 for r in active),median_stock_mean_net_R=str(statistics.median(D(r['mean_net_R']) for r in active)) if active else '',**st)
    (ysums if name.startswith('YEAR_') else sums).append(row)
    if name in ['PRIOR_2020_2023','LATEST_2024_2026','MATURE_2024_2025']:
     for dim,key in [('exit_group',lambda t:t['exit_group']),('exit_reason',lambda t:t['exit_reason']),('duration_band',lambda t:'0_TO5' if int(t['holding_observations'])<=5 else '6_TO20' if int(t['holding_observations'])<=20 else '21_PLUS')]:
      groups=defaultdict(list)
      for t in tt:groups[key(t)].append(t)
      for value,gg in sorted(groups.items()):
       st=aggregate(gg);st.pop('PF');breaksums.append(dict(cost=cost,period=name,dimension=dim,group=value,**st))
  pairs=[]
  for cost in plan['costs']:
   ms=[r for r in matched if r['cost']==cost];ct=Counter(r['transition'] for r in ms)
   pairs.append(dict(cost=cost,matched_stocks=len(ms),mean_stock_change_R=str(sum((D(r['change_in_stock_mean_R']) for r in ms),D(0))/len(ms)),median_stock_change_R=str(statistics.median(D(r['change_in_stock_mean_R']) for r in ms)),stocks_worse=sum(D(r['change_in_stock_mean_R'])<0 for r in ms),stocks_better=sum(D(r['change_in_stock_mean_R'])>0 for r in ms),transitions=dict(ct)))
 for fn,rs in [('trade_diagnostics.csv',tr),('pending_entries.csv',pending),('stock_periods.csv',period),('stock_yearly.csv',years),('stock_findings.csv',cards),('matched_stock_changes.csv',matched),('period_summary.csv',sums),('yearly_summary.csv',ysums),('stock_failure_breakdown.csv',breaks),('failure_breakdown.csv',breaksums)]:writecsv(OUT/fn,rs)
 writecsv(OUT/'latest_losing_trades.csv',[t for t in tr if t['entry']>='2024-01-01' and D(t['net_pnl'])<0])
 latest=sorted([r for r in period if r['period']=='LATEST_2024_2026' and r['cost']=='CENTRAL' and D(r['net_pnl'])<0],key=lambda r:(D(r['net_pnl']),r['symbol']));writecsv(OUT/'latest_loss_stocks.csv',latest)
 for p,h in plan['pins'].items():assert sha(ROOT/p)==h,p
 summary=dict(status='COMPLETE_WITH_SMALL_SAMPLE_AND_SOURCE_FLAGS',stocks=500,source_pins_preserved=len(plan['pins']),period_summary=sums,yearly_summary=[r for r in ysums if int(r['period'][5:])>=2020],matched_comparison=pairs,engine_rerun=False,rules_changed=False,frontend_changed=False,elapsed_seconds=round(time.time()-start,2),validated_edge=False)
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(OUT/'execution_manifest.json').write_text(json.dumps(dict(plan_sha256=sha(OUT/'analysis_plan.json'),executed_code_sha256=sha(OUT/'executed_analysis.py'),workers=4,source_pins_preserved=len(plan['pins'])),indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ['period_summary','yearly_summary']}))
if __name__=='__main__':main()
