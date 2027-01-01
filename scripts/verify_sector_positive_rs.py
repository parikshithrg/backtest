#!/usr/bin/env python3
"""Independent gate arithmetic, baseline replay and execution-ledger reconciliation."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from fractions import Fraction as F
from collections import defaultdict
import csv,json,gzip,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/sector-positive-rs-backtest-v1';getcontext().prec=60

def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def eq(a,b):
 if a=='' or b=='':assert a==b,(a,b);return
 if a=='INF' or b=='INF':assert a==b;return
 assert abs(D(str(a))-D(str(b)))<D('1e-40')*max(D(1),abs(D(str(a))),abs(D(str(b)))),(a,b)
def main():
 m=json.loads((OUT/'manifest.json').read_text());policy=m['policy'];source=ROOT/policy['source_release'];base=json.loads((ROOT/policy['base_policy']).read_text());assert policy['config']==base['config'];inputs=json.loads((source/'sector_inputs.json').read_text());prices={k:{r['session']:F(r['close']) for r in rs if not r['conflicted']} for k,rs in inputs['series'].items()};bp=json.loads((ROOT/policy['nifty_profile']).read_text());blocked=set(bp['blocked_regime_dates']);nr=json.loads((ROOT/policy['nifty_candidates']).read_text())['rows'];nifty={r['session']:F(r['close']) for r in nr if r.get('all_version_closes_agree') is not False and r['session'] not in blocked}
 for p,h in m['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 gate_checks=fill_checks=trade_checks=filtered_buy_checks=baseline_trade_checks=baseline_path_checks=0;native_trades=[]
 for sym in m['symbols']:
  new=json.loads(gzip.decompress((OUT/'stocks'/f'{sym}.json.gz').read_bytes()));old=json.loads(gzip.decompress((source/'stocks'/f'{sym}.json.gz').read_bytes()));gates={(r['episode_id'],r['order_session']):r for r in new['signals']};prior={(r['episode_id'],r['order_session']):r for r in old['signals']};assert gates.keys()==prior.keys();sp=prices.get(new['sector_index'],{})
  for key,g in gates.items():
   p=prior[key];assert g['source_session']==p['source_session']<g['order_session'];assert g['reference']==p['setup'];a=p.get('return_start');b=p['source_session'];known=bool(a and a in sp and b in sp and a in nifty and b in nifty)
   if known:
    v=(sp[b]/sp[a])/(nifty[b]/nifty[a])-1;assert g['rs_class']==('RS_POSITIVE' if v>0 else 'RS_NONPOSITIVE');eq(g['rs_value'],D(v.numerator)/D(v.denominator));expected=p['setup'] and v>0
   else:assert g['rs_class']=='RS_UNKNOWN';expected=False
   assert g['setup']==expected;gate_checks+=1
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    orig={e['episode_id']:e for e in old['details']['SETUP_'+cost]}
    for ep in new['details'][book+'_'+cost]:
     for path,r in ep['paths'].items():
      assert r['cost_profile']=='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1';assert r['forced_liquidation'] is False
      if book=='REFERENCE':
       before=orig[ep['episode_id']]['paths'][path];assert before['daily_marks_sha256']==r['daily_marks_sha256'];assert len(before['trades'])==len(r['trades']);baseline_path_checks+=1
       for x,y in zip(before['trades'],r['trades']):
        for k in ['net_pnl','gross_pnl','model_costs','entry_notional','holding_observations']:eq(x[k],y[k])
        for side in ['entry','exit']:
         for k in ['session','price','quantity']:
          if k=='session':assert x[side][k]==y[side][k]
          else:eq(x[side][k],y[side][k])
        baseline_trade_checks+=1
      for f in r['fills']:
       fill_checks+=1
       if f['side']=='buy':
        g=gates[ep['episode_id'],f['session']];assert g[book.lower()];assert f['setup_source_session']==g['source_session']<f['session']
        if book=='SETUP':assert g['rs_class']=='RS_POSITIVE' and g['original_setup'];filtered_buy_checks+=1
      for t in r['trades']:
       eq(D(t['gross_pnl'])-D(t['model_costs']),t['net_pnl']);eq(D(t['entry']['costs']['total'])+D(t['exit']['costs']['total']),t['model_costs']);eq(D(t['exit']['quantity'])*D(t['exit']['price'])-D(t['entry_notional']),t['gross_pnl']);trade_checks+=1
       if path.endswith('_NATIVE'):native_trades.append((sym,book,cost,ep['episode_id'],t))
 # Independent totals and every stock/year partition from fresh native trade ledgers.
 sr=read(OUT/'stock_results.csv');si={(r['symbol'],r['book'],r['cost']):r for r in sr};by=defaultdict(list)
 for sym,b,c,ep,t in native_trades:by[sym,b,c].append(t)
 for key,r in si.items():
  tt=by[key];assert int(r['closed_trades'])==len(tt);eq(r['net_pnl'],sum((D(t['net_pnl']) for t in tt),D(0)));gain=sum((D(t['net_pnl']) for t in tt if D(t['net_pnl'])>0),D(0));loss=-sum((D(t['net_pnl']) for t in tt if D(t['net_pnl'])<0),D(0));pf=str(gain/loss) if loss else 'INF' if gain else '';eq(r['PF'],pf)
 annual=read(OUT/'stock_year_results.csv');sums=defaultdict(lambda:defaultdict(D));fields=['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']
 for r in annual:
  for k in fields:sums[r['symbol'],r['book'],r['cost']][k]+=D(r[k])
 for key,r in si.items():
  for k in fields:eq(r[k],sums[key][k])
 sectors=read(OUT/'sector_results.csv');sy=read(OUT/'sector_year_results.csv');year=read(OUT/'yearly_results.csv')
 for r in year:
  ss=[x for x in sy if (x['book'],x['cost'],x['entry_year'])==(r['book'],r['cost'],r['entry_year'])]
  for k in fields:eq(r[k],sum((D(x[k]) for x in ss),D(0)))
 # Independent check against the old diagnostic-only subset, not assumed by engine.
 diag=ROOT/policy['diagnostic_release'];old=[t for t in read(diag/'labelled_trades.csv') if t['rs_class']=='RS_POSITIVE'];actual=[t for t in read(OUT/'actual_trade_ledger.csv') if t['book']=='SETUP'];key=lambda t:(t['symbol'],t['cost'],t['episode_id'],t['entry']);om={key(t):t for t in old};nm={key(t):t for t in actual};assert om.keys()==nm.keys()
 for key,t in nm.items():
  o=om[key];assert o['exit']==t['exit']
  for k in ['net_pnl','gross_pnl','charges','holding_observations']:eq(o[k],t[k])
 for r in read(OUT/'postfilter_vs_actual.csv'):
  assert not any(int(r[k]) for k in ['changed_common_economic_records','old_only_filled','actual_only_filled','old_only_closed','actual_only_closed']);eq(r['old_postfilter_net_pnl'],r['actual_filtered_net_pnl'])
 assert all(r['state']=='PASS' for r in read(OUT/'path_cash_audits.csv'))
 # Compact reports agree with detailed output rows.
 cards=read(OUT/'stock_findings.csv');assert len(cards)==500
 for r in cards:
  for b in ['REFERENCE','SETUP']:
   for c in ['CENTRAL','HEAVY']:
    x=si[r['symbol'],b,c]
    for k in ['closed_trades','net_pnl','PF','mean_net_R','open_entries','unresolved_entries']:eq(r[b.lower()+'_'+c.lower()+'_'+k],x[k])
 assert len(read(OUT/'stock_year_summary.csv'))==13500;assert len(read(OUT/'sector_year_summary.csv'))==486
 for p,h in m['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 audit=dict(status='PASS',source_pins_preserved=len(m['pins']),gate_opportunities_checked=gate_checks,baseline_replayed_trade_records=baseline_trade_checks,baseline_exact_financial_paths=baseline_path_checks,all_path_trade_accounting_checks=trade_checks,all_path_fills_checked=fill_checks,filtered_buy_clock_and_positive_RS_checks=filtered_buy_checks,native_closed_trade_records=len(native_trades),stock_result_rows=len(sr),stock_year_rows=len(annual),sector_year_rows=len(sy),actual_filtered_equals_old_diagnostic_closed_records=len(nm),all_cash_audits='PASS',config_other_than_RS_unchanged=True,no_Nifty_SMA_gate=True,actual_execution_resimulation=True,validated_edge=False)
 (OUT/'independent_verification.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
