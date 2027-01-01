#!/usr/bin/env python3
"""Independent output/accounting reconciliation; does not import diagnostic calculations."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from collections import defaultdict
import csv,json,gzip,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/delivery-latest-losses-v1';getcontext().prec=60

def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def eq(a,b):
 if a=='' or b=='':assert a==b,(a,b);return
 if a=='INF' or b=='INF':assert a==b,(a,b);return
 assert abs(D(a)-D(b))<D('1e-40')*max(D(1),abs(D(a)),abs(D(b))),(a,b)
def main():
 plan=json.loads((OUT/'analysis_plan.json').read_text());src=ROOT/plan['source']
 for p,h in plan['pins'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
 periods={(r['symbol'],r['cost'],r['period']):r for r in rows(OUT/'stock_periods.csv')};annual={(r['symbol'],r['cost'],r['period']):r for r in rows(OUT/'stock_yearly.csv')};cards=rows(OUT/'stock_findings.csv');assert len(cards)==500
 prev=ROOT/'outputs/delivery-corrected-robustness-v1';count=0
 for r in rows(prev/'stock_yearly.csv'):
  x=annual[r['symbol'],r['cost'],'YEAR_'+r['entry_year']]
  for k in ['closed_trades','net_pnl','PF','mean_net_R','sum_net_R','open_entries','unresolved_entries']:eq(r[k],x[k])
  count+=1
 for r in rows(prev/'stock_entry_cohorts.csv'):
  mapping={'EARLY_2000_2015':'EARLY_2000_2015','LATER_2016_2019':'MID_2016_2019','LATEST_2024_2026':'LATEST_2024_2026'}
  if r['entry_cohort'] not in mapping:continue
  x=periods[r['symbol'],r['cost'],mapping[r['entry_cohort']]]
  for k in ['closed_trades','net_pnl','PF','mean_net_R','sum_net_R','open_entries','unresolved_entries']:eq(r[k],x[k])
 trades=rows(OUT/'trade_diagnostics.csv');by=defaultdict(list)
 for t in trades:by[t['symbol'],t['cost']].append(t)
 source_trade_checks=0
 for sym in sorted(r['symbol'] for r in cards):
  data=json.loads(gzip.decompress((src/'stocks'/f'{sym}.json.gz').read_bytes()))
  for cost in ['CENTRAL','HEAVY']:
   original=[t for ep in data['details']['SETUP_'+cost] for t in ep['paths'][cost+'_STOP_FIRST_NATIVE']['trades']];saved=by[sym,cost];assert len(original)==len(saved)
   for a,b in zip(original,saved):
    assert (a['entry']['session'],a['exit']['session'],a['exit']['reason'])==(b['entry'],b['exit'],b['exit_reason'])
    risk=D(a['entry']['quantity'])*(D(a['entry']['price'])-D(a['entry']['stop']))
    for k,original_key in [('net_pnl','net_pnl'),('gross_pnl','gross_pnl'),('charges','model_costs')]:eq(a[original_key],b[k])
    for k,orig in [('net_R','net_pnl'),('gross_R','gross_pnl'),('charge_R','model_costs')]:eq(str(D(a[orig])/risk),b[k])
    source_trade_checks+=1
   full=periods[sym,cost,'FULL']
   for metric in ['closed_trades','net_pnl','sum_net_R','sum_gross_R','sum_charge_R','open_entries','unresolved_entries']:
    eq(full[metric],str(sum((D(annual[sym,cost,'YEAR_'+str(y)][metric]) for y in range(2000,2027)),D(0))))
   latest=periods[sym,cost,'LATEST_2024_2026'];prior=periods[sym,cost,'PRIOR_2020_2023']
   for label,ys in [('LATEST_2024_2026',range(2024,2027)),('PRIOR_2020_2023',range(2020,2024)),('MATURE_2024_2025',range(2024,2026))]:
    for k in ['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']:eq(periods[sym,cost,label][k],str(sum((D(annual[sym,cost,'YEAR_'+str(y)][k]) for y in ys),D(0))))
 # Independent summary sums and mean=weighted annual sum / closed count.
 for r in rows(OUT/'period_summary.csv')+rows(OUT/'yearly_summary.csv'):
  source=annual if r['period'].startswith('YEAR_') else periods;rr=[v for (s,c,p),v in source.items() if c==r['cost'] and p==r['period']]
  for k in ['closed_trades','net_pnl','sum_net_R','sum_gross_R','sum_charge_R','open_entries','unresolved_entries','stops','targets','trend_exits','fast_stops']:eq(r[k],str(sum((D(v[k]) for v in rr),D(0))))
  if int(r['closed_trades']):
   for avg,total in [('mean_net_R','sum_net_R'),('mean_gross_R','sum_gross_R'),('mean_charge_R','sum_charge_R')]:eq(r[avg],str(D(r[total])/D(r['closed_trades'])))
 loss=rows(OUT/'latest_losing_trades.csv');assert len(loss)==sum(t['entry']>='2024-01-01' and D(t['net_pnl'])<0 for t in trades)
 pending=rows(OUT/'pending_entries.csv');assert len(pending)==sum(int(r['open_entries'])+int(r['unresolved_entries']) for r in periods.values() if r['period']=='FULL')
 audit=dict(status='PASS',source_pins_preserved=len(plan['pins']),stock_findings=500,source_closed_trade_checks=source_trade_checks,prior_year_rows_reconciled=count,stock_period_rows=len(periods),pending_entries=len(pending),latest_losing_trade_rows=len(loss),rules_changed=False,engine_rerun=False,frontend_changed=False)
 (OUT/'independent_verification.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
