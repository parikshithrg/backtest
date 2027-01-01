#!/usr/bin/env python3
"""Independent earlier-only selection, entry gates, unchanged strategy and accounting audit."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from fractions import Fraction as F
from collections import defaultdict
import json,gzip,csv,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/nonpositive-rs-walkforward-v1';getcontext().prec=60

def read(name):
 with (OUT/name).open() as f:return list(csv.DictReader(f))
def eq(a,b):
 if a=='' or b=='':assert a==b,(a,b);return
 if a=='INF' or b=='INF':assert a==b;return
 assert abs(D(str(a))-D(str(b)))<D('1e-40')*max(D(1),abs(D(str(a))),abs(D(str(b)))),(a,b)
def main():
 m=json.loads((OUT/'manifest.json').read_text());source=ROOT/m['policy']['source_release'];base=json.loads((ROOT/m['policy']['strategy_policy']).read_text());assert m['policy']['config']==base['config'];selection=read('annual_selection.csv');sel={(r['symbol'],r['protocol'],int(r['selection_year'])):r for r in selection};assert len(sel)==11000
 for p,h in m['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 training_checks=buy_checks=baseline_trade_checks=baseline_paths=trades_checked=fills_checked=0;native=[];pending=[]
 for sym in m['symbols']:
  old=json.loads(gzip.decompress((source/'stocks'/f'{sym}.json.gz').read_bytes()));new=json.loads(gzip.decompress((OUT/'stocks'/f'{sym}.json.gz').read_bytes()));shadow=[t for e in old['details']['SETUP_CENTRAL'] for t in e['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades']];claims=[c for c in old['claims'] if c['book']=='SETUP' and c['path']=='CENTRAL_STOP_FIRST_NATIVE'];gates={(r['episode_id'],r['order_session']):r for r in old['signals']}
  for protocol,minimum in [('SELECTED5',5),('STRICT20',20)]:
   for y in range(2016,2027):
    r=sel[sym,protocol,y];cutoff=f'{y}-01-01';tt=[t for t in shadow if t['entry']['session']<cutoff and t['exit']['session']<cutoff];known=[c for c in claims if c['known_on']<cutoff];pnls=[F(t['net_pnl']) for t in tt];gain=sum((p for p in pnls if p>0),F(0));loss=-sum((p for p in pnls if p<0),F(0));expected=len(tt)>=minimum and gain>loss and not known;pf=gain/loss if loss else None
    assert (r['selected']=='True')==expected;assert int(r['training_closed_trades'])==len(tt);assert int(r['known_prior_boundary_claims'])==len(known);assert int(r['minimum_closed_trades'])==minimum;assert r['cutoff']==cutoff
    if pf is not None:eq(r['training_PF'],D(pf.numerator)/D(pf.denominator))
    else:assert r['training_PF']==('INF' if gain else '')
    eq(r['training_net_pnl'],D((gain-loss).numerator)/D((gain-loss).denominator));assert r['training_last_exit']==max((t['exit']['session'] for t in tt),default='');assert not r['training_last_exit'] or r['training_last_exit']<cutoff;training_checks+=1
  for o in new['outcomes']:
   if not o['exit'] and o['path'].endswith('_NATIVE'):pending.append(dict(o,cost=o['path'].split('_')[0]))
  for book in ['REFERENCE','SELECTED5','STRICT20']:
   for cost in ['CENTRAL','HEAVY']:
    original={e['episode_id']:e for e in old['details']['SETUP_'+cost]}
    for ep in new['details'][book+'_'+cost]:
     for path,r in ep['paths'].items():
      assert r['cost_profile']=='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1';assert r['forced_liquidation'] is False
      if book=='REFERENCE':
       before=original[ep['episode_id']]['paths'][path];assert before['daily_marks_sha256']==r['daily_marks_sha256'];assert len(before['trades'])==len(r['trades']);baseline_paths+=1
       for a,b in zip(before['trades'],r['trades']):
        for k in ['net_pnl','gross_pnl','model_costs','holding_observations']:eq(a[k],b[k])
        for side in ['entry','exit']:
         assert a[side]['session']==b[side]['session'];eq(a[side]['price'],b[side]['price']);eq(a[side]['quantity'],b[side]['quantity'])
        baseline_trade_checks+=1
      for f in r['fills']:
       fills_checked+=1
       if f['side']=='buy':
        g=gates[ep['episode_id'],f['session']];assert g['setup'];assert g['rs_class']=='RS_NONPOSITIVE';assert f['setup_source_session']==g['source_session']<f['session']
        if book!='REFERENCE':
         year=int(f['session'][:4]);chosen=sel[sym,book,year];assert chosen['selected']=='True'
         assert f['setup_admission']['selection_year']==year;assert f['setup_admission']['selection_cutoff']==chosen['cutoff']<=f['session'];assert f['setup_admission']['training_closed_trades']==int(chosen['training_closed_trades']);assert f['setup_admission']['training_PF']==chosen['training_PF'];buy_checks+=1
      for t in r['trades']:
       eq(D(t['gross_pnl'])-D(t['model_costs']),t['net_pnl']);eq(D(t['entry']['costs']['total'])+D(t['exit']['costs']['total']),t['model_costs']);eq(D(t['exit']['quantity'])*D(t['exit']['price'])-D(t['entry_notional']),t['gross_pnl']);trades_checked+=1
       if path.endswith('_NATIVE'):native.append((sym,book,cost,t))
 # Each reported test-year row matches actual entry dates and unchanged exit/risk accounting.
 by=defaultdict(list);pp=defaultdict(list)
 for s,b,c,t in native:by[s,b,c].append(t)
 for p in pending:pp[p['symbol'],p['book'],p['cost']].append(p)
 annual=read('stock_year_results.csv');fields=['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries'];sums=defaultdict(lambda:defaultdict(D))
 for r in annual:
  key=(r['symbol'],r['book'],r['cost']);tt=[t for t in by[key] if t['entry']['session'][:4]==r['entry_year']];pend=[p for p in pp[key] if p['entry'][:4]==r['entry_year']];assert int(r['closed_trades'])==len(tt);eq(r['net_pnl'],sum((D(t['net_pnl']) for t in tt),D(0)));eq(r['sum_net_R'],sum((D(t['net_pnl'])/(D(t['entry']['quantity'])*(D(t['entry']['price'])-D(t['entry']['stop']))) for t in tt),D(0)));assert int(r['open_entries'])==sum(p['outcome']=='OPEN_AT_RETAINED_END' for p in pend);assert int(r['unresolved_entries'])==sum(p['outcome']=='UNRESOLVED_BOUNDARY' for p in pend)
  for k in fields:sums[key][k]+=D(r[k])
 for r in read('stock_period_results.csv'):
  if r['period']=='TEST_2016_2026':
   for k in fields:eq(r[k],sums[r['symbol'],r['book'],r['cost']][k])
 # All STRICT20 selected executions must remain empty, not silently treated as a profit sample.
 assert not any(r['selected']=='True' for r in selection if r['protocol']=='STRICT20');assert not any(b=='STRICT20' for s,b,c,t in native);assert not any(p['book']=='STRICT20' for p in pending)
 # Independently check fixed-ledger winner and exit-year omissions on every stock/cost/book.
 robustness=read('stock_robustness.csv')
 for r in robustness:
  tt=[t for t in by[r['symbol'],r['book'],r['cost']] if t['entry']['session']>='2016-01-01'];pnls=[D(t['net_pnl']) for t in tt];best=max((p for p in pnls if p>0),default=None)
  if best is not None:eq(r['net_after_best_winner_omitted'],sum(pnls,D(0))-best)
  else:assert r['net_after_best_winner_omitted']==''
  years={t['exit']['session'][:4] for t in tt};assert int(r['exit_year_clusters'])==len(years)
  for omission in json.loads(r['leave_one_year_details']):
   kept=[t for t in tt if t['exit']['session'][:4]!=omission['omitted_exit_year']];assert omission['remaining_closed']==len(kept);eq(omission['remaining_net_pnl'],sum((D(t['net_pnl']) for t in kept),D(0)))
 for r in read('all_test_year_omissions.csv'):
  tt=[t for sym,b,c,t in native if b==r['book'] and c==r['cost'] and t['entry']['session']>='2016-01-01' and t['entry']['session'][:4]!=r['omitted_entry_year']]
  assert int(r['closed_trades'])==len(tt);eq(r['net_pnl'],sum((D(t['net_pnl']) for t in tt),D(0)));eq(r['sum_net_R'],sum((D(t['net_pnl'])/(D(t['entry']['quantity'])*(D(t['entry']['price'])-D(t['entry']['stop']))) for t in tt),D(0)))
 assert all(r['state']=='PASS' for r in read('path_cash_audits.csv'))
 for p,h in m['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 audit=dict(status='PASS',source_pins_preserved=len(m['pins']),independent_annual_stock_selection_checks=training_checks,selected_buy_clock_and_earlier_selection_checks=buy_checks,baseline_trade_records=baseline_trade_checks,baseline_exact_financial_paths=baseline_paths,all_path_trade_accounts=trades_checked,all_path_fills=fills_checked,stock_year_rows=len(annual),stock_robustness_rows=len(robustness),strict20_actual_trades=0,training_exit_and_claim_dates_strictly_before_cutoff=True,selection_same_for_both_cost_cases=True,all_cash_audits='PASS',underlying_rules_unchanged=True,fresh_OOS=False,validated_edge=False);(OUT/'independent_verification.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
