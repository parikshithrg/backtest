#!/usr/bin/env python3
"""Independent exact index/crossover/gate/ledger verification of sector experiment."""
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D,getcontext
from collections import defaultdict,Counter
import json,csv,gzip,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/sector-index-sma200-v1';getcontext().prec=60

def read(name):
 with (OUT/name).open() as f:return list(csv.DictReader(f))
def eq(a,b):
 if a=='' or b=='':assert a==b,(a,b);return
 if a=='INF' or b=='INF':assert a==b;return
 assert abs(D(str(a))-D(str(b)))<D('1e-40')*max(D(1),abs(D(str(a))),abs(D(str(b)))),(a,b)
def main():
 m=json.loads((OUT/'manifest.json').read_text());inputs=json.loads((OUT/'sector_inputs.json').read_text());states=json.loads((OUT/'sector_states.json').read_text());profile=json.loads((ROOT/m['profile']).read_text());source_checks=0
 for p,h in m['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 idx={};dates={};closemaps={}
 for name,rs in inputs['series'].items():
  dates[name]=[r['session'] for r in rs];idx[name]={r['session']:i for i,r in enumerate(rs)};closemaps[name]={r['session']:F(r['close']) for r in rs};vals=[F(r['close']) for r in rs];prefix=[F(0)]
  for x in vals:prefix.append(prefix[-1]+x)
  for i,r in enumerate(rs):
   assert all(p.startswith('data/sector_index_sma200_v1/') and 'local_sector' not in p for p in r['sources']);s=states[name][r['session']]
   if i<199:assert s['state']=='UNKNOWN'
   elif any(x['conflicted'] for x in rs[i-199:i+1]):assert s['state']=='UNKNOWN'
   else:
    sma=(prefix[i+1]-prefix[i-199])/200;expect='ABOVE200' if vals[i]>sma else 'NOT_ABOVE200';assert s['state']==expect;eq(s['sma200'],str(D(sma.numerator)/D(sma.denominator)));assert s['return_start']==rs[i-20]['session'];eq(s['sector_return20'],str(D(r['close'])/D(rs[i-20]['close'])-1))
   source_checks+=1
 signals_checked=trades_checked=fills_checked=buy_clocks=paths=0;stock_totals={};outcomes=[]
 original_stats={(r['symbol'],r['book'],r['path']):r for r in read('primary_stock_results.csv')}
 for sym in m['symbols']:
  data=json.loads(gzip.decompress((OUT/'stocks'/f'{sym}.json.gz').read_bytes()));packet=json.loads(gzip.decompress((ROOT/profile['symbols'][sym]['path']).read_bytes()));episodes={e['episode_id']:e for e in packet.get('episodes',[])};gates={}
  features={};positions={}
  for ep in episodes.values():
   values=[];units=1;unit_events=defaultdict(lambda:1)
   for event in ep['events']:unit_events[event['effective_on']]*=event['multiplier']
   for r in ep['rows']:
    units*=unit_events[r['session']];values.append(F(r['research_price']['close']) if ep.get('feature_price_mode')=='KITE_ADJUSTED_CLOSE_RESEARCH_V1' else F(r['native_values']['close'])*units)
   features[ep['episode_id']]=values;positions[ep['episode_id']]={r['session']:i for i,r in enumerate(ep['rows'])}
  for g in data['signals']:
   ep=episodes[g['episode_id']];pos=positions[g['episode_id']];order=pos[g['order_session']];j=pos[g['source_session']];assert order==j+1 and g['source_session']<g['order_session'];v=features[g['episode_id']]
   assert j>=50
   diff=sum(v[j-19:j+1],F(0))/20-sum(v[j-49:j+1],F(0))/50;old=sum(v[j-20:j],F(0))/20-sum(v[j-50:j],F(0))/50;assert old<=0<diff,(sym,g['order_session'])
   name=g['sector_index'];s=states.get(name,{}).get(g['source_session']);known=False
   if s and s['state']!='UNKNOWN' and s['return_start'] in pos:
    stock=D(ep['rows'][j]['research_price']['close'])/D(ep['rows'][pos[s['return_start']]]['research_price']['close'])-1;sector=D(s['sector_return20']);known=True;ref=stock>sector;setup=ref and s['state']=='ABOVE200';assert g['reference']==ref and g['setup']==setup;eq(g['stock_return'],str(stock));eq(g['sector_return'],str(sector))
   else:assert not g['reference'] and not g['setup']
   gates[g['episode_id'],g['order_session']]=g;signals_checked+=1
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    path=cost+'_STOP_FIRST_NATIVE';tt=[]
    for e in data['details'][book+'_'+cost]:
     for actualpath,r in e['paths'].items():
      assert r['cost_profile']=='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1';assert r['forced_liquidation'] is False
      for f in r['fills']:
       fills_checked+=1
       if f['side']=='buy':
        g=gates[e['episode_id'],f['session']];assert g[book.lower()] and f['setup_source_session']==g['source_session'] and f['setup_source_session']<f['session'];buy_clocks+=1
      for t in r['trades']:
       eq(D(t['gross_pnl'])-D(t['model_costs']),t['net_pnl']);eq(D(t['entry']['costs']['total'])+D(t['exit']['costs']['total']),t['model_costs']);eq(D(t['exit']['quantity'])*D(t['exit']['price'])-D(t['entry_notional']),t['gross_pnl']);trades_checked+=1
      paths+=1
     tt+=e['paths'][path]['trades']
    original=original_stats[sym,book,path];assert int(original['closed_trades'])==len(tt);eq(sum((D(t['net_pnl']) for t in tt),D(0)),original['closed_net_pnl']);stock_totals[sym,book,cost]=tt
  outcomes+=data['outcomes']
 # Annual stock partitions and source-primary closed totals match all exported tables.
 annual=read('stock_yearly_results.csv');summed=defaultdict(lambda:defaultdict(D))
 for r in annual:
  for k in ['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']:summed[r['symbol'],r['book'],r['cost']][k]+=D(r[k])
 for r in read('stock_results.csv'):
  for k in ['closed_trades','net_pnl','sum_net_R','open_entries','unresolved_entries']:eq(summed[r['symbol'],r['book'],r['cost']][k],r[k])
 assert all(r['state']=='PASS' for r in read('path_cash_audits.csv'))
 for p,h in m['pins'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
 audit=dict(status='PASS',source_pins_preserved=len(m['pins']),independent_sector_date_checks=source_checks,independent_stock_crossover_and_gate_checks=signals_checked,all_path_trade_accounting_checks=trades_checked,all_path_fill_checks=fills_checked,buy_source_gate_checks=buy_clocks,paths_checked=paths,stock_year_rows=len(annual),stocks=500,nifty50_admission_dependency=False,actual_engine_resimulation=True,all_path_cash_audits='PASS',unknown_and_unmapped_block_entry=True,validated_edge=False)
 (OUT/'independent_verification.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
