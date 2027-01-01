#!/usr/bin/env python3
"""Read-only loss/later-period diagnostics. Imports no simulation engine."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
import argparse,csv,gzip,hashlib,json,multiprocessing,statistics,time
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'outputs/delivery-leadership-v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gz(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def writecsv(p,rows):
 fields=sorted(set().union(*(r.keys() for r in rows))) if rows else []
 with Path(p).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:json.dumps(v) if isinstance(v,(dict,list)) else '' if v is None else v for k,v in row.items()})
def mean(values):return sum(values,D(0))/len(values) if values else None
def duration_bin(n):return 'CENSORED' if n is None else '0-5' if n<=5 else '6-20' if n<=20 else '21+'
def lead_bin(x):return 'UNKNOWN' if x is None else 'NOT_LEADER' if x<=0 else '0_TO_5_PP' if x<=5 else '5_TO_10_PP' if x<=10 else 'GT10_PP'
def distance_bin(x):return 'UNKNOWN' if x is None else 'LE2_PCT' if x<=2 else 'GT2_TO5_PCT' if x<=5 else 'GT5_PCT'
def gap_bin(x):return 'UNKNOWN' if x is None else 'LT_MINUS1_PCT' if x< -1 else 'GT1_PCT' if x>1 else 'MINUS1_TO1_PCT'
def period_of(day,cohorts):return next(k for k,(a,b) in cohorts.items() if a<=day<=b)
def classify(reason):
 if 'target' in reason:return 'TARGET'
 if 'stop' in reason:return 'STOP'
 if reason=='SMA_sticky_exit':return 'TREND_EXIT'
 raise ValueError(reason)
def excursion(trade,episode):
 rows=episode['rows'];ix={r['session']:i for i,r in enumerate(rows)};a=ix[trade['entry']['session']];b=ix[trade['exit']['session']]
 if a==b:return dict(mfe_pre_exit_R=None,mae_pre_exit_R=None,pre_exit_complete_bars=0)
 entry=trade['entry'];units=D(entry['quantity']);risk=units*(D(entry['price'])-D(entry['stop']));basis=units*D(entry['price']);best=worst=D(0);events=Counter()
 for e in episode['events']:events[e['effective_on']]=events.get(e['effective_on'],1)*e['multiplier']
 for j in range(a,b):
  r=rows[j]
  if j>a:units*=events.get(r['session'],1)
  v=r['native_values'];best=max(best,(units*D(v['high'])-basis)/risk);worst=max(worst,(basis-units*D(v['low']))/risk)
 return dict(mfe_pre_exit_R=best,mae_pre_exit_R=worst,pre_exit_complete_bars=b-a)
def entry_features(entry,episode):
 ix={r['session']:i for i,r in enumerate(episode['rows'])};i=ix[entry['signal_source_session']];distance=None
 if i>=49 and episode.get('feature_price_mode')=='KITE_ADJUSTED_CLOSE_RESEARCH_V1':
  pp=[D(r['research_price']['close']) for r in episode['rows'][i-49:i+1]];distance=(pp[-1]/mean(pp)-1)*100
 a=entry['setup_admission'];margin=(D(a['stock_return'])-D(a['peer_return']))*100
 gap=(D(entry['raw_quote'])/(D(entry['sizing_reference_close'])/D(entry['today_bonus_factor']))-1)*100
 return dict(leadership_margin_pp=margin,leadership_band=lead_bin(margin),signal_distance_SMA50_pct=distance,distance_band=distance_bin(distance),entry_gap_pct=gap,gap_band=gap_bin(gap),leader_at_entry=bool(a['setup']))
def closed_record(symbol,book,cost,ep,t,cohorts):
 e,x=t['entry'],t['exit'];risk=D(e['quantity'])*(D(e['price'])-D(e['stop']));assert risk>0
 gross,net,fees=D(t['gross_pnl']),D(t['net_pnl']),D(t['model_costs']);assert gross-fees==net
 raw=D(x['quantity'])*D(x['raw_quote'])-D(e['quantity'])*D(e['raw_quote']);cohort=period_of(e['session'],cohorts)
 return dict(symbol=symbol,book=book,cost=cost,episode_id=ep['episode_id'],entry=e['session'],exit=x['session'],entry_year=e['session'][:4],entry_cohort=cohort,cross_cohort_exit=x['session']>cohorts[cohort][1],outcome=classify(x['reason']),exit_reason=x['reason'],net_pnl=net,gross_pnl=gross,model_charges=fees,net_R=net/risk,gross_R=gross/risk,charge_R=fees/risk,raw_quote_R=raw/risk,quote_to_fill_shortfall_R=(raw-gross)/risk,held_intervals=t['holding_observations'],duration_band=duration_bin(t['holding_observations']),gross_win_flipped_to_net_loss=gross>0 and net<0,zero_gross_to_net_loss=gross==0 and net<0,gross_loss_gt1R=gross/risk< -1,same_day_exit=e['session']==x['session'],**entry_features(e,ep),**excursion(t,ep))
def pending_record(symbol,book,cost,ep,p,claim,cohorts):
 e=p['entry']
 return dict(symbol=symbol,book=book,cost=cost,episode_id=ep['episode_id'],entry=e['session'],exit='',entry_year=e['session'][:4],entry_cohort=period_of(e['session'],cohorts),outcome='UNRESOLVED_BOUNDARY' if claim else 'OPEN_AT_RETAINED_END',known_on=claim.get('known_on') if claim else None,last_mark_session=ep['window'][1],net_pnl=None,gross_pnl=None,model_charges=None,net_R=None,gross_R=None,charge_R=None,raw_quote_R=None,quote_to_fill_shortfall_R=None,held_intervals=None,duration_band='CENSORED',**entry_features(e,ep))
def stats(records):
 closed=[r for r in records if r.get('net_R') is not None];wins=[r for r in closed if r['net_pnl']>0];losses=[r for r in closed if r['net_pnl']<0];grossg=sum((max(r['gross_pnl'],D(0)) for r in closed),D(0));grossl=sum((max(-r['gross_pnl'],D(0)) for r in closed),D(0));g=sum((r['net_pnl'] for r in wins),D(0));l=-sum((r['net_pnl'] for r in losses),D(0));counts=Counter(r['outcome'] for r in records);mfe_losses=[r for r in losses if r.get('mfe_pre_exit_R') is not None]
 return dict(filled_entries=len(records),closed_trades=len(closed),wins=len(wins),losses=len(losses),zeros=len(closed)-len(wins)-len(losses),targets=counts['TARGET'],stops=counts['STOP'],trend_exits=counts['TREND_EXIT'],open_entries=counts['OPEN_AT_RETAINED_END'],unresolved_entries=counts['UNRESOLVED_BOUNDARY'],PF=g/l if l else 'INF' if g else None,gross_PF=grossg/grossl if grossl else 'INF' if grossg else None,net_pnl=g-l,gross_pnl=sum((r['gross_pnl'] for r in closed),D(0)),model_charges=sum((r['model_charges'] for r in closed),D(0)),mean_net_R=mean([r['net_R'] for r in closed]),mean_gross_R=mean([r['gross_R'] for r in closed]),mean_charge_R=mean([r['charge_R'] for r in closed]),mean_quote_to_fill_shortfall_R=mean([r['quote_to_fill_shortfall_R'] for r in closed]),mean_winner_R=mean([r['net_R'] for r in wins]),mean_loser_R=mean([r['net_R'] for r in losses]),net_win_pct=D(len(wins))*100/len(closed) if closed else None,target_pct_closed=D(counts['TARGET'])*100/len(closed) if closed else None,cost_flipped_gross_wins=sum(r['gross_win_flipped_to_net_loss'] for r in closed),zero_gross_net_losses=sum(r['zero_gross_to_net_loss'] for r in closed),same_day_exits=sum(r['same_day_exit'] for r in closed),stops_within5=sum(r['outcome']=='STOP' and r['held_intervals']<=5 for r in closed),gross_losses_beyond_1R=sum(r['gross_loss_gt1R'] for r in closed),losses_with_completed_pre_exit_bars=len(mfe_losses),losses_with_pre_exit_MFE_ge1R=sum(r['mfe_pre_exit_R']>=1 for r in mfe_losses),mean_holding_intervals=mean([D(r['held_intervals']) for r in closed]),cross_cohort_exits=sum(r['cross_cohort_exit'] for r in closed))
def funnel(symbol,book,cost,data,records):
 native=cost+'_STOP_FIRST_NATIVE';decisions=defaultdict(list)
 for d in data['decisions']:
  if d['book']==book and d['path']==native:decisions[d['session']].append(d['reason'])
 byentry={(r['episode_id'],r['entry']):r for r in records};out=[]
 for s in data['signals']:
  if not s[book.lower()] or not s['engine_decision_allowed']:continue
  key=s['episode_id'],s['order_session'];status='FILLED' if key in byentry else '|'.join(sorted(set(decisions[s['order_session']]))) if s['order_session'] in decisions else None
  if status is None:
   held=any(r['episode_id']==s['episode_id'] and r['entry']<s['order_session'] and (not r['exit'] or s['order_session']<=r['exit']) for r in records)
   status='OCCUPIED_OR_SAME_DAY_EXIT' if held else 'UNEXPLAINED_NOT_FILLED'
  out.append(dict(symbol=symbol,book=book,cost=cost,source_session=s['source_session'],order_session=s['order_session'],status=status))
 return out

def worker(args):
 root,symbol,entry,h,cohorts=args;root=Path(root);p=root/'outputs/delivery-leadership-v1/stocks'/f'{symbol}.json.gz';assert sha(p)==h;data=gz(p);pp=root/entry['path'];assert sha(pp)==entry['sha256'];packet=gz(pp);epmap={e['episode_id']:e for e in packet.get('episodes',[])};records=[];stock=[];periods=[];years=[];funnels=[]
 with localcontext() as c:
  c.prec=60
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    path=cost+'_STOP_FIRST_NATIVE';claims={x['episode_id']:x for x in data['claims'] if x['book']==book and x['path']==path};rr=[]
    for ep in data['details'][book+'_'+cost]:
     r=ep['paths'][path];raw=epmap[ep['episode_id']]
     rr.extend(closed_record(symbol,book,cost,raw,t,cohorts) for t in r['trades'])
     if r['ending_position']:
      pos=r['ending_position'];proxy=dict(raw,window=ep['window']);rr.append(pending_record(symbol,book,cost,proxy,pos,claims.get(ep['episode_id']),cohorts))
    records+=rr;ss=stats(rr);original=next(x for x in data['stock_rows'] if x['book']==book and x['path']==path)
    assert ss['filled_entries']==original['filled_entries'];assert ss['closed_trades']==original['closed_trades'];assert ss['net_pnl']==D(original['closed_net_pnl']);assert ss['unresolved_entries']==original['unresolved_boundary_claims']
    stock.append(dict(symbol=symbol,book=book,cost=cost,source_status=original['status'],source_flags=original['data_flags'],**ss))
    for name in cohorts:periods.append(dict(symbol=symbol,book=book,cost=cost,entry_cohort=name,**stats([r for r in rr if r['entry_cohort']==name])))
    if book=='SETUP' and cost=='CENTRAL':
     for y in range(2000,2027):years.append(dict(symbol=symbol,entry_year=y,**stats([r for r in rr if r['entry_year']==str(y)])))
    funnels+=funnel(symbol,book,cost,data,rr)
  # Exact common-entry check, not a re-evaluation of changed execution.
  a={(x['episode_id'],x['entry']):x for x in records if x['book']=='REFERENCE' and x['cost']=='CENTRAL'};b=[x for x in records if x['book']=='SETUP' and x['cost']=='CENTRAL'];common=0;unmatched=0
  for x in b:
   old=a.get((x['episode_id'],x['entry']))
   if old is None:unmatched+=1;continue
   assert old['outcome']==x['outcome'] and old['exit']==x['exit'] and old['net_pnl']==x['net_pnl'];common+=1
  return dict(symbol=symbol,records=records,stock=stock,periods=periods,years=years,funnel=funnels,matching=dict(symbol=symbol,common_central_entries=common,setup_entries_not_in_reference=unmatched),source_flags=data['source_flags'])
def serial(v):
 if isinstance(v,D):return str(v)
 if isinstance(v,dict):return {k:serial(x) for k,x in v.items()}
 if isinstance(v,list):return [serial(x) for x in v]
 return v

def run(out,workers=4):
 out=Path(out).resolve();plan=json.loads((out/'analysis_plan.json').read_text());start=time.monotonic();symbols=sorted(plan['raw_packets']);records=[];stock=[];periods=[];years=[];funnels=[];matching=[]
 code=Path(__file__);snapshot=out/'executed_analysis.py';assert not snapshot.exists(),'Preserve previous completed attempt';snapshot.write_bytes(code.read_bytes());plan['analysis_code_sha256']=sha(snapshot);(out/'execution_manifest.json').write_text(json.dumps(plan,indent=2)+'\n')
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(worker,(str(ROOT),s,plan['raw_packets'][s],plan['source_pins'][f'outputs/delivery-leadership-v1/stocks/{s}.json.gz'],plan['entry_cohorts'])) for s in symbols]
  for i,f in enumerate(as_completed(fs),1):
   r=f.result();records+=r['records'];stock+=r['stock'];periods+=r['periods'];years+=r['years'];funnels+=r['funnel'];matching.append(r['matching'])
   if i%50==0:print(i,'/',len(symbols),flush=True)
 with localcontext() as c:
  c.prec=60
  # Group summaries use counts and R diagnostics, never pooled universe PF.
  def summary(label,rr,**extra):
   s=stats(rr);s.pop('PF');s.pop('gross_PF');per=defaultdict(list)
   for r in rr:per[r['symbol']].append(r)
   means=[stats(v)['mean_net_R'] for v in per.values() if stats(v)['closed_trades']]
   return dict(group=label,**extra,**s,median_stock_mean_net_R=statistics.median(means) if means else None,stocks_with_closed_trades=len(means))
  overall=[];cohort=[];annual=[];breakdown=[]
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    rr=[r for r in records if r['book']==book and r['cost']==cost];overall.append(summary('ALL',rr,book=book,cost=cost))
    for name in plan['entry_cohorts']:cohort.append(summary(name,[r for r in rr if r['entry_cohort']==name],book=book,cost=cost))
    for y in range(2000,2027):annual.append(summary(str(y),[r for r in rr if r['entry_year']==str(y)],book=book,cost=cost))
    if book=='SETUP':
     for field in ['exit_reason','duration_band','leadership_band','distance_band','gap_band']:
      for group in sorted({str(r.get(field,'CENSORED')) for r in rr}):breakdown.append(summary(group,[r for r in rr if str(r.get(field,'CENSORED'))==group],book=book,cost=cost,dimension=field))
  refsplit=[]
  for cost in ['CENTRAL','HEAVY']:
   for leading in [True,False]:refsplit.append(summary('LEADER' if leading else 'NONLEADER',[r for r in records if r['book']=='REFERENCE' and r['cost']==cost and r['leader_at_entry']==leading],cost=cost))
  # Stock-wise, same reference-book entry process; still observational.
  refstock=[]
  for symbol in symbols:
   for label,lead in [('LEADER',True),('NONLEADER',False)]:refstock.append(dict(symbol=symbol,reference_entry_group=label,**stats([r for r in records if r['symbol']==symbol and r['book']=='REFERENCE' and r['cost']=='CENTRAL' and r['leader_at_entry']==lead])))
 for name,rs in [('trade_diagnostics.csv',records),('stock_diagnostics.csv',stock),('stock_entry_cohorts.csv',periods),('stock_yearly_setup_central.csv',years),('execution_funnel.csv',funnels),('common_entry_matching.csv',matching),('overall_diagnostics.csv',overall),('later_period_summary.csv',cohort),('yearly_summary.csv',annual),('failure_breakdown.csv',breakdown),('reference_leadership_split.csv',refsplit),('stock_reference_leadership_split.csv',refstock),('open_unresolved_entries.csv',[r for r in records if r['net_R'] is None])]:writecsv(out/name,serial(rs))
 for p,h in plan['source_pins'].items():assert sha(ROOT/p)==h,p
 assert sha(snapshot)==plan['analysis_code_sha256']==sha(code)
 states=Counter(x['status'] for x in funnels);assert not states['UNEXPLAINED_NOT_FILLED'],states
 result=dict(status='COMPLETE_READ_ONLY_DIAGNOSTICS',stocks=500,native_entry_records=len(records),native_closed_trades=sum(r['net_R'] is not None for r in records),source_artifacts_unchanged=len(plan['source_pins']),overall=serial(overall),entry_cohorts=serial(cohort),reference_entry_split=serial(refsplit),execution_status_counts=dict(states),common_entry_count=sum(x['common_central_entries'] for x in matching),setup_entries_without_reference_match=sum(x['setup_entries_not_in_reference'] for x in matching),elapsed_seconds=round(time.monotonic()-start,1),rules_changed=False,engine_rerun=False,frontend_changed=False,no_calibrated_probability_or_edge_claim=True)
 (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',default='outputs/delivery-leadership-diagnostics-v1');p.add_argument('--workers',type=int,default=4);a=p.parse_args();run(ROOT/a.out,a.workers)
