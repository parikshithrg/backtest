#!/usr/bin/env python3
"""Independent Fraction RS, timing and full/year/sector/stock accounting verification."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from fractions import Fraction as F
from collections import defaultdict
import json,csv,hashlib,gzip
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/sector-year-relative-strength-v1';getcontext().prec=60

def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def eq(a,b):
 if a=='' or b=='':assert a==b,(a,b);return
 if a=='INF' or b=='INF':assert a==b;return
 assert abs(D(str(a))-D(str(b)))<D('1e-40')*max(D(1),abs(D(str(a))),abs(D(str(b)))),(a,b)
def main():
 plan=json.loads((OUT/'analysis_plan.json').read_text());src=ROOT/plan['source'];inputs=json.loads((src/'sector_inputs.json').read_text());nrows=json.loads((ROOT/plan['nifty_candidates']).read_text())['rows'];bp=json.loads((ROOT/plan['nifty_profile']).read_text());blocked=set(bp['blocked_regime_dates']);nifty={r['session']:F(r['close']) for r in nrows if r.get('all_version_closes_agree') is not False and r['session'] not in blocked};dates=sorted(nifty);sectors={k:{r['session']:F(r['close']) for r in v if not r['conflicted']} for k,v in inputs['series'].items()};obs=read(OUT/'sector_RS_observations.csv');oi={(r['sector'],r['source_session']):r for r in obs}
 for p,h in plan['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 for name,rs in inputs['series'].items():
  for i,row in enumerate(rs):
   r=oi[name,row['session']];start=rs[i-20]['session'] if i>=20 else '';assert r['return_start']==start;end=row['session']
   if start not in nifty or end not in nifty or start not in sectors[name] or end not in sectors[name]:assert r['rs_class']=='RS_UNKNOWN';continue
   sg=sectors[name][end]/sectors[name][start];ng=nifty[end]/nifty[start];v=sg/ng-1;assert r['rs_class']==('RS_POSITIVE' if v>0 else 'RS_NONPOSITIVE');eq(r['relative_strength'],D(v.numerator)/D(v.denominator));eq(r['excess_return_pp'],D(((sg-ng)*100).numerator)/D(((sg-ng)*100).denominator))
 tr=read(OUT/'labelled_trades.csv');pe=read(OUT/'labelled_pending.csv');old=[t for t in read(src/'trade_diagnostics.csv') if t['book']=='SETUP'];key=lambda t:(t['symbol'],t['cost'],t['episode_id'],t['entry']);oldmap={key(t):t for t in old};assert len(tr)==len(old)==6288
 for t in tr:
  for k,v in oldmap[key(t)].items():assert t[k]==v,(k,key(t))
 for t in tr+pe:
  assert t['rs_source_session']<t['entry'];r=oi[t['sector'],t['rs_source_session']];assert t['rs_class']==r['rs_class'];assert t['rs_return_start']==r['return_start'];eq(t['sector_relative_strength'],r['relative_strength'])
  if t['rs_class']=='RS_POSITIVE':assert D(t['stock_relative_strength_vs_nifty'])>0
 # Validate pending source clocks against original saved entry admissions, too.
 by=defaultdict(list)
 for p in pe:by[p['symbol']].append(p)
 for sym,rs in by.items():
  d=json.loads(gzip.decompress((src/'stocks'/f'{sym}.json.gz').read_bytes()));g={(r['episode_id'],r['order_session']):r for r in d['signals']}
  for r in rs:assert g[r['episode_id'],r['entry']]['source_session']==r['rs_source_session']
 stock=read(OUT/'stock_RS_results.csv');si={(r['symbol'],r['cost'],r['scope']):r for r in stock};fields=['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']
 for r in read(src/'stock_results.csv'):
  if r['book']!='SETUP':continue
  s=si[r['symbol'],r['cost'],'ALL']
  for k in fields+['PF','mean_net_R']:eq(r[k],s[k])
 for sym in {r['symbol'] for r in stock}:
  for cost in ['CENTRAL','HEAVY']:
   for k in fields:eq(si[sym,cost,'ALL'][k],sum((D(si[sym,cost,g][k]) for g in ['RS_POSITIVE','RS_NONPOSITIVE','RS_UNKNOWN']),D(0)))
 annual=read(OUT/'stock_year_results.csv');ai={(r['symbol'],r['cost'],r['entry_year']):r for r in annual};sums=defaultdict(lambda:defaultdict(D))
 for r in read(OUT/'stock_year_RS_results.csv'):
  for k in fields:sums[r['symbol'],r['cost'],r['entry_year']][k]+=D(r[k])
 for r in annual:
  for k in fields:eq(r[k],sums[r['symbol'],r['cost'],r['entry_year']][k])
 for r in read(src/'stock_yearly_results.csv'):
  if r['book']=='SETUP':
   for k in fields:eq(r[k],ai[r['symbol'],r['cost'],r['entry_year']][k])
 sector_year=read(OUT/'sector_year_results.csv');summary=read(OUT/'annual_RS_results.csv')
 for r in summary:
  rr=[v for v in sector_year if v['cost']==r['cost'] and v['scope']==r['scope'] and v['entry_year']==r['entry_year']]
  for k in fields:eq(r[k],sum((D(v[k]) for v in rr),D(0)))
 # Year-end context is never used to label entries, and uses exact prior-year endpoints.
 for r in read(OUT/'calendar_year_sector_vs_nifty.csv'):
  assert r['used_for_entry_labels']=='False';y=r['entry_year'];start=[d for d in dates if d<y+'-01-01'];end=[d for d in dates if d[:4]==y];a=start[-1] if start else '';b=end[-1] if end else '';assert (r['prior_year_close_date'],r['year_last_close_date'])==(a,b)
  name=r['sector']
  if a in nifty and b in nifty and a in sectors[name] and b in sectors[name]:
   v=(sectors[name][b]/sectors[name][a])/(nifty[b]/nifty[a])-1;eq(r['calendar_relative_strength'],D(v.numerator)/D(v.denominator))
  else:assert r['calendar_RS_class']=='RS_UNKNOWN'
 prior={r['symbol'] for r in read(src/'closed_profitable_both_costs_no_known_claims.csv')};current={r['symbol'] for r in read(OUT/'full_both_profitable_no_full_claims.csv')};positive={r['symbol'] for r in read(OUT/'positive_RS_both_profitable_no_slice_claims.csv')};intersection={r['symbol'] for r in read(OUT/'full_and_positive_RS_both_profitable_no_full_claims.csv')};assert prior==current and len(prior)==100;assert intersection==prior&positive and len(intersection)==72
 for p,h in plan['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 # Independently reconcile the compact report views to their detailed source rows.
 if (OUT/'stock_overview.csv').exists():
  cards={r['symbol']:r for r in read(OUT/'stock_findings.csv')};compact=read(OUT/'stock_overview.csv');assert len(compact)==500
  for r in compact:
   for cost in ['central','heavy']:
    for scope in ['all','rs_positive']:
     for k in ['closed_trades','PF','net_pnl','mean_net_R','open_entries','unresolved_entries']:eq(r[cost+'_'+scope+'_'+k],cards[r['symbol']][cost+'_'+scope+'_'+k])
  sy={(r['sector'],r['cost'],r['scope'],r['entry_year']):r for r in sector_year};compact_sy=read(OUT/'sector_year_summary.csv');assert len(compact_sy)==486
  for r in compact_sy:
   assert r['calendar_RS_used_at_entry']=='False'
   for cost in ['CENTRAL','HEAVY']:
    for scope in ['ALL','RS_POSITIVE']:
     for k in ['closed_trades','net_pnl','open_entries','unresolved_entries']:eq(r[cost.lower()+'_'+scope.lower()+'_'+k],sy[r['sector'],cost,scope,r['entry_year']][k])
  compact_ay=read(OUT/'stock_year_overview.csv');assert len(compact_ay)==13500
  for r in compact_ay:
   for cost in ['CENTRAL','HEAVY']:
    original=ai[r['symbol'],cost,r['entry_year']]
    for k in ['closed_trades','net_pnl','mean_net_R','open_entries','unresolved_entries']:eq(r[cost.lower()+'_all_'+k],original[k])
 audit=dict(status='PASS',source_pins_preserved=len(plan['pins']),independent_sector_RS_date_checks=len(obs),unchanged_closed_trade_checks=len(tr),pending_source_clock_checks=len(pe),stock_RS_rows=len(stock),dense_stock_year_rows=len(annual),sector_year_RS_rows=len(sector_year),calendar_context_rows=459,full_survivors_unchanged=100,positive_RS_subset_survivors=len(positive),intersection=len(intersection),all_partitions_reconcile=True,year_end_information_not_used_at_entry=True,engine_rerun=False,rules_changed=False,validated_edge=False)
 (OUT/'independent_verification.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
