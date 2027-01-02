"""Check action coverage independently against actual replay holding intervals."""
from verify import read,universe,load,Path,Counter,D,defaultdict,csv
all_events=defaultdict(list)
for e in read('events.csv'):all_events[e['symbol']].append(e)
coverage=[];missing=[]
def reconcile(s,r,last,case):
 seen=Counter((v['entry'],v['day'],v['kind']) for v in r['journal'] if v['symbol']==s)
 ts=[t for t in r['trades'] if t.get('symbol',s)==s]
 pos=r['ending_positions'].get(s) if 'ending_positions' in r else r['ending_position']
 for t in ts+([pos] if pos else []):
  buy=t['entry'];sold=t.get('exit');end=sold['session'] if sold else last
  count=buy['quantity'];divs=set()
  for e in all_events[s]:
   day=e['ex']
   if not buy['session']<day<=end:continue
   kinds=set(e['kinds'].split('|'));k=(buy['session'],day)
   if 'dividend' in kinds:divs.add(day)
   if kinds&{'rights','merger','demerger'}:
    assert not sold and seen[k+('blocked',)]
   if kinds&{'bonus','split'}:
    assert seen[k+('unit',)]==1
    count*=next(x['factor'] for x in r['journal'] if x['kind']=='unit' and x['day']==day and x['symbol']==s)
  assert count==(sold['quantity'] if sold else pos['quantity'])
  for day in divs:
   if sum(seen[buy['session'],day,k] for k in ['dividend','unpriced'])!=1:
    missing.append(dict(symbol=s,case=case,buy=buy['session'],end=end,day=day))
for s in universe:
 for r in load(Path('conditional')/(s+'.gz')):reconcile(s,r,r['last'],r['book']+'_'+r['cost'])
for f in Path('conditional').glob('ALL_IN*.gz'):
 r=load(f)
 for s in universe:reconcile(s,r,'2026-12-24',f.stem)
print('Unmatched dividend notices',len(missing),missing[:4])
with open('exceptions.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=['symbol','case','buy','end','day']);w.writeheader();w.writerows(missing)
assert all(any(x['symbol']==m['symbol'] and x['entry']==m['buy'] and x['kind']=='blocked' and x['day']<m['day'] and x['book']+'_'+x['cost']==m['case'] for x in read('claims.csv')) for m in missing)
# Direct cross-check of fill changes for the observed candidate paths
for cost in ['CENTRAL','HEAVY']:
 for side in ['ASC','DESC']:
  stem='ALL_IN_25K_NONPOSITIVE_RS_'+cost+'_SYMBOL_'+side+'.gz'
  original,rerun=[load(Path(v)/stem) for v in ('control','conditional')]
  def orders(r):return {(f['symbol'],f['session'],f['side'],f['quantity'],f['price']) for f in r['fills']}
  changed={f[0] for f in orders(original)^orders(rerun)}
  assert changed==({'ASTERDM','BIOCON','BALRAMCHIN'} if side=='ASC' else set()),changed
print('Exceptions traced to prior blocks. Shared candidate changes reconciled.')
