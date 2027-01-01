#!/usr/bin/env python3
"""Read frozen executions and construct matched evidence, never run a strategy."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from collections import Counter,defaultdict
import json,gzip,csv,hashlib,statistics,time
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/common-coverage-evidence-v1'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(gzip.decompress(p.read_bytes()))
def write(p,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def sample(n):return 'NONE' if n==0 else '1_TO4' if n<5 else '5_TO9' if n<10 else '10_TO19' if n<20 else '20_PLUS_NOT_AUTOMATIC_QUALIFICATION'
def metrics(ts,ps=(),den=0,individual=True):
 n=len(ts);net=sum((D(t['net_pnl']) for t in ts),D(0));g=sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])>0),D(0));l=-sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])<0),D(0));nr=sum((D(t['net_R']) for t in ts),D(0));gr=sum((D(t['gross_R']) for t in ts),D(0));cr=sum((D(t['charge_R']) for t in ts),D(0));by=defaultdict(list)
 for t in ts:by[t['symbol']].append(t)
 r=dict(closed_trades=n,closed_net_pnl=str(net),sum_net_R=str(nr),mean_net_R=str(nr/n) if n else '',sum_gross_R_after_modeled_fills=str(gr),mean_gross_R_after_modeled_fills=str(gr/n) if n else '',sum_fee_R=str(cr),mean_fee_R=str(cr/n) if n else '',common_stock_year_slots=den,net_R_per_common_slot=str(nr/den) if den else '',sample_flag=sample(n),open_entries=sum(p['outcome']=='OPEN_AT_RETAINED_END' for p in ps),unresolved_entries=sum(p['outcome']=='UNRESOLVED_BOUNDARY' for p in ps),stocks_with_closed=len(by),stocks_closed_profitable=sum(sum((D(t['net_pnl']) for t in tt),D(0))>0 for tt in by.values()),equal_active_stock_mean_R=str(sum((sum((D(t['net_R']) for t in tt),D(0))/len(tt) for tt in by.values()),D(0))/len(by)) if by else '',mean_holding_observations=str(sum((D(t['holding_observations']) for t in ts),D(0))/n) if n else '',best_net_winner=str(max((D(t['net_pnl']) for t in ts),default=D(0))) if n else '',stocks_below5=sum(len(tt)<5 for tt in by.values()),stops=sum('stop' in t['exit_reason'] for t in ts),targets=sum('target' in t['exit_reason'] for t in ts),gross_winners_erased_by_fees=sum(D(t['gross_pnl'])>0>D(t['net_pnl']) for t in ts))
 if individual:r['PF']=str(g/l) if l else 'INF' if g else ''
 return r

def parity(a,b,cost):
 x={e['episode_id']:e for e in a};y={e['episode_id']:e for e in b};assert set(x)==set(y);paths=0
 for eid in x:
  assert x[eid]['window']==y[eid]['window'];assert x[eid]['paths'].keys()==y[eid]['paths'].keys()
  for k,p in x[eid]['paths'].items():
   q=y[eid]['paths'][k];assert p['daily_marks_sha256']==q['daily_marks_sha256'];assert len(p['trades'])==len(q['trades']);assert len(p['fills'])==len(q['fills']);paths+=1
 return paths

def main():
 getcontext().prec=60;start=time.time();plan=json.loads((OUT/'analysis_plan.json').read_text());pins=json.loads((OUT/'preservation_pins.json').read_text())
 for f,h in pins.items():assert sha(Path(f))==h,f
 assert not (OUT/'execution_manifest.json').exists(),'Preserve old attempts'
 (OUT/'execution_manifest.json').write_text(json.dumps(dict(plan_sha256=sha(OUT/'analysis_plan.json'),code_sha256=sha(Path(__file__)),engine_rerun=False),indent=2)+'\n')
 sources={r['source'] for r in plan['books'].values()};ms={s:json.loads((ROOT/s/'manifest.json').read_text()) for s in sources};base=ms['outputs/sector-index-sma200-v1'];assert all(m['profile']==base['profile'] and m['symbols']==base['symbols'] and m['policy']['config']==base['policy']['config'] for m in ms.values());profile=json.loads((ROOT/base['profile']).read_text());trades=[];pending=[];common=[];coverage=[];statuses={};flags={};sectors={};pathrows=[];audit=[];rsunknown=[];clockrows=[]
 for symbol in base['symbols']:
  ds={s:load(ROOT/s/'stocks'/f'{symbol}.json.gz') for s in sources};b=ds['outputs/sector-index-sma200-v1'];pos=ds['outputs/sector-positive-rs-backtest-v1'];neg=ds['outputs/sector-nonpositive-rs-backtest-v1'];sectors[symbol]=b['sector_index'] or 'UNMAPPED';flags[symbol]=sorted(set(f for d in ds.values() for f in d['source_flags']));ixs=[{(g['episode_id'],g['order_session']):g for g in d['signals']} for d in [b,pos,neg]];assert all(set(ix)==set(ixs[0]) for ix in ixs);allowed=set()
  for key,g in ixs[0].items():
   p,n=ixs[1][key],ixs[2][key];assert g['source_session']==p['source_session']==n['source_session']<g['order_session'];assert g['engine_decision_allowed']==p['engine_decision_allowed']==n['engine_decision_allowed'];assert g.get('return_start')==p.get('return_start')==n.get('return_start');assert p['rs_class']==n['rs_class'] and p['rs_value']==n['rs_value'];assert g['setup']==p['reference']==n['reference'];assert p['setup']==(g['setup'] and p['rs_class']=='RS_POSITIVE');assert n['setup']==(g['setup'] and n['rs_class']=='RS_NONPOSITIVE');known=g['reason']=='KNOWN_COVERAGE' and g['engine_decision_allowed'] and p['rs_class']!='RS_UNKNOWN';year=int(g['order_session'][:4]);allowed.add(key) if known else None
   if g['reason']=='KNOWN_COVERAGE' and g['engine_decision_allowed'] and p['rs_class']=='RS_UNKNOWN':rsunknown.append(dict(symbol=symbol,**g))
   clockrows.append(dict(symbol=symbol,episode_id=key[0],order_session=key[1],source_session=g['source_session'],entry_year=year,sector=sectors[symbol],common_known=known,coverage_reason=g['reason'],rs_class=p['rs_class'],leader_reference_admitted=g['reference'] and g['engine_decision_allowed'],sector200_admitted=g['setup'] and g['engine_decision_allowed'],positive_admitted=p['setup'] and p['engine_decision_allowed'],nonpositive_admitted=n['setup'] and n['engine_decision_allowed']))
   if known:common.append(dict(symbol=symbol,episode_id=key[0],order_session=key[1],source_session=g['source_session'],entry_year=year,sector=sectors[symbol],stock_leader=g['reference'],sector_above200=g.get('sector_state')=='ABOVE200',RS=p['rs_class']))
  a=base['profile'];packet=load(ROOT/profile['symbols'][symbol]['path']);commonwindows=None
  for book,spec in plan['books'].items():
   d=ds[spec['source']];statuses[symbol,book]={}
   for cost in plan['costs']:
    eps=d['details'][spec['book']+'_'+cost];windows=[(e['episode_id'],e['window']) for e in eps]
    if commonwindows is None:commonwindows=windows
    assert windows==commonwindows,(symbol,book,cost,'UNEQUAL_EPISODE_WINDOWS')
    if book=='SECTOR200_LEADER':
     for other in [pos,neg]:audit.append(dict(symbol=symbol,cost=cost,source='POS' if other is pos else 'NONPOS',exact_replay_episode_paths=parity(eps,other['details']['REFERENCE_'+cost],cost)))
    for e in eps:
     for path,r in e['paths'].items():
      for f in r['fills']:
       if f['side']=='buy':assert (e['episode_id'],f['session']) in allowed,(symbol,book,path,f['session'],'FILLED_ENTRY_OUTSIDE_COMMON_DATA_COVERAGE')
     path=cost+'_STOP_FIRST_NATIVE'
     for t in e['paths'][path]['trades']:
      en=t['entry'];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));assert risk>0
      trades.append(dict(symbol=symbol,sector=sectors[symbol],book=book,cost=cost,episode_id=e['episode_id'],entry=en['session'],exit=t['exit']['session'],source_session=en['setup_source_session'],entry_year=int(en['session'][:4]),net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],fees=t['model_costs'],initial_risk=str(risk),net_R=str(D(t['net_pnl'])/risk),gross_R=str(D(t['gross_pnl'])/risk),charge_R=str(D(t['model_costs'])/risk),exit_reason=t['exit']['reason'],holding_observations=t['holding_observations']))
    pp=[o for o in d['outcomes'] if o['book']==spec['book'] and o['path']==cost+'_STOP_FIRST_NATIVE' and not o['exit']]
    for p in pp:assert (p['episode_id'],p['entry']) in allowed;pending.append(dict(p,book=book,cost=cost,sector=sectors[symbol],entry_year=int(p['entry'][:4])))
    sr=next(r for r in d['stock_rows'] if r['book']==spec['book'] and r['path']==cost+'_STOP_FIRST_NATIVE');statuses[symbol,book][cost]=sr['status'];pathrows.extend(dict(r,source_book=spec['book'],book=book) for r in d['stock_rows'] if r['book']==spec['book'] and r['scenario']==cost)
  coverage.append(dict(symbol=symbol,sector=sectors[symbol],episode_windows=json.dumps(commonwindows),all_books_same_episode_windows=True,known_crossover_count=len(allowed),common_first=min((k[1] for k in allowed),default=''),common_last=max((k[1] for k in allowed),default=''),source_path=profile['symbols'][symbol]['path'],source_sha256=profile['symbols'][symbol]['sha256'],source_flags=json.dumps(flags[symbol])))
 slots={(r['symbol'],r['entry_year']) for r in common};slotyears=Counter(y for s,y in slots);slotsectors=Counter(sectors[s] for s,y in slots);slotsym=Counter(s for s,y in slots);by=defaultdict(list);bp=defaultdict(list);bs=defaultdict(list);bsp=defaultdict(list)
 for t in trades:by[t['book'],t['cost']].append(t);bs[t['symbol'],t['book'],t['cost']].append(t)
 for p in pending:bp[p['book'],p['cost']].append(p);bsp[p['symbol'],p['book'],p['cost']].append(p)
 stock=[];years=[];periods=[];overall=[];sectorsums=[];omissions=[]
 for book in plan['books']:
  for cost in plan['costs']:
   tt=by[book,cost];pp=bp[book,cost];overall.append(dict(book=book,cost=cost,**metrics(tt,pp,len(slots),False)))
   for y in range(2000,2027):years.append(dict(book=book,cost=cost,entry_year=y,**metrics([t for t in tt if t['entry_year']==y],[p for p in pp if p['entry_year']==y],slotyears[y],False)))
   for sector in sorted(set(sectors.values())):sectorsums.append(dict(book=book,cost=cost,sector=sector,**metrics([t for t in tt if t['sector']==sector],[p for p in pp if p['sector']==sector],slotsectors[sector],False)))
   for name,(startdate,enddate) in plan['periods'].items():
    # Period boundaries all start Jan1/end Dec31 or the frozen partial2026 end.
    ss={(s,y) for s,y in slots if int(startdate[:4])<=y<=int(enddate[:4])};periods.append(dict(book=book,cost=cost,period=name,**metrics([t for t in tt if startdate<=t['entry']<=enddate],[p for p in pp if startdate<=p['entry']<=enddate],len(ss),False)))
   for y in range(2000,2027):omissions.append(dict(book=book,cost=cost,omitted_entry_year=y,arithmetic_only_not_resimulation=True,**metrics([t for t in tt if t['entry_year']!=y],[p for p in pp if p['entry_year']!=y],len(slots)-slotyears[y],False)))
   for symbol in base['symbols']:
    st=bs[symbol,book,cost];ps=bsp[symbol,book,cost];row=dict(symbol=symbol,sector=sectors[symbol],book=book,cost=cost,status=statuses[symbol,book][cost],source_flags=json.dumps(flags[symbol]),**metrics(st,ps,slotsym[symbol]));row['scope']='COMMON_KNOWN_CROSSOVER_YEARS' if slotsym[symbol] else 'NO_COMMON_KNOWN_CROSSOVER';stock.append(row)
    for y in range(2000,2027):
     pass
 # Dense stock/year matrix retains all500 names and all27 years including unknown/no-signal years.
 sy=[]
 for symbol in base['symbols']:
  for book in plan['books']:
   for cost in plan['costs']:
    tt=bs[symbol,book,cost];pp=bsp[symbol,book,cost]
    for y in range(2000,2027):sy.append(dict(symbol=symbol,sector=sectors[symbol],book=book,cost=cost,entry_year=y,**metrics([t for t in tt if t['entry_year']==y],[p for p in pp if p['entry_year']==y],int((symbol,y) in slots))))
 # Paired stock and stock/year effects use same slots; never compare PF ratios as causal effects.
 sx={(r['symbol'],r['book'],r['cost']):r for r in stock};effects=[];effectyears=[];pairsummary=[]
 for candidate,reference in plan['comparisons']:
  for cost in plan['costs']:
   for symbol in base['symbols']:
    a,b=sx[symbol,candidate,cost],sx[symbol,reference,cost];effect=dict(symbol=symbol,sector=sectors[symbol],candidate=candidate,reference=reference,cost=cost,common_slots=slotsym[symbol],candidate_PF=a['PF'],candidate_closed=a['closed_trades'],reference_PF=b['PF'],reference_closed=b['closed_trades'],delta_closed_net_pnl=str(D(a['closed_net_pnl'])-D(b['closed_net_pnl'])),delta_sum_net_R=str(D(a['sum_net_R'])-D(b['sum_net_R'])),delta_R_per_common_slot=str((D(a['sum_net_R'])-D(b['sum_net_R']))/slotsym[symbol]) if slotsym[symbol] else '',candidate_claims=a['unresolved_entries'],reference_claims=b['unresolved_entries'],candidate_open=a['open_entries'],reference_open=b['open_entries'],both_samples_below20=a['closed_trades']<20 and b['closed_trades']<20,posthoc_account_comparison_not_counterfactual=True);effects.append(effect)
   rr=[r for r in effects if r['candidate']==candidate and r['cost']==cost];av=[r for r in rr if r['common_slots']];pairsummary.append(dict(candidate=candidate,reference=reference,cost=cost,common_stocks=len(av),common_slots=len(slots),delta_sum_net_R=str(sum((D(r['delta_sum_net_R']) for r in rr),D(0))),delta_R_per_common_slot=str(sum((D(r['delta_sum_net_R']) for r in rr),D(0))/len(slots)),stocks_positive_delta=sum(D(r['delta_sum_net_R'])>0 for r in av),stocks_negative_delta=sum(D(r['delta_sum_net_R'])<0 for r in av),stocks_zero_delta=sum(D(r['delta_sum_net_R'])==0 for r in av)))
   for y in range(2000,2027):
    aa=next(r for r in years if r['book']==candidate and r['cost']==cost and r['entry_year']==y);bb=next(r for r in years if r['book']==reference and r['cost']==cost and r['entry_year']==y);effectyears.append(dict(candidate=candidate,reference=reference,cost=cost,entry_year=y,common_slots=slotyears[y],delta_sum_net_R=str(D(aa['sum_net_R'])-D(bb['sum_net_R'])),delta_R_per_common_slot=str((D(aa['sum_net_R'])-D(bb['sum_net_R']))/slotyears[y]) if slotyears[y] else ''))
 cards=[]
 for symbol in base['symbols']:
  card=dict(symbol=symbol,sector=sectors[symbol],common_stock_years=slotsym[symbol],source_flags=json.dumps(flags[symbol]));findings=[]
  for book in plan['books']:
   for cost in plan['costs']:
    rr=sx[symbol,book,cost]
    for k in ['PF','closed_trades','closed_net_pnl','mean_net_R','net_R_per_common_slot','open_entries','unresolved_entries','sample_flag','status']:card[book.lower()+'_'+cost.lower()+'_'+k]=rr[k]
    latest=[t for t in bs[symbol,book,cost] if t['entry']>='2024-01-01'];la=metrics(latest)
    for k in ['PF','closed_trades','closed_net_pnl','mean_net_R']:card[book.lower()+'_'+cost.lower()+'_latest_'+k]=la[k]
   c,h=sx[symbol,book,'CENTRAL'],sx[symbol,book,'HEAVY'];card[book.lower()+'_closed_profitable_both']=bool(c['closed_trades'] and h['closed_trades'] and D(c['closed_net_pnl'])>0 and D(h['closed_net_pnl'])>0);card[book.lower()+'_no_known_claims_both']=not(c['unresolved_entries'] or h['unresolved_entries']);card[book.lower()+'_no_open_both']=not(c['open_entries'] or h['open_entries']);card[book.lower()+'_min_closed_both']=min(c['closed_trades'],h['closed_trades'])
  n=sx[symbol,'NONPOSITIVE_RS','HEAVY'];findings.append('NO_COMMON_KNOWN_COVERAGE' if not slotsym[symbol] else 'INSPECTED_HISTORY_NOT_FRESH_OOS');findings.append('NONPOS_SAMPLE_'+n['sample_flag'])
  if n['unresolved_entries']:findings.append('NONPOS_UNRESOLVED_ACCOUNT')
  if n['open_entries']:findings.append('NONPOS_OPEN_OUTCOME')
  card['findings']=' | '.join(findings);cards.append(card)
 write(OUT/'common_crossover_coverage.csv',clockrows);write(OUT/'known_crossover_opportunities.csv',common);write(OUT/'stock_coverage.csv',coverage);write(OUT/'common_slots.csv',[dict(symbol=s,entry_year=y,sector=sectors[s]) for s,y in sorted(slots)]);write(OUT/'source_reference_parity.csv',audit)
 for name,rs in [('stock_wise_evidence.csv',stock),('all500_stock_matrix.csv',cards),('stock_year_evidence.csv',sy),('yearly_evidence.csv',years),('period_evidence.csv',periods),('overall_evidence.csv',overall),('sector_evidence.csv',sectorsums),('all_year_omissions.csv',omissions),('paired_stock_effects.csv',effects),('paired_filter_effects.csv',pairsummary),('paired_year_effects.csv',effectyears),('actual_source_trade_ledger.csv',trades),('pending_entries.csv',pending),('all_LOW_source_rows.csv',pathrows)]:write(OUT/name,rs)
 summary=dict(status='COMPLETE_READ_ONLY_COMMON_COVERAGE',stocks=500,common_known_crossovers=len(common),common_stock_year_slots=len(slots),stocks_with_common_slots=len(slotsym),known_sector_crosses_missing_RS=len(rsunknown),common_profiles_configs_and_episode_windows=True,all_filled_entries_in_common_coverage=True,source_reference_replay_paths=sum(r['exact_replay_episode_paths'] for r in audit),native_closed_records=len(trades),stock_rows=len(stock),stock_year_rows=len(sy),source_pins_preserved=len(pins),engine_rerun=False,strategy_changed=False,feature_expansion=False,fresh_OOS=False,validated_edge=False,elapsed_seconds=round(time.time()-start,2),overall=overall,periods=periods,paired_effects=pairsummary)
 for f,h in pins.items():assert sha(Path(f))==h,f
 (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k not in ['overall','periods','paired_effects']},indent=2))
if __name__=='__main__':main()
