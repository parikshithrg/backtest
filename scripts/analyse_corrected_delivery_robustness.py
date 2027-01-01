#!/usr/bin/env python3
"""Read-only stock-wise stress, time-cohort and single-winner diagnostics."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
import argparse,csv,gzip,hashlib,json,multiprocessing,statistics,time
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gz(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def sample_flag(n):return 'NO_CLOSED_TRADES' if n==0 else '1_TO4' if n<5 else '5_TO9' if n<10 else '10_TO19' if n<20 else '20_PLUS'
def stats(trades,pending=()):
 ps=[D(t['net_pnl']) for t in trades];rs=[]
 for t in trades:
  en=t['entry'];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));assert risk>0;rs.append(D(t['net_pnl'])/risk)
 gains=sum((p for p in ps if p>0),D(0));losses=-sum((p for p in ps if p<0),D(0));net=gains-losses;best=max(ps) if ps else None;remaining=list(ps)
 if remaining:remaining.remove(best)
 rg=sum((p for p in remaining if p>0),D(0));rl=-sum((p for p in remaining if p<0),D(0));c=Counter(p['outcome'] for p in pending)
 return dict(closed_trades=len(ps),filled_entries=len(ps)+len(pending),sample_flag=sample_flag(len(ps)),PF=str(gains/losses) if losses else 'INF' if gains else '',net_pnl=str(net),mean_net_R=str(sum(rs,D(0))/len(rs)) if rs else '',sum_net_R=str(sum(rs,D(0))),closed_profit=bool(ps) and net>0,positive_mean_R=bool(rs) and sum(rs,D(0))>0,net_profit_R_disagreement=bool(ps) and (net>0)!=(sum(rs,D(0))>0),winning_trades=sum(p>0 for p in ps),losing_trades=sum(p<0 for p in ps),no_closed_loss=bool(ps) and not losses,largest_net_winner=str(max(best,D(0))) if ps else '',net_after_omitting_best=str(net-best) if ps else '',closed_after_omitting_best=max(0,len(ps)-1),PF_after_omitting_best=str(rg/rl) if rl else 'INF' if rg else '',positive_after_omitting_best=bool(remaining) and sum(remaining,D(0))>0,largest_winner_share_of_gains=str(max(best,D(0))/gains) if gains else '',largest_winner_over_net_profit=str(best/net) if ps and net>0 else '',open_entries=c['OPEN_AT_RETAINED_END'],unresolved_entries=c['UNRESOLVED_BOUNDARY'])
def pair_flags(c,h):
 both=c['closed_profit'] and h['closed_profit'];claims=c['unresolved_entries']+h['unresolved_entries'];opens=c['open_entries']+h['open_entries']
 return dict(profit_both=both,no_known_boundary_claims=claims==0,profit_both_without_boundary_claim=both and claims==0,profit_both_without_boundary_or_open=both and claims==0 and opens==0,central_profit_lost_under_heavy=c['closed_profit'] and h['closed_trades']>0 and not h['closed_profit'],heavy_only_profit=h['closed_profit'] and c['closed_trades']>0 and not c['closed_profit'],no_heavy_closed_evidence=h['closed_trades']==0,positive_after_best_omitted_both=c['positive_after_omitting_best'] and h['positive_after_omitting_best'],both_mean_R_positive=c['positive_mean_R'] and h['positive_mean_R'],minimum_closed_trades=min(c['closed_trades'],h['closed_trades']))
def later_stable(period_pairs):return bool(period_pairs) and all(p['profit_both'] for p in period_pairs)
def writecsv(p,rows):
 fields=sorted(set().union(*(r.keys() for r in rows))) if rows else []
 with Path(p).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:json.dumps(v) if isinstance(v,(list,dict)) else '' if v is None else v for k,v in row.items()})
def close(a,b):
 a,b=D(str(a)),D(str(b));assert abs(a-b)<=D('1e-40')*max(D(1),abs(a),abs(b)),(a,b)
def worker(args):
 root,source,symbol,h,periods,latest=args;root=Path(root);p=root/source/'stocks'/f'{symbol}.json.gz';assert sha(p)==h;data=gz(p);scenarios={};rows=[];yearly=[];rmodels={};counts=Counter();states={};decisions=Counter()
 with localcontext() as ctx:
  ctx.prec=60
  for cost in ['CENTRAL','HEAVY']:
   path=cost+'_STOP_FIRST_NATIVE';eps=data['details']['SETUP_'+cost];ts=[t for e in eps for t in e['paths'][path]['trades']];pp=[o for o in data['outcomes'] if o['book']=='SETUP' and o['path']==path and not o['exit']];original=next(r for r in data['stock_rows'] if r['book']=='SETUP' and r['path']==path);s=stats(ts,pp)
   assert s['closed_trades']==original['closed_trades'] and s['filled_entries']==original['filled_entries'];close(s['net_pnl'],original['closed_net_pnl'])
   if s['PF'] not in ('','INF'):close(s['PF'],original['individual_stock_profit_factor'])
   if ts:close(s['mean_net_R'],original['net_expectancy_R'])
   assert s['unresolved_entries']==original['unresolved_boundary_claims'] and s['open_entries']==original['terminal_open_entries'];scenarios[cost]={'ALL':s};states[cost]=original['status']
   periods_plus=dict(periods,LATEST_2024_2026=latest)
   for label,(start,end) in periods_plus.items():
    t=[x for x in ts if start<=x['entry']['session']<=end];pend=[x for x in pp if start<=x['entry']<=end];r=stats(t,pend);scenarios[cost][label]=r;rows.append(dict(symbol=symbol,cost=cost,entry_cohort=label,partition_cohort=label in periods,**r))
   for year in range(2000,2027):
    y=str(year);r=stats([t for t in ts if t['entry']['session'][:4]==y],[o for o in pp if o['entry'][:4]==y]);yearly.append(dict(symbol=symbol,cost=cost,entry_year=year,**r))
   assert sum(scenarios[cost][label]['closed_trades'] for label in periods)==s['closed_trades'];assert sum(scenarios[cost][label]['filled_entries'] for label in periods)==s['filled_entries'];close(sum((D(scenarios[cost][label]['net_pnl']) for label in periods),D(0)),s['net_pnl'])
   entries={}
   for ep in eps:
    for t in ep['paths'][path]['trades']:entries[(ep['episode_id'],t['entry']['session'])]=dict(outcome=t['exit']['reason'],exit=t['exit']['session'],net_pnl=t['net_pnl'])
    if ep['paths'][path]['ending_position']:
     en=ep['paths'][path]['ending_position']['entry'];entries[(ep['episode_id'],en['session'])]=dict(outcome='UNRESOLVED_OR_OPEN',exit='',net_pnl='')
   rmodels[cost]=entries
   for d in data['decisions']:
    if d['book']=='SETUP' and d['path']==path:decisions[d['reason']]+=1
  pairs={period:pair_flags(scenarios['CENTRAL'][period],scenarios['HEAVY'][period]) for period in scenarios['CENTRAL']};c,h=scenarios['CENTRAL']['ALL'],scenarios['HEAVY']['ALL'];full=pairs['ALL'];later_names=['LATER_2016_2019','RECENT_2020_2026'];lat=[pairs[x] for x in later_names];lt=pairs['LATEST_2024_2026'];flags=[]
  if c['sample_flag']!='20_PLUS' or h['sample_flag']!='20_PLUS':flags.append('FEWER_THAN20_CLOSED_SETUP_TRADES')
  if c['closed_trades']<5 or h['closed_trades']<5:flags.append('ONE_OR_BOTH_FULL_SAMPLES_BELOW5')
  if c['no_closed_loss'] or h['no_closed_loss']:flags.append('NO_CLOSED_LOSS_IS_NOT_INFINITE_EDGE')
  if not full['no_known_boundary_claims']:flags.append('KNOWN_HELD_BOUNDARY_CLAIMS')
  if c['open_entries'] or h['open_entries']:flags.append('OPEN_AT_DATA_END')
  if full['profit_both'] and not full['positive_after_best_omitted_both']:flags.append('CLOSED_PROFIT_DEPENDS_ON_BEST_SINGLE_WINNER_IN_AT_LEAST_ONE_CASE')
  if any(scenarios[cost][period]['closed_trades']==0 for cost in scenarios for period in later_names):flags.append('MISSING_CLOSED_TRADE_EVIDENCE_IN_A_LATER_COHORT')
  if any(scenarios[cost][period]['closed_trades']<5 for cost in scenarios for period in later_names):flags.append('A_LATER_COHORT_SAMPLE_BELOW5')
  recent_equals_full=all(scenarios[x]['ALL']['closed_trades']==scenarios[x]['RECENT_2020_2026']['closed_trades'] for x in scenarios)
  if recent_equals_full and c['closed_trades']:flags.append('RECENT_COHORT_REUSES_ENTIRE_AVAILABLE_CLOSED_SAMPLE')
  if full['profit_both'] and not lt['profit_both']:flags.append('FULL_PROFIT_NOT_REPEATED_OR_NOT_OBSERVED_IN_LATEST3_YEARS')
  if c['net_profit_R_disagreement'] or h['net_profit_R_disagreement']:flags.append('NET_PNL_AND_MEAN_R_SIGNS_DIFFER')
  row=dict(symbol=symbol,central_status=states['CENTRAL'],heavy_status=states['HEAVY'],**full,both_later_cohorts_profitable= later_stable(lat),both_later_cohorts_profitable_no_boundary= later_stable(lat) and all(p['no_known_boundary_claims'] for p in lat),full_and_both_later_profitable_no_boundary=full['profit_both_without_boundary_claim'] and later_stable(lat) and all(p['no_known_boundary_claims'] for p in lat),latest_both_profitable=lt['profit_both'],latest_both_profitable_no_boundary=lt['profit_both_without_boundary_claim'],flags=flags,source_flags=original['data_flags'])
  for cost in scenarios:
   for period,v in scenarios[cost].items():
    prefix=cost.lower()+'_'+period.lower()+'_'
    for k,value in v.items():row[prefix+k]=value
  for cost in scenarios:
   active=[x for x in yearly if x['cost']==cost and x['closed_trades']]
   row[cost.lower()+'_active_entry_years']=len(active);row[cost.lower()+'_positive_entry_years']=sum(x['closed_profit'] for x in active)
  a,b=rmodels['CENTRAL'],rmodels['HEAVY'];common=set(a)&set(b);match=dict(symbol=symbol,common_entries=len(common),central_only_entries=len(set(a)-set(b)),heavy_only_entries=len(set(b)-set(a)),changed_exit_outcome_common=sum(a[k]['outcome']!=b[k]['outcome'] for k in common),cash_funding_rejections=decisions['INSUFFICIENT_SPENDABLE_CASH'])
  return row,rows,yearly,match

def serial(v):
 if isinstance(v,D):return str(v)
 if isinstance(v,dict):return {k:serial(x) for k,x in v.items()}
 if isinstance(v,list):return [serial(x) for x in v]
 return v

def run(out,workers=4):
 out=Path(out).resolve();plan=json.loads((out/'analysis_plan.json').read_text());src=plan['source'];snap=out/'executed_analysis.py';assert not snap.exists(),'Preserve prior completed attempt';snap.write_bytes(Path(__file__).read_bytes());codehash=sha(snap);manifest=plan|dict(analysis_code_sha256=codehash,workers=workers);(out/'execution_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');symbols=sorted(Path(p).name[:-8] for p in plan['pins'] if '/stocks/' in p);start=time.monotonic();rows=[];periods=[];years=[];matching=[]
 for p,h in plan['pins'].items():assert sha(ROOT/p)==h,p
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(worker,(str(ROOT),src,s,plan['pins'][f'{src}/stocks/{s}.json.gz'],plan['entry_cohorts'],plan['latest_diagnostic'])) for s in symbols]
  for i,f in enumerate(as_completed(fs),1):
   a,b,c,d=f.result();rows.append(a);periods+=b;years+=c;matching.append(d)
   if i%50==0:print(i,'/',len(fs),flush=True)
 rows.sort(key=lambda r:r['symbol']);periods.sort(key=lambda r:(r['symbol'],r['cost'],r['entry_cohort']));years.sort(key=lambda r:(r['symbol'],r['cost'],r['entry_year']));matching.sort(key=lambda r:r['symbol'])
 selections={'all_stock_robustness.csv':rows,'profitable_both_slippage.csv':[r for r in rows if r['profit_both_without_boundary_claim']],'profitable_both_but_boundary_flagged.csv':[r for r in rows if r['profit_both'] and not r['no_known_boundary_claims']],'full_and_later_cohorts_profitable.csv':[r for r in rows if r['full_and_both_later_profitable_no_boundary']],'full_and_latest_profitable.csv':[r for r in rows if r['profit_both_without_boundary_claim'] and r['latest_both_profitable_no_boundary']]}
 for name,data in selections.items():writecsv(out/name,serial(data))
 writecsv(out/'stock_entry_cohorts.csv',serial(periods));writecsv(out/'stock_yearly.csv',serial(years));writecsv(out/'slippage_entry_matching.csv',matching)
 cohort_summary=[]
 with localcontext() as ctx:
  ctx.prec=60
  for cost in ['CENTRAL','HEAVY']:
   for period in list(plan['entry_cohorts'])+['LATEST_2024_2026']:
    ss=[r for r in periods if r['cost']==cost and r['entry_cohort']==period];n=sum(r['closed_trades'] for r in ss);filled=sum(r['filled_entries'] for r in ss);means=[D(r['mean_net_R']) for r in ss if r['mean_net_R']]
    cohort_summary.append(dict(cost=cost,entry_cohort=period,closed_trades=n,filled_entries=filled,mean_net_R=str(sum((D(r['sum_net_R']) for r in ss),D(0))/n) if n else '',median_stock_mean_net_R=str(statistics.median(means)) if means else '',stocks_closed_profit=sum(r['closed_profit'] for r in ss),stocks_with_closed_trades=sum(r['closed_trades']>0 for r in ss),stocks_with_5plus_closed=sum(r['closed_trades']>=5 for r in ss),stocks_with_10plus_closed=sum(r['closed_trades']>=10 for r in ss),open_entries=sum(r['open_entries'] for r in ss),unresolved_entries=sum(r['unresolved_entries'] for r in ss)))
 writecsv(out/'cohort_summary.csv',cohort_summary)
 summary=dict(status='COMPLETE_READ_ONLY_ROBUSTNESS',stocks=len(rows),source_pins_preserved=len(plan['pins']),full_closed_profit_central=sum(r['central_all_closed_profit'] for r in rows),full_closed_profit_heavy=sum(r['heavy_all_closed_profit'] for r in rows),full_closed_profit_both=sum(r['profit_both'] for r in rows),full_profit_both_no_known_boundary=sum(r['profit_both_without_boundary_claim'] for r in rows),full_profit_both_no_boundary_or_open=sum(r['profit_both_without_boundary_or_open'] for r in rows),profitable_both_but_flagged=sum(r['profit_both'] and not r['no_known_boundary_claims'] for r in rows),central_profit_lost_under_heavy=sum(r['central_profit_lost_under_heavy'] for r in rows),full_profit_and_both_later_cohorts=sum(r['full_and_both_later_profitable_no_boundary'] for r in rows),full_profit_and_latest=sum(r['profit_both_without_boundary_claim'] and r['latest_both_profitable_no_boundary'] for r in rows),full_profit_both_and_best_trade_removed=sum(r['profit_both_without_boundary_claim'] and r['positive_after_best_omitted_both'] for r in rows),full_profit_and_later_and_latest_and_best_removed=sum(r['full_and_both_later_profitable_no_boundary'] and r['latest_both_profitable_no_boundary'] and r['positive_after_best_omitted_both'] for r in rows),full_survivors_atleast10_both=sum(r['profit_both_without_boundary_claim'] and r['minimum_closed_trades']>=10 for r in rows),max_central_closed=max(r['central_all_closed_trades'] for r in rows),max_heavy_closed=max(r['heavy_all_closed_trades'] for r in rows),all_small_samples=sum(r['minimum_closed_trades']<20 for r in rows),cash_funding_rejections=sum(r['cash_funding_rejections'] for r in matching),cohort_summary=cohort_summary,elapsed_seconds=round(time.monotonic()-start,1),engine_rerun=False,rules_changed=False,frontend_changed=False,validated_edge=False)
 for p,h in plan['pins'].items():assert sha(ROOT/p)==h,p
 assert sha(snap)==sha(Path(__file__))==codehash
 (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',default='outputs/delivery-corrected-robustness-v1');p.add_argument('--workers',type=int,default=4);a=p.parse_args();run(ROOT/a.out,a.workers)
