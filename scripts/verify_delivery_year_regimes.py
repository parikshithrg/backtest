#!/usr/bin/env python3
"""Independent label arithmetic, source clocks and complete partition checks."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from fractions import Fraction as F
from collections import defaultdict
import csv,json,hashlib,gzip,statistics,math
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/delivery-year-regimes-v1';getcontext().prec=60

def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def eq(a,b):
 if a=='' or b=='':assert a==b,(a,b);return
 if a=='INF' or b=='INF':assert a==b;return
 assert abs(D(a)-D(b))<D('1e-40')*max(D(1),abs(D(a)),abs(D(b))),(a,b)
def main():
 plan=json.loads((OUT/'analysis_plan.json').read_text());pol=json.loads((ROOT/plan['policy']).read_text());candidate=json.loads((ROOT/pol['benchmark_candidates']).read_text())['rows'];labels={r['session']:r for r in read(OUT/'benchmark_labels.csv')};prices=[F(r['close']) for r in candidate];checks=0
 for p,h in plan['pins'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
 # Independent Fraction SMA and float sample standard deviation; actual source has no conflicts/blocked dates.
 assert all(r['all_version_closes_agree'] for r in candidate)
 assert not json.loads((ROOT/pol['benchmark_profile']).read_text())['blocked_regime_dates']
 for i,r in enumerate(candidate):
  x=labels[r['session']]
  if i>=219:
   sma=sum(prices[i-199:i+1],F(0))/200;lag=sum(prices[i-219:i-19],F(0))/200
   state=('ABOVE_' if prices[i]>sma else 'NOT_ABOVE_')+('RISING_200' if sma>lag else 'NONRISING_200');assert x['trend']==state
   eq(x['sma200'],str(D(sma.numerator)/D(sma.denominator)));eq(x['sma200_lag20'],str(D(lag.numerator)/D(lag.denominator)))
  else:assert x['trend']=='UNKNOWN'
  if i>=20:
   returns=[float(prices[j]/prices[j-1]-1) for j in range(i-19,i+1)];v=statistics.stdev(returns)*math.sqrt(252);assert abs(v-float(x['vol20_annualized']))<1e-12;assert x['volatility']==('VOL_GT20' if v>.20 else 'VOL_LE20');assert abs(v-.20)>1e-12
  else:assert x['volatility']=='UNKNOWN'
  checks+=1
 src=ROOT/plan['diagnostic_source'];orig=read(src/'trade_diagnostics.csv');tr=read(OUT/'labelled_trades.csv');pe=read(OUT/'labelled_pending.csv');assert len(orig)==len(tr)==5432
 key=lambda r:(r['symbol'],r['cost'],r['episode_id'],r['entry'])
 before={key(r):r for r in orig};assert len(before)==len(tr)
 for t in tr:
  o=before[key(t)]
  for k,v in o.items():assert t[k]==v,(k,key(t))
 for t in tr+pe:
  assert t['regime_source_session']<t['entry'];label=labels[t['regime_source_session']]
  for k in ['trend','volatility','joint']:assert t[k]==label[k]
 # Compare each saved source fill for closed and pending entry label clocks.
 by=defaultdict(list)
 for t in tr+pe:by[t['symbol']].append(t)
 for sym,rs in by.items():
  d=json.loads(gzip.decompress((ROOT/plan['source']/'stocks'/f'{sym}.json.gz').read_bytes()));fills={}
  for cost in ['CENTRAL','HEAVY']:
   for ep in d['details']['SETUP_'+cost]:
    for f in ep['paths'][cost+'_STOP_FIRST_NATIVE']['fills']:
     if f['side']=='buy':fills[cost,ep['episode_id'],f['session']]=f
  for t in rs:assert fills[t['cost'],t['episode_id'],t['entry']]['setup_source_session']==t['regime_source_session']
 years=read(OUT/'yearly_results.csv');old={(r['cost'],r['period']):r for r in read(src/'yearly_summary.csv')}
 for r in years:
  o=old[r['cost'],'YEAR_'+r['entry_year']]
  for k in ['closed_trades','net_pnl','mean_net_R','sum_net_R','open_entries','unresolved_entries','stops','targets','trend_exits']:eq(r[k],o[k])
 # Every axis partitions the same book; never sum across the axes.
 yr=read(OUT/'year_regime_results.csv')
 for r in years:
  for axis in ['TREND','VOLATILITY','JOINT']:
   gg=[g for g in yr if g['cost']==r['cost'] and g['entry_year']==r['entry_year'] and g['axis']==axis]
   for k in ['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']:eq(r[k],str(sum((D(g[k]) for g in gg),D(0))))
 stock=read(OUT/'stock_regime_results.csv');sparse=read(OUT/'stock_year_regime_results.csv');assert len(stock)==17000
 sums=defaultdict(lambda:defaultdict(D))
 for r in sparse:
  for k in ['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']:sums[r['symbol'],r['cost'],r['axis'],r['regime']][k]+=D(r[k])
 for r in stock:
  for k in ['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']:eq(r[k],str(sums[r['symbol'],r['cost'],r['axis'],r['regime']][k]))
 assert (OUT/'stock_yearly_results.csv').read_bytes()==(src/'stock_yearly.csv').read_bytes()
 result=dict(status='PASS',source_pins_preserved=len(plan['pins']),independent_benchmark_date_checks=checks,unchanged_closed_trade_checks=len(tr),source_fill_clock_checks=len(tr)+len(pe),annual_rows=54,stock_regime_rows=17000,stock_year_regime_rows=len(sparse),all_axis_year_stock_partitions_reconcile=True,engine_rerun=False,filter_resimulation=False,validated_edge=False)
 (OUT/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
