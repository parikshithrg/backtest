#!/usr/bin/env python3
"""Stock/year outputs and fixed descriptive robustness of actual selected executions."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from collections import Counter,defaultdict
import json,gzip,csv,hashlib
from analyse_delivery_latest_losses import aggregate,writecsv,group_reason
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/nonpositive-rs-walkforward-v1'

def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def sensitivity(ts):
 ps=[D(t['net_pnl']) for t in ts];gains=[p for p in ps if p>0];best=max(gains) if gains else None;remaining=list(ts)
 if best is not None:remaining.pop(next(i for i,t in enumerate(remaining) if D(t['net_pnl'])==best))
 a=aggregate(remaining) if best is not None else None;years=sorted({t['exit'][:4] for t in ts});leave=[]
 for y in years:
  kept=[t for t in ts if t['exit'][:4]!=y];s=aggregate(kept);leave.append(dict(omitted_exit_year=y,remaining_closed=s['closed_trades'],remaining_net_pnl=s['net_pnl'],remaining_PF=s['PF']))
 return dict(best_net_winner=str(best) if best is not None else '',net_after_best_winner_omitted=a['net_pnl'] if a else '',PF_after_best_winner_omitted=a['PF'] if a else '',closed_after_best_winner_omitted=a['closed_trades'] if a else 0,profit_after_best_winner_omitted=bool(a and a['closed_trades'] and D(a['net_pnl'])>0),exit_year_clusters=len(years),leave_one_year_evaluable=len(years)>=2,all_leave_one_exit_year_out_positive=len(years)>=2 and all(r['remaining_closed'] and D(r['remaining_net_pnl'])>0 for r in leave),worst_leave_one_exit_year_net_pnl=str(min((D(r['remaining_net_pnl']) for r in leave),default=D(0))) if len(years)>=2 else '',leave_one_year_details=json.dumps(leave))

def descriptive(tt,pp,**tags):
 r=aggregate(tt,pp);r.pop('PF');names=defaultdict(list)
 for t in tt:names[t['symbol']].append(t)
 return dict(**tags,**r,stocks_with_closed=len(names),stocks_closed_profitable=sum(sum((D(t['net_pnl']) for t in ts),D(0))>0 for ts in names.values()),stocks_fewer5=sum(len(ts)<5 for ts in names.values()),distinct_entry_source_dates=len({t['source_session'] for t in tt}))

def main():
 getcontext().prec=60;m=json.loads((OUT/'manifest.json').read_text());policy=m['policy'];tr=[];pe=[];stock=[];annual=[];period=[];robust=[]
 for sym in m['symbols']:
  d=json.loads(gzip.decompress((OUT/'stocks'/f'{sym}.json.gz').read_bytes()))
  for book in ['REFERENCE','SELECTED5','STRICT20']:
   for cost in ['CENTRAL','HEAVY']:
    path=cost+'_STOP_FIRST_NATIVE';tt=[];pp=[dict(o,cost=cost,sector=d['sector_index'] or 'UNMAPPED') for o in d['outcomes'] if o['book']==book and o['path']==path and not o['exit']]
    for ep in d['details'][book+'_'+cost]:
     for t in ep['paths'][path]['trades']:
      en=t['entry'];g=en['setup_admission'];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));tt.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,episode_id=ep['episode_id'],entry=en['session'],exit=t['exit']['session'],source_session=en['setup_source_session'],selection_year=g.get('selection_year',''),selection_cutoff=g.get('selection_cutoff',''),training_closed_trades=g.get('training_closed_trades',''),training_PF=g.get('training_PF',''),net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],charges=t['model_costs'],net_R=str(D(t['net_pnl'])/risk),gross_R=str(D(t['gross_pnl'])/risk),charge_R=str(D(t['model_costs'])/risk),holding_observations=t['holding_observations'],exit_reason=t['exit']['reason'],exit_group=group_reason(t['exit']['reason']),source_flags=json.dumps(d['source_flags'])))
    original=next(r for r in d['stock_rows'] if r['book']==book and r['path']==path);stock.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,status=original['status'],source_flags=json.dumps(d['source_flags']),**aggregate(tt,pp)))
    # Robustness evaluation uses the later2016-2026 horizon for every book.
    later=[t for t in tt if t['entry']>='2016-01-01'];robust.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,**aggregate(later,[p for p in pp if p['entry']>='2016-01-01']),**sensitivity(later)))
    for y in range(2016,2027):annual.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,entry_year=y,**aggregate([t for t in tt if t['entry'][:4]==str(y)],[p for p in pp if p['entry'][:4]==str(y)])))
    for name,(start,end) in {'TEST_2016_2026':('2016-01-01','2026-12-24'),'PRIOR_2020_2023':('2020-01-01','2023-12-31'),'LATEST_2024_2026':('2024-01-01','2026-12-24')}.items():period.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,period=name,**aggregate([t for t in tt if start<=t['entry']<=end],[p for p in pp if start<=p['entry']<=end])))
    tr+=tt;pe+=pp
 overall=[];year=[];sectors=[]
 for book in ['REFERENCE','SELECTED5','STRICT20']:
  for cost in ['CENTRAL','HEAVY']:
   tt=[t for t in tr if t['book']==book and t['cost']==cost and t['entry']>='2016-01-01'];pp=[p for p in pe if p['book']==book and p['cost']==cost and p['entry']>='2016-01-01'];overall.append(descriptive(tt,pp,book=book,cost=cost,period='TEST_2016_2026'))
   for y in range(2016,2027):year.append(descriptive([t for t in tt if t['entry'][:4]==str(y)],[p for p in pp if p['entry'][:4]==str(y)],book=book,cost=cost,entry_year=y))
   for sector in sorted({r['sector'] for r in stock}):sectors.append(descriptive([t for t in tt if t['sector']==sector],[p for p in pp if p['sector']==sector],book=book,cost=cost,sector=sector))
 selection=read(OUT/'annual_selection.csv');stability=[]
 for protocol in ['SELECTED5','STRICT20']:
  previous=set()
  for y in range(2016,2027):
   rr=[r for r in selection if r['protocol']==protocol and r['selection_year']==str(y)];chosen=[r for r in rr if r['selected']=='True'];names={r['symbol'] for r in chosen};union=names|previous;stability.append(dict(protocol=protocol,selection_year=y,stocks_selected=len(names),new_names=len(names-previous),dropped_names=len(previous-names),retained_names=len(names&previous),jaccard_with_prior_year=str(D(len(names&previous))/len(union)) if union else '',selected_training_fewer10=sum(int(r['training_closed_trades'])<10 for r in chosen),selected_training_no_loss=sum(r['training_no_closed_losses']=='True' for r in chosen),selected_training_profit_after_best_omitted=sum(r['training_positive_after_best_omitted']=='True' for r in chosen)));previous=names
 px={(r['symbol'],r['book'],r['cost'],r['period']):r for r in period};rx={(r['symbol'],r['book'],r['cost']):r for r in robust};cards=[]
 for sym in m['symbols']:
  rr=[r for r in selection if r['symbol']==sym and r['protocol']=='SELECTED5' and r['selected']=='True'];c=dict(symbol=sym,sector=rx[sym,'SELECTED5','CENTRAL']['sector'],years_selected=json.dumps([int(r['selection_year']) for r in rr]),selected_year_count=len(rr),source_flags=next(r['source_flags'] for r in stock if r['symbol']==sym))
  for book in ['REFERENCE','SELECTED5','STRICT20']:
   for cost in ['CENTRAL','HEAVY']:
    r=rx[sym,book,cost]
    for k,v in r.items():
     if k not in ['symbol','sector','book','cost','leave_one_year_details']:c[book.lower()+'_'+cost.lower()+'_'+k]=v
    for name in ['PRIOR_2020_2023','LATEST_2024_2026']:
     for k in ['PF','closed_trades','net_pnl','mean_net_R','open_entries','unresolved_entries']:c[book.lower()+'_'+cost.lower()+'_'+name.lower()+'_'+k]=px[sym,book,cost,name][k]
  c['selected_profit_both']=all(int(rx[sym,'SELECTED5',cost]['closed_trades']) and D(rx[sym,'SELECTED5',cost]['net_pnl'])>0 for cost in ['CENTRAL','HEAVY']);c['selected_no_known_claims']=all(not int(rx[sym,'SELECTED5',cost]['unresolved_entries']) for cost in ['CENTRAL','HEAVY']);c['selected_no_open']=all(not int(rx[sym,'SELECTED5',cost]['open_entries']) for cost in ['CENTRAL','HEAVY']);c['selected_profit_after_best_omitted_both']=all(rx[sym,'SELECTED5',cost]['profit_after_best_winner_omitted'] for cost in ['CENTRAL','HEAVY']);c['selected_leave_one_year_positive_both']=all(rx[sym,'SELECTED5',cost]['all_leave_one_exit_year_out_positive'] for cost in ['CENTRAL','HEAVY']);cards.append(c)
 # All fixed test-year omissions are arithmetic diagnostics, not strategy changes.
 year_omission=[]
 for book in ['REFERENCE','SELECTED5','STRICT20']:
  for cost in ['CENTRAL','HEAVY']:
   original=[t for t in tr if t['book']==book and t['cost']==cost and t['entry']>='2016-01-01']
   for y in range(2016,2027):
    kept=[t for t in original if t['entry'][:4]!=str(y)];r=aggregate(kept);r.pop('PF')
    year_omission.append(dict(book=book,cost=cost,omitted_entry_year=y,diagnostic_only_not_resimulation=True,**r))
 writecsv(OUT/'all_test_year_omissions.csv',year_omission)
 for name,rows in [('actual_trade_ledger.csv',tr),('pending_entries.csv',pe),('stock_results.csv',stock),('stock_year_results.csv',annual),('stock_period_results.csv',period),('stock_robustness.csv',robust),('yearly_results.csv',year),('overall_results.csv',overall),('sector_results.csv',sectors),('selection_stability.csv',stability),('stock_findings.csv',cards)]:writecsv(OUT/name,rows)
 active=[r for r in cards if int(r['selected5_central_closed_trades']) or int(r['selected5_heavy_closed_trades'])];writecsv(OUT/'selected_stocks_later_results.csv',[r for r in cards if r['selected_year_count']]);writecsv(OUT/'selected_both_profitable_no_claims.csv',[r for r in active if r['selected_profit_both'] and r['selected_no_known_claims']])
 summary=dict(status='COMPLETE_FIXED_WALKFORWARD_AND_ROBUSTNESS',selected_unique_stocks=sum(r['selected_year_count']>0 for r in cards),selected_with_later_closed=len(active),selected_both_cost_profitable=sum(bool(r['selected_profit_both']) for r in active),selected_both_profitable_no_claims=sum(bool(r['selected_profit_both'] and r['selected_no_known_claims']) for r in active),selected_profit_and_best_omission_both=sum(bool(r['selected_profit_both'] and r['selected_profit_after_best_omitted_both']) for r in active),selected_profit_and_LOYO_both=sum(bool(r['selected_profit_both'] and r['selected_leave_one_year_positive_both']) for r in active),max_selected_later_closed_central=max(int(r['selected5_central_closed_trades']) for r in cards),max_selected_later_closed_heavy=max(int(r['selected5_heavy_closed_trades']) for r in cards),selected_no_later_closed=sum(r['selected_year_count']>0 and not int(r['selected5_central_closed_trades']) and not int(r['selected5_heavy_closed_trades']) for r in cards),strict20_selected_stock_years=sum(r['selected']=='True' and r['protocol']=='STRICT20' for r in selection),overall=overall,robustness_arithmetic_not_resimulation=True,no_confidence_interval_or_significance_claim=True);(OUT/'analysis_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
if __name__=='__main__':main()
