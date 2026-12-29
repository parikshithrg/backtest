#!/usr/bin/env python3
"""Independent saved-output reconciliation, no economic or statistical engine import."""
from pathlib import Path
import csv,gzip,hashlib,json,math
root=Path(__file__).resolve().parents[1];out=root/'outputs/research-confirmation-20261228/chance'
rows=json.loads((out/'results.json').read_text());assert len(rows)==5000
assert len({(r['symbol'],r['family'],r['strategy'],r['book']) for r in rows})==5000
manifest=json.loads((out/'manifest.json').read_text())
for p,h in manifest['pins'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
m=len(rows);order=sorted(range(m),key=lambda i:(rows[i]['raw_p'],i));cum=0.;count=0
for rank,i in enumerate(order):
 r=rows[i];cum=max(cum,(m-rank)*r['raw_p']);assert abs(r['holm_p']-min(1.,cum))<1e-12
 assert .000005<=r['raw_p']<=1
 assert abs(r['raw_p']*200000-round(r['raw_p']*200000))<1e-7
 if r['unresolved_claims']:assert not r['candidate_eligible']
current=1.
for rank in range(m-1,-1,-1):
 r=rows[order[rank]];current=min(current,r['raw_p']*m/(rank+1));assert abs(r['bh_q_exploratory']-current)<1e-12
support=[]
for s in sorted({r['symbol'] for r in rows}):
 source={f:json.loads(gzip.decompress((root/'outputs'/f'{f}-20261228'/'stocks'/f'{s}.json.gz').read_bytes())) for f in ['four-arm-trend','mean-reversion']}
 for r in [r for r in rows if r['symbol']==s]:
  d=source[r['family']];book=r['book'].lower();eps=d['arms'][r['strategy']][book] if 'arms' in d else d[book]
  grid=set(range(r['observed_start_year'],2027));covered=set()
  for e in eps:
   covered.update(range(int(e['window'][0][:4]),int(e['window'][1][:4])+1))
  support.append({'symbol':s,'strategy':r['strategy'],'book':r['book'],'calendar_grid_years':len(grid),'years_without_any_retained_episode':sorted(grid-covered),'partial_years_and_within_year_gaps':'NOT_CERTIFIED;ALL_NULL_PVALUES_CONDITIONAL'})
  ts=[t for e in eps for t in e['paths'].get('CENTRAL_STOP_FIRST_NATIVE',{}).get('trades',[])];assert len(ts)==r['closed_trades']
  vals=[float(t['net_pnl'])/(int(t['entry']['quantity'])*(float(t['entry']['price'])-float(t['entry']['stop']))) for t in ts]
  if vals:assert math.isclose(sum(vals)/len(vals),r['mean_net_R'],abs_tol=1e-10)
  count+=len(vals)
(out/'calendar_support.json').write_text(json.dumps(support))
report={'calendar_rows_with_wholly_unsupported_years':sum(bool(r['years_without_any_retained_episode']) for r in support),'status':'PASS','hypotheses':m,'stocks':500,'source_pins':len(manifest['pins']),'closed_trade_R_records_reconciled':count,'adjustments_verified':'All5000 Holm and BH plus p-resolution, flags and source-ledger metrics','limitation':'Not an independent rerun of bootstrap random variates; known-answer tests cover formula and null centering.'}
(out/'independent_verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
