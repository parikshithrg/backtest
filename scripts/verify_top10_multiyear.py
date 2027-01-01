#!/usr/bin/env python3
"""Check persistence labels against original closed-trade attribution, independently."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import sys,csv,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import verify_pins,atomic_json
from backtests.execution_terms import context
SRC=ROOT/'outputs/top10-yearly-results-v1';OUT=ROOT/'outputs/top10-multiyear-stability-v1'
def read(p):return list(csv.DictReader(Path(p).open()))
def load(p):return json.loads(Path(p).read_text())
def main():
 verify_pins(load(OUT/'preservation_pins.json'));verify_pins(load(ROOT/'outputs/top10-marketcap-strategies-v1/manifest.json')['pins']);ledger=read(SRC/'closed_trade_attribution.csv');counts=Counter();groups=defaultdict(list)
 for t in ledger:groups[t['symbol'],t['strategy'],t['book'],t['cost']].append(t)
 published=read(ROOT/'outputs/top10-marketcap-strategies-v1/published_stock_wise_results.csv');base={(r['symbol'],r['strategy'],r['book'],r['cost']):r for r in published};outputs={}
 with localcontext(context()):
  for basis,date in [('exit','exit_date'),('entry','entry_date')]:
   fs=read(OUT/f'{basis}_year_combinations.csv');assert len(fs)==143;outputs[basis]=fs
   prs=read(OUT/f'{basis}_year_period_results.csv');assert len(prs)==858;periods={};period_lookup={}
   for r in prs:
    k=r['symbol'],r['strategy'],r['book'],r['cost'];ts=groups[k];yy=lambda t:int(t[date][:4]);keep=[t for t in ts if r['period']=='FULL' or r['period']=='EARLIER' and yy(t)<=2023 or r['period']=='RECENT' and yy(t)>=2024];n=len(keep);g=sum((max(D(t['net_pnl']),D(0)) for t in keep),D(0));l=sum((max(-D(t['net_pnl']),D(0)) for t in keep),D(0));net=g-l
    if r['closed_trades']=='':assert n==0 and r['net_profit_INR']==''
    else:
     assert int(r['closed_trades'])==n and D(r['net_profit_INR'])==net;assert D(r['closed_gains_INR'])==g and D(r['closed_losses_INR'])==l;assert r['profit_factor']==(str(g/l) if l else 'INF' if g else '')
     if 0<n<20:assert r['sample_flag']=='SMALL_SAMPLE_LT20';counts['small_period_flags']+=1
    periods[(*k,r['period'])]=(n,net);period_lookup[(*k,r['period'])]=r
    counts['source_period_metric_checks']+=1
   sourceyears=read(SRC/f'yearly_{basis}_long.csv');yearmap={(r['symbol'],r['strategy'],r['book'],r['cost'],r['year']):r for r in sourceyears};ys=read(OUT/f'{basis}_year_signs.csv');assert len(ys)==2871
   for r in ys:
    k=r['symbol'],r['strategy'],r['book'];vals=[]
    for c in ['CENTRAL','HEAVY']:
     tt=[t for t in groups[(*k,c)] if t[date][:4]==r['year']];n=len(tt);net=sum((D(t['net_pnl']) for t in tt),D(0));vals.append((n,net))
     old=yearmap[*k,c,r['year']]
     for field in ['profit_factor','closed_trades','net_profit_INR','coverage_state','flags','open_positions_at_period_end','unresolved_positions_at_period_end','snapshot_unresolved_positions','snapshot_terminal_open_positions','source_data_flags']:assert r[c.lower()+'_'+field]==old[field]
    state='NOT_ACTIVE_BOTH_COSTS' if not all(n>0 for n,p in vals) else 'POSITIVE_BOTH' if all(p>0 for n,p in vals) else 'NEGATIVE_BOTH' if all(p<0 for n,p in vals) else 'ZERO_OR_COST_SENSITIVE'
    assert r['comparison']==state;counts['source_year_sign_and_flag_checks']+=1
   for r in fs:
    k=r['symbol'],r['strategy'],r['book'];years=range(2000 if r['timeframe']=='DAILY' else 2015,2027);good=[];bad=[];active=[];sensitive=[]
    for y in years:
     pair=[]
     for c in ['CENTRAL','HEAVY']:
      ts=[t for t in groups[(*k,c)] if int(t[date][:4])==y];pair.append((len(ts),sum((D(t['net_pnl']) for t in ts),D(0))))
     if all(n>0 for n,p in pair):
      active.append(y)
      if all(p>0 for n,p in pair):good.append(y)
      elif all(p<0 for n,p in pair):bad.append(y)
      else:sensitive.append(y)
    for field,expected in [('positive_years_both',good),('negative_years_both',bad),('active_years_both',active),('cost_sensitive_or_zero_years',sensitive),('positive_recent_years_both',[y for y in good if y>=2024])]:assert json.loads(r[field])==expected
    for p in ['EARLIER','RECENT','FULL']:
     for c in ['CENTRAL','HEAVY']:
      pr=period_lookup[(*k,c,p)]
      for field in ['profit_factor','closed_trades','net_profit_INR','closed_gains_INR','closed_losses_INR','sample_flag','source_observed_years','conditional_coverage_years','closed_trade_years','no_performance_years']:assert r[p.lower()+'_'+c.lower()+'_'+field]==pr[field]
      counts['combination_period_fields']+=1
    multi=len(good)>=2;continuity=multi and all(periods[(*k,c,p)][0]>0 and periods[(*k,c,p)][1]>0 for c in ['CENTRAL','HEAVY'] for p in ['EARLIER','RECENT']);repeat=continuity and sum(y>=2024 for y in good)>=2;all3=all(y in good for y in [2024,2025,2026])
    for flag,value in [('multiple_profitable_years_both',multi),('positive_earlier_and_recent_both',continuity),('recent_multi_year_repeatability',repeat),('all_2024_2025_2026_positive_both',all3)]:assert (r[flag]=='True')==value
    if r['symbol']!='JIO_PLATFORMS_UNAVAILABLE':
     for c in ['CENTRAL','HEAVY']:
      b=base[(*k,c)]
      assert r[c.lower()+'_snapshot_unresolved_positions']==b['unresolved_boundary_claims'];assert r[c.lower()+'_snapshot_terminal_open_positions']==b['terminal_open_entries'];assert r['source_data_flags']==yearmap[*k,c,'2026']['source_data_flags'] if c=='CENTRAL' else True
      small=[y for y in years if 0<int(yearmap[*k,c,str(y)]['closed_trades'] or 0)<20];assert json.loads(r[c.lower()+'_small_sample_years'])==small
    counts['combination_label_checks']+=1
   for filename,condition in [('primary_continuity_candidates.csv','positive_earlier_and_recent_both'),('primary_recent_repeatability.csv','recent_multi_year_repeatability')]:
    if basis!='exit':continue
    actual=read(OUT/filename);expected={(*[r[x] for x in ['symbol','strategy','book']],) for r in fs if r['universe_scope']=='PRIMARY_NSE_TOP10' and r['symbol']!='JIO_PLATFORMS_UNAVAILABLE' and r[condition]=='True'};assert {(r['symbol'],r['strategy'],r['book']) for r in actual}==expected;counts['candidate_list_checks']+=1
  fs=outputs['exit'];multiple=read(OUT/'primary_multi_year_positive_years.csv');expected_multi={(r['symbol'],r['strategy'],r['book']) for r in fs if r['universe_scope']=='PRIMARY_NSE_TOP10' and r['symbol']!='JIO_PLATFORMS_UNAVAILABLE' and r['multiple_profitable_years_both']=='True'};assert {(r['symbol'],r['strategy'],r['book']) for r in multiple}==expected_multi;assert len(multiple)==59
  candidates=read(OUT/'primary_continuity_candidates.csv');candidate_keys={(r['symbol'],r['strategy'],r['book']) for r in candidates};recent=read(OUT/'candidate_recent_yearly.csv');assert len(recent)==30;source_recent=[r for r in read(OUT/'exit_year_signs.csv') if (r['symbol'],r['strategy'],r['book']) in candidate_keys and int(r['year'])>=2024];assert recent==source_recent;counts['recent_candidate_year_rows']=30
  cross=read(OUT/'entry_exit_attribution_comparison.csv');assert len(cross)==143
  bybasis={b:{(r['symbol'],r['strategy'],r['book']):r for r in rs} for b,rs in outputs.items()}
  for r in cross:
   k=r['symbol'],r['strategy'],r['book']
   for b in ['exit','entry']:
    for f in ['multiple_profitable_years_both','positive_earlier_and_recent_both','recent_multi_year_repeatability','all_2024_2025_2026_positive_both']:assert r[b+'_'+f]==bybasis[b][k][f]
   counts['attribution_comparison_rows']+=1
 verify_pins(load(OUT/'preservation_pins.json'));verify_pins(load(ROOT/'outputs/top10-marketcap-strategies-v1/manifest.json')['pins']);audit=dict(status='PASS',counts=dict(counts),prior_annual_release_pins=58,original_source_core_pins=9062,engine_rerun=False,rules_changed=False,validated_edge=False);atomic_json(OUT/'independent_verification.json',audit);print(json.dumps(audit))
if __name__=='__main__':main()
