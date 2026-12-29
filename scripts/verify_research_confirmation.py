#!/usr/bin/env python3
"""Independent output arithmetic and preservation, no economic engine imports."""
from pathlib import Path
from decimal import Decimal as D,localcontext
import csv,gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/research-confirmation-20261228'
def read(p):return json.loads(p.read_text())
def gz(p):return json.loads(gzip.decompress(p.read_bytes()))
def same(a,b):
 a,b=D(str(a)),D(str(b))
 assert abs(a-b)<=D('1e-35')*max(D(1),abs(a),abs(b)),(a,b)
def stats(ts):
 ps=[D(t['net_pnl']) for t in ts];gain=sum((x for x in ps if x>0),D(0));loss=-sum((x for x in ps if x<0),D(0))
 return len(ps),sum(ps,D(0)),gain/loss if loss else None

def run():
 counts={'cost_paths':0,'cost_closed_trades':0,'shared_cases':0,'shared_trades':0,'shared_marks':0,'chance_hypotheses':0}
 with localcontext() as ctx:
  ctx.prec=60
  m=read(OUT/'manifest.json')
  for name,h in m['original_pins'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
  for p in sorted((OUT/'costs/stocks').glob('*.json.gz')):
   d=gz(p)
   for key,eps in d['details'].items():
    strategy,book,cost=key.rsplit('_',2)
    for row in [r for r in d['rows'] if r['strategy']==strategy and r['book']==book and r['cost']==cost]:
     ts=[t for ep in eps for t in ep['paths'].get(row['path'],{}).get('trades',[])]
     n,pnl,pf=stats(ts);assert n==row['closed_trades'];same(pnl,row['closed_net_pnl'])
     if pf is not None:same(pf,row['individual_stock_profit_factor'])
     for t in ts:
      e,x=t['entry'],t['exit'];same(D(t['gross_pnl'])-D(e['costs']['total'])-D(x['costs']['total']),t['net_pnl'])
      assert e['session']<=x['session']
     counts['cost_paths']+=1;counts['cost_closed_trades']+=n
  selection={}
  for arm in ['BASELINE','MARKET','SECTOR','BOTH','RSI2_PULLBACK']:
   path=ROOT/'outputs'/('mean-reversion-20261228' if arm=='RSI2_PULLBACK' else 'four-arm-trend-20261228')/'stocks'
   selection[arm]={}
   for p in path.glob('*.json.gz'):
    r=gz(p);rs=r['selection_rows'] if arm=='RSI2_PULLBACK' else r['arms'][arm]['selection'];selection[arm][r['symbol']]={str(x['year']):x['selected'] for x in rs}
  for p in sorted((OUT/'shared/cases').glob('*.json.gz')):
   d=gz(p);cash=D(d['initial_cash'])
   for f in d['fills']:
    amt=D(f['quantity'])*D(f['price']);fee=D(f['costs']['total'])
    cash+=amt-fee if f['side']=='sell' else -amt-fee
    assert cash>=0
    if f['side']=='buy':assert selection[d['research_arm']][f['symbol']].get(f['session'][:4],False)
   same(cash,d['marks'][-1]['cash'])
   for mark in d['marks']:
    same(D(mark['cash'])+D(mark['active_mark'])+D(mark['locked_claim_mark']),mark['equity'])
    assert 0<=mark['occupied_slots']<=4
   for row in d['stock_metrics']:
    ts=[t for t in d['trades'] if t['symbol']==row['symbol']];n,pnl,pf=stats(ts)
    assert n==row['closed_trades'];same(pnl,row['closed_net_pnl'])
    if pf is not None:same(pf,row['individual_stock_profit_factor'])
   for t in d['trades']:
    same(D(t['gross_pnl'])-D(t['entry']['costs']['total'])-D(t['exit']['costs']['total']),t['net_pnl'])
   counts['shared_cases']+=1;counts['shared_trades']+=len(d['trades']);counts['shared_marks']+=len(d['marks'])
  rows=read(OUT/'chance/results.json');assert len(rows)==5000
  order=sorted(range(len(rows)),key=lambda i:(rows[i]['raw_p'],i));h=0.;bh=1.
  for rank,i in enumerate(order):
   h=min(1.,max(h,(len(rows)-rank)*rows[i]['raw_p']));assert abs(h-rows[i]['holm_p'])<1e-12
   assert rows[i]['raw_p']>0 and rows[i]['raw_p']<=1
   assert not rows[i]['holm_reject'] or rows[i]['candidate_eligible']
  for rank in range(len(rows)-1,-1,-1):
   i=order[rank];bh=min(bh,rows[i]['raw_p']*len(rows)/(rank+1),1.);assert abs(bh-rows[i]['bh_q_exploratory'])<1e-12
  counts['chance_hypotheses']=len(rows)
 assert len(list((OUT/'costs/stocks').glob('*.json.gz')))==500
 assert counts['shared_cases']==20
 receipt={'status':'PASS','counts':counts,'original_pins_preserved':len(m['original_pins']),'scope':'Independent output arithmetic, all original pins, all multiplicity values and every shared entry permission; not a second implementation of every execution or null resample.'}
 (OUT/'independent_verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
if __name__=='__main__':run()
