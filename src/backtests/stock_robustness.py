"""Fixed stock-wise cost/period/selection robustness; no strategy optimisation.

Calendar-year resampling preserves all trades within each sampled year and
zero-trade observed years. Pointwise descriptive intervals do not correct
selection/multiplicity, certify economic history, or prove future profitability.
"""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
from pathlib import Path
import gzip,hashlib,json,multiprocessing,random,math,time
from .individual_pf import PRIMARY,trade_stats,stock_trades,period_trades,is_screen_candidate,write_csv
from .execution_terms import context

POLICY=dict(schema='STOCK_ROBUSTNESS_V1',minimum_closed_trades=20,pf_strictly_above='1',selection_years=list(range(2016,2027)),annual_selection='EXPANDING_PAST_TRADES_ENTERED_AND_EXITED_BEFORE_JAN1',bootstrap='CALENDAR_EXIT_YEAR_CLUSTERS_WITH_ZERO_TRADE_OBSERVED_YEARS',bootstrap_replications=500,seed='FIXED_STOCK_YEAR_CLUSTER_V1',interval='POINTWISE_DEFINED_REPLICATES_2_5_TO_97_5_PERCENTILE_INCLUDES_INF',not_selection_or_multiplicity_adjusted=True,optimization=False,pristine_oos=False)
PERIODS={'development_2000_2015':('2000-01-01','2015-12-31'),'replay_2016_2019':('2016-01-01','2019-12-31'),'retrospective_2020_2026':('2020-01-01','2026-11-30')}

def exceeds_one(pf):return bool(pf) and (pf=='INF' or D(pf)>1)
def _prefix(prefix,values):return {prefix+k:v for k,v in values.items()}
def _stat(trades):
 s=trade_stats(trades)
 return dict(profit_factor=s['individual_stock_profit_factor'],pf_state=s['pf_state'],closed_trades=s['closed_trades'],closed_net_pnl=s['closed_net_pnl'],gains=s['gains'],losses=s['losses'],screen_candidate=is_screen_candidate(s))

def year_cluster_interval(trades,observed_years,*,symbol,arm,replications=500):
 years=sorted(set(int(y) for y in observed_years));buckets={y:[0,0] for y in years}
 for t in trades:
  year=int(t['exit']['session'][:4]);buckets.setdefault(year,[0,0]);p=D(t['net_pnl']);cents=int(p*100)
  if p!=D(cents)/100:raise ValueError('Whole-cent P&L required for exact resampling')
  buckets[year][0]+=max(cents,0);buckets[year][1]+=max(-cents,0)
 years=sorted(buckets);seed=int.from_bytes(hashlib.sha256(f'{POLICY["seed"]}|{symbol}|{arm}'.encode()).digest()[:8],'big');rng=random.Random(seed)
 defined=[];undefined=no_loss=above=0
 if years:
  for _ in range(replications):
   gains=losses=0
   for y in rng.choices(years,k=len(years)):
    a,b=buckets[y];gains+=a;losses+=b
   if losses:pf=D(gains)/D(losses);defined.append(pf);above+=pf>1
   elif gains:defined.append(D('Infinity'));no_loss+=1;above+=1
   else:undefined+=1
 def q(p):
  if not defined:return ''
  ordered=sorted(defined);v=ordered[min(len(ordered)-1,max(0,math.ceil(p*len(ordered))-1))]
  return 'INF' if v.is_infinite() else str(v)
 return dict(year_clusters=len(years),years_with_closed_trades=sum(any(v) for v in buckets.values()),zero_trade_observed_years=sum(not any(v) for v in buckets.values()),bootstrap_replications=replications if years else 0,bootstrap_defined_replicates=len(defined),bootstrap_undefined_replicates=undefined,bootstrap_no_loss_replicates=no_loss,bootstrap_pf_q025=q(.025),bootstrap_pf_q975=q(.975),bootstrap_fraction_pf_above_1_defined=str(D(above)/len(defined)) if defined else '',bootstrap_pointwise_not_postselection=True,bootstrap_few_year_clusters=len(years)<10)

def annual_selection(trades,*,symbol,arm):
 rows=[]
 for year in POLICY['selection_years']:
  cutoff=f'{year}-01-01';end=f'{year}-12-31' if year<2026 else '2026-11-30'
  training=[t for t in trades if '2000-01-01'<=t['entry']['session']<=t['exit']['session']<cutoff]
  train=_stat(training);later=_stat(period_trades(trades,cutoff,end))
  rows.append(dict(symbol=symbol,arm=arm,selection_year=year,selected_from_prior_history=train['screen_candidate'],**_prefix('prior_',train),**_prefix('later_year_',later),uses_later_trades_for_selection=False))
 return rows

def stock_result(root,symbol,replications=500):
 root=Path(root);base=root/'outputs/regime-comparison-20261222';rows=[];annual=[];paths=[]
 for arm in ('control','filtered'):
  stock=json.loads(gzip.decompress((base/arm/'stocks'/f'{symbol}.json.gz').read_bytes()));trades=stock_trades(stock);stats=_stat(trades)
  years={int(mark['session'][:4]) for e in stock['episodes'] for mark in e['paths'][PRIMARY]['marks']}
  with localcontext(context()):
   interval=year_cluster_interval(trades,years,symbol=symbol,arm=arm,replications=replications)
   row=dict(symbol=symbol,arm=arm,**stats,**interval,episodes=len(stock['episodes']),data_status=stock['metadata'].get('status','UNKNOWN'),data_flags=json.dumps(stock['metadata'].get('flags',[])),past_performance_certifies_future_edge=False)
   for name,(start,end) in PERIODS.items():row.update(_prefix(name+'_',_stat(period_trades(trades,start,end))))
   keys=sorted({k for e in stock['episodes'] for k in e['paths']})
   all_stats={key:_stat(stock_trades(stock,key)) for key in keys}
   for key,ps in all_stats.items():paths.append(dict(symbol=symbol,arm=arm,path=key,**ps))
   for key in ('LIGHT_STOP_FIRST_NATIVE','LIGHT_TARGET_FIRST_NATIVE','CENTRAL_TARGET_FIRST_NATIVE','HEAVY_STOP_FIRST_NATIVE','HEAVY_TARGET_FIRST_NATIVE'):
    val=all_stats.get(key,{})
    row[key.lower()+'_pf']=val.get('profit_factor','');row[key.lower()+'_trades']=val.get('closed_trades',0)
   row['heavy_cost_pf_above_1']=exceeds_one(row['heavy_stop_first_native_pf'])
   row['all_native_cost_branch_pf_above_1']=all(exceeds_one(all_stats.get(c+'_'+b+'_NATIVE',{}).get('profit_factor','')) for c in ('LIGHT','CENTRAL','HEAVY') for b in ('STOP_FIRST','TARGET_FIRST'))
   row['all_native_cost_branch_20_trade_screen']=all(all_stats.get(c+'_'+b+'_NATIVE',{}).get('screen_candidate',False) for c in ('LIGHT','CENTRAL','HEAVY') for b in ('STOP_FIRST','TARGET_FIRST'))
   row['periods_with_pf_above_1']=sum(exceeds_one(row[n+'_profit_factor']) for n in PERIODS)
   row['all_three_period_pf_above_1']=row['periods_with_pf_above_1']==3
   row['all_three_period_20_trade_screen']=all(row[n+'_screen_candidate'] for n in PERIODS)
   aa=annual_selection(trades,symbol=symbol,arm=arm);annual.extend(aa)
   row['annual_selected_years']=sum(r['selected_from_prior_history'] for r in aa)
   row['annual_selected_years_with_later_closed_trades']=sum(r['selected_from_prior_history'] and r['later_year_closed_trades']>0 for r in aa)
   row['annual_selected_years_later_pf_above_1']=sum(r['selected_from_prior_history'] and exceeds_one(r['later_year_profit_factor']) for r in aa)
   rows.append(row)
 return dict(symbol=symbol,stocks=rows,annual=annual,paths=paths)

def summary_rows(rows,annual):
 summary=dict(schema='STOCK_ROBUSTNESS_SUMMARY_V1',policy=POLICY,stock_rows=len(rows),annual_rows=len(annual),arms={})
 for arm in ('control','filtered'):
  rr=[r for r in rows if r['arm']==arm];screen=[r for r in rr if r['screen_candidate']]
  summary['arms'][arm]=dict(labels=len(rr),full_history_candidates=len(screen),candidates_heavy_cost_pf_above_1=sum(r['heavy_cost_pf_above_1'] for r in screen),candidates_all_cost_branches_pf_above_1=sum(r['all_native_cost_branch_pf_above_1'] for r in screen),candidates_all_cost_branches_20_trade_screen=sum(r['all_native_cost_branch_20_trade_screen'] for r in screen),candidates_all_three_period_pf_above_1=sum(r['all_three_period_pf_above_1'] for r in screen),candidates_all_three_period_20_trade_screen=sum(r['all_three_period_20_trade_screen'] for r in screen),candidates_pointwise_cluster_lower_above_1=sum(exceeds_one(r['bootstrap_pf_q025']) for r in screen),symbols_all_cost_branches_pf_above_1=[r['symbol'] for r in screen if r['all_native_cost_branch_pf_above_1']],annual=[])
  previous=set()
  for year in POLICY['selection_years']:
   aa=[r for r in annual if r['arm']==arm and r['selection_year']==year];chosen=[r for r in aa if r['selected_from_prior_history']];names={r['symbol'] for r in chosen};union=names|previous
   summary['arms'][arm]['annual'].append(dict(year=year,selected=len(names),added=len(names-previous),removed=len(previous-names),jaccard_previous=str(D(len(names&previous))/len(union)) if union and year!=2016 else '',selected_with_later_trades=sum(r['later_year_closed_trades']>0 for r in chosen),selected_with_later_pf_above_1=sum(exceeds_one(r['later_year_profit_factor']) for r in chosen),symbols=sorted(names)))
   previous=names
 return summary

def run_robustness(root,out,workers=4,replications=500):
 root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 if replications!=POLICY['bootstrap_replications']:raise ValueError('Frozen 500 resamples required')
 base=root/'outputs/regime-comparison-20261222';symbols=sorted(p.name[:-8] for p in (base/'filtered/stocks').glob('*.json.gz'))
 # compressed filename suffix has eight characters: .json.gz
 if len(symbols)!=500:raise ValueError('Expected all500 universe labels')
 rows=[];annual=[];paths=[];start=time.monotonic()
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
  jobs=[pool.submit(stock_result,str(root),s,replications) for s in symbols]
  for i,f in enumerate(as_completed(jobs),1):
   result=f.result();rows.extend(result['stocks']);annual.extend(result['annual']);paths.extend(result['paths'])
   if i%100==0:print(json.dumps(dict(completed=i,total=len(symbols),elapsed_seconds=round(time.monotonic()-start,2))),flush=True)
 rows.sort(key=lambda r:(r['symbol'],r['arm']));annual.sort(key=lambda r:(r['symbol'],r['arm'],r['selection_year']));paths.sort(key=lambda r:(r['symbol'],r['arm'],r['path']))
 write_csv(out/'stock_robustness.csv',rows);write_csv(out/'annual_selection.csv',annual);write_csv(out/'all_path_stock_metrics.csv',paths)
 summary=summary_rows(rows,annual);(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');return summary
