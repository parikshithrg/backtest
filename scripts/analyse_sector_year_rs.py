#!/usr/bin/env python3
"""Read-only sector/year/higher-stress and causal relative-strength diagnostics."""
from pathlib import Path
from decimal import Decimal as D,getcontext,localcontext
from fractions import Fraction as F
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
import csv,json,gzip,hashlib,shutil,multiprocessing,time
from analyse_delivery_latest_losses import aggregate,writecsv
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/sector-year-relative-strength-v1'
SCOPES=('ALL','RS_POSITIVE','RS_NONPOSITIVE','RS_UNKNOWN');_PLAN=_RS=_GATES=_TRADES=_PENDING=None

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def dec(f):return str(D(f.numerator)/D(f.denominator))
def rs_values(sector_start,sector_end,nifty_start,nifty_end):
 if any(v is None for v in (sector_start,sector_end,nifty_start,nifty_end)):return dict(rs_class='RS_UNKNOWN',sector_return20='',nifty_return20='',relative_strength='',excess_return_pp='')
 vals=[F(v) for v in [sector_start,sector_end,nifty_start,nifty_end]]
 if min(vals)<=0:raise ValueError('Positive index closes required')
 a,b,c,d=vals;sg=b/a;ng=d/c;rs=sg/ng-1
 return dict(rs_class='RS_POSITIVE' if rs>0 else 'RS_NONPOSITIVE',sector_return20=dec(sg-1),nifty_return20=dec(ng-1),relative_strength=dec(rs),excess_return_pp=dec((sg-ng)*100))
def attach(t,g,rs):
 t=dict(t);source=g['source_session'];assert source<t['entry'];label=rs.get(t['sector'],{}).get(source)
 if label is None:label=dict(rs_class='RS_UNKNOWN',return_start='',relative_strength='',sector_return20='',nifty_return20='',excess_return_pp='')
 if label['rs_class']!='RS_UNKNOWN':
  assert label['return_start']==g['return_start'];assert abs(D(label['sector_return20'])-D(g['sector_return']))<D('1e-40');stock=D(g['stock_return']);ng=1+D(label['nifty_return20']);stock_rs=(1+stock)/ng-1
  if label['rs_class']=='RS_POSITIVE':assert stock_rs>0
 else:stock_rs=None
 t.update(rs_class=label['rs_class'],rs_source_session=source,rs_return_start=label['return_start'],sector_relative_strength=label['relative_strength'],nifty_return20=label['nifty_return20'],sector_excess_return_pp=label['excess_return_pp'],stock_relative_strength_vs_nifty=str(stock_rs) if stock_rs is not None else '',stock_outperforms_nifty=stock_rs>0 if stock_rs is not None else '',entry_year=t['entry'][:4]);return t

def worker(sym):
 getcontext().prec=60;src=ROOT/_PLAN['source'];data=json.loads(gzip.decompress((src/'stocks'/f'{sym}.json.gz').read_bytes()));gates={(g['episode_id'],g['order_session']):g for g in data['signals']};ts=[];ps=[];stock=[];annual=[];sparse=[];period=[]
 for cost in ['CENTRAL','HEAVY']:
  tt=[attach(t,gates[t['episode_id'],t['entry']],_RS) for t in _TRADES[sym,cost]];pp=[attach(p,gates[p['episode_id'],p['entry']],_RS) for p in _PENDING[sym,cost]];ts+=tt;ps+=pp
  sector=data['sector_index'] or 'UNMAPPED'
  for group in SCOPES:
   a=tt if group=='ALL' else [t for t in tt if t['rs_class']==group];b=pp if group=='ALL' else [p for p in pp if p['rs_class']==group];stock.append(dict(symbol=sym,sector=sector,cost=cost,scope=group,**aggregate(a,b),source_flags=json.dumps(data['source_flags'])))
   for y in range(2000,2027):
    aa=[t for t in a if t['entry_year']==str(y)];bb=[p for p in b if p['entry_year']==str(y)];r=dict(symbol=sym,sector=sector,cost=cost,scope=group,entry_year=y,**aggregate(aa,bb))
    if group=='ALL':annual.append(r)
    elif aa or bb:sparse.append(r)
   for name,(start,end) in _PLAN['cohorts'].items():period.append(dict(symbol=sym,sector=sector,cost=cost,scope=group,period=name,**aggregate([t for t in a if start<=t['entry']<=end],[p for p in b if start<=p['entry']<=end])))
 return ts,ps,stock,annual,sparse,period

def metrics(tt,pp,**tags):
 r=aggregate(tt,pp);r.pop('PF');ss=defaultdict(list)
 for t in tt:ss[t['symbol']].append(t)
 r.update(stocks_with_closed=len(ss),stocks_closed_profitable=sum(sum((D(t['net_pnl']) for t in ts),D(0))>0 for ts in ss.values()),stocks_fewer5=sum(len(ts)<5 for ts in ss.values()),distinct_signal_dates=len({t['rs_source_session'] for t in tt}),largest_signal_date_cluster=max(Counter(t['rs_source_session'] for t in tt).values(),default=0))
 return dict(**tags,**r)

def main():
 global _PLAN,_RS,_TRADES,_PENDING
 getcontext().prec=60;started=time.time();plan=json.loads((OUT/'analysis_plan.json').read_text());src=ROOT/plan['source'];inputs=json.loads((src/'sector_inputs.json').read_text());bp=json.loads((ROOT/plan['nifty_profile']).read_text());nrows=json.loads((ROOT/plan['nifty_candidates']).read_text())['rows'];blocked=set(bp['blocked_regime_dates']);nifty={r['session']:r['close'] for r in nrows if r.get('all_version_closes_agree') is not False and r['session'] not in blocked};nifty_dates=sorted(nifty)
 for p,h in plan['pins'].items():assert sha(Path(p))==h,p
 shutil.copy2(Path(__file__),OUT/'executed_analysis.py');rs={};obs=[];calendar=[]
 for name,rows in inputs['series'].items():
  rs[name]={};closes={r['session']:r['close'] for r in rows if not r['conflicted']}
  for i,r in enumerate(rows):
   start=rows[i-20]['session'] if i>=20 else '';end=r['session'];v=rs_values(closes.get(start),closes.get(end),nifty.get(start),nifty.get(end));v.update(sector=name,source_session=end,return_start=start);rs[name][end]=v;obs.append(v)
  for y in range(2000,2027):
   previous=[d for d in nifty_dates if d<str(y)+'-01-01'];during=[d for d in nifty_dates if d[:4]==str(y)];start=previous[-1] if previous else '';end=during[-1] if during else '';v=rs_values(closes.get(start),closes.get(end),nifty.get(start),nifty.get(end));calendar.append(dict(sector=name,entry_year=y,prior_year_close_date=start,year_last_close_date=end,sector_calendar_return=v['sector_return20'],nifty_calendar_return=v['nifty_return20'],calendar_relative_strength=v['relative_strength'],calendar_excess_return_pp=v['excess_return_pp'],calendar_RS_class=v['rs_class'],partial_year=y==2026,used_for_entry_labels=False))
 _PLAN=plan;_RS=rs;_TRADES=defaultdict(list);_PENDING=defaultdict(list)
 for t in read(src/'trade_diagnostics.csv'):
  if t['book']=='SETUP':_TRADES[t['symbol'],t['cost']].append(t)
 for p in read(src/'pending_entries.csv'):
  if p['book']=='SETUP':_PENDING[p['symbol'],p['cost']].append(p)
 symbols=sorted(r['symbol'] for r in read(src/'stock_findings.csv'));assert len(symbols)==500;tr=[];pe=[];stock=[];annual=[];sparse=[];period=[]
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as ex:
  for a,b,c,d,e,f in ex.map(worker,symbols):tr+=a;pe+=b;stock+=c;annual+=d;sparse+=e;period+=f
 sectors=sorted(set(inputs['mapping'].values())|{'UNMAPPED'});sector_full=[];sector_year=[];overall=[];annual_rs=[]
 for cost in ['CENTRAL','HEAVY']:
  for group in SCOPES:
   tt=[t for t in tr if t['cost']==cost and (group=='ALL' or t['rs_class']==group)];pp=[p for p in pe if p['cost']==cost and (group=='ALL' or p['rs_class']==group)];overall.append(metrics(tt,pp,cost=cost,scope=group))
   for y in range(2000,2027):annual_rs.append(metrics([t for t in tt if t['entry_year']==str(y)],[p for p in pp if p['entry_year']==str(y)],cost=cost,scope=group,entry_year=y))
   for name in sectors:
    a=[t for t in tt if t['sector']==name];b=[p for p in pp if p['sector']==name];sector_full.append(metrics(a,b,sector=name,cost=cost,scope=group))
    for y in range(2000,2027):sector_year.append(metrics([t for t in a if t['entry_year']==str(y)],[p for p in b if p['entry_year']==str(y)],sector=name,cost=cost,scope=group,entry_year=y))
 ix={(r['symbol'],r['cost'],r['scope']):r for r in stock};px={(r['symbol'],r['cost'],r['scope'],r['period']):r for r in period};cards=[]
 for sym in symbols:
  r=dict(symbol=sym,sector=ix[sym,'CENTRAL','ALL']['sector'],source_flags=ix[sym,'CENTRAL','ALL']['source_flags'])
  for cost in ['CENTRAL','HEAVY']:
   for group in SCOPES:
    st=ix[sym,cost,group]
    for k,v in st.items():
     if k not in ['symbol','sector','cost','scope','source_flags']:r[cost.lower()+'_'+group.lower()+'_'+k]=v
    for name in plan['cohorts']:
     s=px[sym,cost,group,name]
     for k in ['closed_trades','PF','net_pnl','mean_net_R','open_entries','unresolved_entries']:r[cost.lower()+'_'+group.lower()+'_'+name.lower()+'_'+k]=s[k]
  for group in SCOPES:
   a,b=ix[sym,'CENTRAL',group],ix[sym,'HEAVY',group];r[group.lower()+'_closed_profit_both']=int(a['closed_trades'])>0 and int(b['closed_trades'])>0 and D(a['net_pnl'])>0 and D(b['net_pnl'])>0;r[group.lower()+'_no_known_claims']=int(a['unresolved_entries'])+int(b['unresolved_entries'])==0;r[group.lower()+'_no_open']=int(a['open_entries'])+int(b['open_entries'])==0
  r['full_profit_both_no_full_claims']=r['all_closed_profit_both'] and r['all_no_known_claims'];r['positive_RS_profit_both_no_slice_claims']=r['rs_positive_closed_profit_both'] and r['rs_positive_no_known_claims'];r['full_and_positive_RS_both_profitable_no_full_claims']=r['full_profit_both_no_full_claims'] and r['positive_RS_profit_both_no_slice_claims'];cards.append(r)
 sector_cards=[];sx={(r['sector'],r['cost'],r['scope']):r for r in sector_full};cal={(r['sector'],r['entry_year']):r for r in calendar}
 for sector in sectors:
  r=dict(sector=sector)
  for cost in ['CENTRAL','HEAVY']:
   for group in SCOPES:
    for k,v in sx[sector,cost,group].items():
     if k not in ['sector','cost','scope']:r[cost.lower()+'_'+group.lower()+'_'+k]=v
  for group in ['ALL','RS_POSITIVE']:
   a,b=sx[sector,'CENTRAL',group],sx[sector,'HEAVY',group];r[group.lower()+'_closed_profit_both']=int(a['closed_trades'])>0 and int(b['closed_trades'])>0 and D(a['net_pnl'])>0 and D(b['net_pnl'])>0
  sector_cards.append(r)
 for file,rows in [('sector_RS_observations.csv',obs),('calendar_year_sector_vs_nifty.csv',calendar),('labelled_trades.csv',tr),('labelled_pending.csv',pe),('stock_RS_results.csv',stock),('stock_year_results.csv',annual),('stock_year_RS_results.csv',sparse),('stock_period_RS_results.csv',period),('sector_results.csv',sector_full),('sector_year_results.csv',sector_year),('overall_RS_descriptive.csv',overall),('annual_RS_results.csv',annual_rs),('stock_findings.csv',cards),('sector_findings.csv',sector_cards)]:writecsv(OUT/file,rows)
 lists={'full_both_profitable_no_full_claims.csv':[r for r in cards if r['full_profit_both_no_full_claims']],'positive_RS_both_profitable_no_slice_claims.csv':[r for r in cards if r['positive_RS_profit_both_no_slice_claims']],'full_and_positive_RS_both_profitable_no_full_claims.csv':[r for r in cards if r['full_and_positive_RS_both_profitable_no_full_claims']]}
 for file,rows in lists.items():writecsv(OUT/file,rows)
 # Include annual sector-vs-Nifty returns alongside every sector/year/scenario/scope statistic.
 joined=[]
 for r in sector_year:
  c=cal.get((r['sector'],r['entry_year']),{});joined.append(dict(r,**{k:v for k,v in c.items() if k not in ['sector','entry_year']}))
 writecsv(OUT/'sector_year_with_relative_strength.csv',joined)
 for p,h in plan['pins'].items():assert sha(Path(p))==h,p
 summary=dict(status='COMPLETE_READ_ONLY_SECTOR_YEAR_RS_DIAGNOSTIC',stocks=500,setup_closed_trades=len(tr),setup_pending_entries=len(pe),source_pins_preserved=len(plan['pins']),rs_closed_counts=dict(Counter(t['rs_class'] for t in tr)),rs_pending_counts=dict(Counter(p['rs_class'] for p in pe)),positive_sector_RS_stock_also_outperforms_nifty=all(t['stock_outperforms_nifty'] for t in tr if t['rs_class']=='RS_POSITIVE'),stock_list_counts={k:len(v) for k,v in lists.items()},sector_year_rows=len(sector_year),stock_year_rows=len(annual),stock_year_RS_sparse_rows=len(sparse),engine_rerun=False,rules_changed=False,selected_RS_filter=None,validated_edge=False,elapsed_seconds=round(time.time()-started,2));(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(OUT/'execution_manifest.json').write_text(json.dumps(dict(plan_sha256=sha(OUT/'analysis_plan.json'),code_sha256=sha(OUT/'executed_analysis.py'),workers=4),indent=2)+'\n');print(json.dumps(summary))
if __name__=='__main__':main()
