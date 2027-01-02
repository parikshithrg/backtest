from pathlib import Path
import csv,json,hashlib
from decimal import Decimal as D
def read(f):return list(csv.DictReader(open(f+'.csv')))
data={f:read(f) for f in ['portfolio','comparison','stocks','evidence','claims','risk']}
data['changes']=[r for r in read('trades') if r['control_exit']!=r['conditional_exit'] or r['control_net']!=r['conditional_net'] or D(r['receivable'] or 0)]
assert len(data['stocks'])==6000 and len(data['portfolio'])==16
assert not read('exceptions')
for x in data['comparison']:
 assert x['blocked']==x['unpriced']=='0'
 z=[r for r in data['stocks'] if all(r[k]==x[k] for k in ['case','book','cost'])]
 assert len(set(r['symbol'] for r in z))==len(z)==500
 assert all(sum(D(r[k]) for r in z)==D(x[k]) for k in ['original','conditional','closed_accrual'])
for r in data['claims']:
 if r['kind']=='unit' and 'bonus' in r['terms'].lower():
  date=next(e['tradable_on'] for e in data['evidence'] if e['symbol']==r['symbol'] and e['tradable_on'])
  for t in read('trades'):
   if all(r[k]==t[k] for k in ['case','book','cost','entry','symbol']) and t['conditional_exit']:assert t['conditional_exit']>=date
Path('dashboard.json').write_text(json.dumps(data,separators=(',',':')))
Path('publication.json').write_text(json.dumps(dict(files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in Path('.').iterdir() if f.suffix=='.csv' or f.name=='dashboard.json'}),indent=2))
