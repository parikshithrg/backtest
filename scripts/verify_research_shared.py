import json,gzip,csv,hashlib
from pathlib import Path
from decimal import Decimal as D,localcontext
p=Path('/home/parikshith/Documents/Backtests/outputs/research-confirmation-20261228/shared');counts=dict(cases=0,fills=0,trades=0,marks=0);locks=[]
with localcontext() as c:
 c.prec=60
 for file in sorted((p/'cases').glob('*.json.gz')):
  r=json.loads(gzip.decompress(file.read_bytes()));cash=D(r['initial_cash']);closed=D(0)
  for f in r['fills']:
   n=D(f['quantity'])*D(f['price']);fee=D(f['costs']['total']);cash+=(n-fee) if f['side']=='sell' else -n-fee
   counts['fills']+=1
  assert cash==D(r['marks'][-1]['cash'])
  for t in r['trades']:
   pnl=D(t['exit']['quantity'])*D(t['exit']['price'])-D(t['entry_notional'])-D(t['entry']['costs']['total'])-D(t['exit']['costs']['total']);assert pnl==D(t['net_pnl']);closed+=pnl;counts['trades']+=1
  assert sum((D(x['closed_net_pnl']) for x in r['stock_metrics']),D(0))==closed
  for m in r['marks']:
   assert D(m['cash'])+D(m['active_mark'])+D(m['locked_claim_mark'])==D(m['equity']);assert 0<=D(m['spendable'])<=D(m['cash']);assert m['occupied_slots']<=4;counts['marks']+=1
  counts['cases']+=1
  locks.extend(dict(case=file.stem.replace('.json',''),**x) for x in r['locked_claims'])
 manifest=json.loads((p/'manifest.json').read_text())
 for file,h in manifest['pins'].items():assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==h
 with (p/'unresolved_claims.csv').open('w') as f:
  if locks:
   w=csv.DictWriter(f,fieldnames=sorted(set().union(*(x.keys() for x in locks))));w.writeheader();w.writerows(locks)
 (p/'independent_accounting_audit.json').write_text(json.dumps(dict(status='PASS',counts=counts,unresolved_claim_rows=len(locks),source_pins=len(manifest['pins']),scope='INDEPENDENT_LEDGER_AND_MARK_RECONCILIATION_NOT_SECOND_FILL_ENGINE'),indent=2))
 print(counts,'locks',len(locks))
