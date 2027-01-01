#!/usr/bin/env python3
"""Read-only matched-control analysis. No new strategy rules or parameter selection."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,getcontext
import gzip,json,csv,statistics
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/stock-selection-repeatability-v1'

def read(p):return list(csv.DictReader(p.open()))
def write(p,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def stats(ts,ps=()):
 n=len(ts);net=sum((D(t['net_pnl']) for t in ts),D(0));gain=sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])>0),D(0));loss=-sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])<0),D(0));rs=sum((D(t['net_R']) for t in ts),D(0));names=defaultdict(list)
 for t in ts:names[t['symbol']].append(D(t['net_R']))
 return dict(closed_trades=n,net_pnl=str(net),sum_net_R=str(rs),mean_net_R=str(rs/n) if n else '',PF=str(gain/loss) if loss else 'INF' if gain else '',stocks_with_closed=len(names),equal_active_stock_mean_net_R=str(sum((sum(v)/len(v) for v in names.values()),D(0))/len(names)) if names else '',open_entries=sum(p['outcome']=='OPEN_AT_RETAINED_END' for p in ps),unresolved_entries=sum(p['outcome']=='UNRESOLVED_BOUNDARY' for p in ps),sample_flag='NO_CLOSED_TRADES' if not n else '1_TO4' if n<5 else '5_TO9' if n<10 else '10_TO19' if n<20 else '20_PLUS')
def summary(ts,ps,slots):
 d=stats(ts,ps);d.pop('PF');d['assigned_stock_years']=slots;d['net_R_per_assigned_stock_year']=str(D(d['sum_net_R'])/slots) if slots else '';return d

def main():
 getcontext().prec=60;m=json.loads((OUT/'manifest.json').read_text());assignment=read(OUT/'assignments.csv');chosen=defaultdict(set)
 for r in assignment:chosen[r['book']].add((r['symbol'],int(r['selection_year'])))
 training=read(OUT/'annual_training.csv');cells=read(OUT/'matched_cells.csv');ledger=[];pending=[];stock=[];unique=[];parity=[];yearslots=Counter((r['book'],int(r['selection_year'])) for r in assignment)
 for sym in m['symbols']:
  d=json.loads(gzip.decompress((OUT/'stocks'/f'{sym}.json.gz').read_bytes()));coverage=json.loads(gzip.decompress((ROOT/m['policy']['source']/'stocks'/f'{sym}.json.gz').read_bytes()));d['source_flags']=sorted(set(d['source_flags']+coverage['source_flags']));parity.extend(dict(symbol=sym,**r) for r in d['selected_parity'])
  for schedule,cs in d['results'].items():
   for cost,data in cs.items():
    for t in data['trades']:unique.append(dict(schedule=schedule,cost=cost,**t))
  for book,schedule in d['assignments'].items():
   nslots=len(d['yearsets'][book])
   for cost,data in d['results'][schedule].items():
    tt=[dict(t,book=book,cost=cost) for t in data['trades']];pp=[dict(p,book=book,cost=cost,sector=d['sector']) for p in data['pending']];ledger+=tt;pending+=pp
    original=next(x for x in data['stock_rows'] if x['path']==cost+'_STOP_FIRST_NATIVE');r=dict(symbol=sym,sector=d['sector'],book=book,cost=cost,assigned_stock_years=nslots,status=original['status'],source_coverage_status=next(x['status'] for x in coverage['stock_rows'] if x['book']=='SETUP' and x['path']==cost+'_STOP_FIRST_NATIVE'),source_flags=json.dumps(d['source_flags']),**stats(tt,pp));stock.append(r)
 bookstats=[];annual=[];omissions=[];by=defaultdict(list);bp=defaultdict(list)
 for t in ledger:by[t['book'],t['cost']].append(t)
 for p in pending:bp[p['book'],p['cost']].append(p)
 for book in sorted(chosen):
  for cost in ['CENTRAL','HEAVY']:
   tt=by[book,cost];pp=bp[book,cost];bookstats.append(dict(book=book,cost=cost,**summary(tt,pp,len(chosen[book]))))
   for y in range(2016,2027):
    annual.append(dict(book=book,cost=cost,entry_year=y,**summary([t for t in tt if t['entry'][:4]==str(y)],[p for p in pp if p['entry'][:4]==str(y)],yearslots[book,y])))
    omissions.append(dict(book=book,cost=cost,omitted_entry_year=y,arithmetic_only_not_resimulation=True,**summary([t for t in tt if t['entry'][:4]!=str(y)],[p for p in pp if p['entry'][:4]!=str(y)],len(chosen[book])-yearslots[book,y])))
 lookup={(r['book'],r['cost']):r for r in bookstats};comparisons=[]
 def rank(rows,selected,**tags):
  vals=[D(r['net_R_per_assigned_stock_year']) for r in rows if r['net_R_per_assigned_stock_year']!=''];s=D(selected['net_R_per_assigned_stock_year']);ge=sum(v>=s for v in vals)
  return dict(**tags,selected_net_R_per_slot=str(s),random_median=str(statistics.median(vals)),random_min=str(min(vals)),random_max=str(max(vals)),random_count=len(vals),random_at_least_selected=ge,conditional_tail_rank_plus_one=str(D(1+ge)/(len(vals)+1)),formal_calibrated_pvalue=False,selected_minus_random_median=str(s-statistics.median(vals)),random_positive_count=sum(v>0 for v in vals))
 for cost in ['CENTRAL','HEAVY']:
  comparisons.append(rank([r for r in bookstats if r['cost']==cost and r['book'].startswith('RANDOM_')],lookup['SELECTED5',cost],cost=cost,period='ALL_2016_2026'))
  for y in range(2016,2027):
   rr=[r for r in omissions if r['cost']==cost and r['omitted_entry_year']==y];comparisons.append(rank([r for r in rr if r['book'].startswith('RANDOM_')],next(r for r in rr if r['book']=='SELECTED5'),cost=cost,period='OMIT_'+str(y)))
 # Earlier-selected vs eligible-unselected, standardized to selected sector/year weights.
 st=defaultdict(list);sp=defaultdict(list)
 for t in ledger:
  if t['book'] in ['SELECTED5','UNSELECTED_MATCHED']:st[t['book'],t['cost'],t['sector'],int(t['entry'][:4])].append(t)
 for p in pending:
  if p['book'] in ['SELECTED5','UNSELECTED_MATCHED']:sp[p['book'],p['cost'],p['sector'],int(p['entry'][:4])].append(p)
 cellrows=[];standard=[]
 for cost in ['CENTRAL','HEAVY']:
  for c in cells:
   y=int(c['selection_year']);k=int(c['selected']);n=int(c['eligible']);sec=c['sector']
   if not k:continue
   for book,den in [('SELECTED5',k),('UNSELECTED_MATCHED',n-k)]:cellrows.append(dict(book=book,cost=cost,sector=sec,selection_year=y,selected_weight=k,**summary(st[book,cost,sec,y],sp[book,cost,sec,y],den)))
  for omit in [None]+list(range(2016,2027)):
   rr=[r for r in cellrows if r['cost']==cost and r['selection_year']!=omit];den=sum(r['selected_weight'] for r in rr if r['book']=='SELECTED5');score={}
   for book in ['SELECTED5','UNSELECTED_MATCHED']:
    br=[r for r in rr if r['book']==book];assert all(r['assigned_stock_years']>0 for r in br);score[book]=sum((D(r['net_R_per_assigned_stock_year'])*r['selected_weight'] for r in br),D(0))/den
   standard.append(dict(cost=cost,omitted_entry_year=omit or 'NONE',selected_slot_weight=den,selected_R_per_slot=str(score['SELECTED5']),unselected_standardized_R_per_slot=str(score['UNSELECTED_MATCHED']),selected_minus_unselected=str(score['SELECTED5']-score['UNSELECTED_MATCHED'])))
 # All500 stock records for three actual books, plus a compact two-cost selected-stock view.
 details=[r for r in stock if not r['book'].startswith('RANDOM_')];sx={(r['symbol'],r['book'],r['cost']):r for r in details};cards=[]
 for sym in m['symbols']:
  rr=[r for r in training if r['symbol']==sym];sel=[r for r in rr if r['selected']=='True'];card=dict(symbol=sym,sector=rr[0]['sector'],selected_years=json.dumps([int(r['selection_year']) for r in sel]),selected_year_count=len(sel),eligible_year_count=sum(int(r['training_closed_trades'])>=5 and int(r['known_prior_boundary_claims'])==0 for r in rr))
  for cost in ['CENTRAL','HEAVY']:
   for book in ['SELECTED5','UNSELECTED_MATCHED']:
    r=sx[sym,book,cost]
    for k in ['closed_trades','PF','net_pnl','mean_net_R','open_entries','unresolved_entries','sample_flag']:card[book.lower()+'_'+cost.lower()+'_'+k]=r[k]
   ts=by['SELECTED5',cost];ts=[t for t in ts if t['symbol']==sym];pos=[D(t['net_pnl']) for t in ts if D(t['net_pnl'])>0];card[cost.lower()+'_net_after_best_winner_omitted']=str(sum((D(t['net_pnl']) for t in ts),D(0))-max(pos)) if pos else '';card[cost.lower()+'_closed_entry_years']=len({t['entry'][:4] for t in ts})
  card['source_coverage_status']=sx[sym,'SELECTED5','CENTRAL']['source_coverage_status'];card['source_flags']=sx[sym,'SELECTED5','CENTRAL']['source_flags'];card['status_central']=sx[sym,'SELECTED5','CENTRAL']['status'];card['status_heavy']=sx[sym,'SELECTED5','HEAVY']['status'];card['profitable_both']=all(int(card['selected5_'+c+'_closed_trades']) and D(card['selected5_'+c+'_net_pnl'])>0 for c in ['central','heavy']);cards.append(card)
 for name,rs in [('stock_wise_later_results.csv',details),('all500_stock_findings.csv',cards),('selected_stock_findings.csv',[r for r in cards if r['selected_year_count']]),('random_stock_results.csv',[r for r in stock if r['book'].startswith('RANDOM_')]),('unique_schedule_trades.csv',unique),('actual_trade_ledger.csv',ledger),('pending_entries.csv',pending),('book_results.csv',bookstats),('yearly_results.csv',annual),('all_year_omissions.csv',omissions),('matched_random_comparisons.csv',comparisons),('matched_cell_results.csv',cellrows),('selected_unselected_standardized.csv',standard),('selected_replay_parity.csv',parity)]:write(OUT/name,rs)
 summarydata=dict(status='COMPLETE_CONDITIONAL_REPEATABILITY',selected=lookup['SELECTED5','CENTRAL'],selected_heavy=lookup['SELECTED5','HEAVY'],comparisons=[r for r in comparisons if r['period'] in ['ALL_2016_2026','OMIT_2024']],standardized=[r for r in standard if r['omitted_entry_year'] in ['NONE',2024]],selected_unique=sum(r['selected_year_count']>0 for r in cards),selected_both_profitable=sum(bool(r['profitable_both']) for r in cards),max_selected_later_central=max(int(r['selected5_central_closed_trades']) for r in cards),max_selected_later_heavy=max(int(r['selected5_heavy_closed_trades']) for r in cards),random_tail_is_not_formal_pvalue=True,controls_are_not_independent_market_histories=True,setup_changed=False,fresh_OOS=False,validated_edge=False)
 (OUT/'analysis_summary.json').write_text(json.dumps(summarydata,indent=2)+'\n');print(json.dumps(summarydata,indent=2))
if __name__=='__main__':main()
