"""Independent reconciliation from stored fills, action notices and prior reports."""
from pathlib import Path
import csv,gzip,json,hashlib,re
from collections import defaultdict,Counter
from decimal import Decimal as D
def read(p):return list(csv.DictReader(open(p)))
def load(p):return json.load(gzip.open(p))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
root=Path.home()/'Documents/Backtests'
for x in read('inputs.csv'):assert sha(root/x['path'])==x['sha256'],x['path']
S=read('stock_cases.csv')
universe=sorted({r['symbol'] for r in S});assert len(universe)==500
out=defaultdict(list);groups=defaultdict(list)
events={r['id']:r for r in read('events.csv')}
rates={(v["symbol"],v["ex"]):D(v["amount"]) for v in read("evidence.csv") if v["amount"]}
def collect(case,book,cost,s,r,mode):
 k=(case,book,cost,s,mode);entry={}
 for f in r['fills']:
  if f.get('symbol',s)!=s:continue
  assert f['side'] in ('buy','sell')
  if f['side']=='buy':entry[f['session']]=f
 for e in r.get('journal',[]):
  if e['symbol']!=s:continue
  assert e['entry'] in entry and e['day']>e['entry']
  if e['kind']=='dividend':
   x=events[e['event']]
   assert x['symbol']==s and e['day']==x['ex'] and not e['released']
   values=list(map(D,re.findall(r'\bR[se][\s.-]*(\d+(?:\.\d+)?)',x['subject'],re.I)))
   nominal=values[0] if 'including' in x['subject'].lower() else sum(values)
   nominal=rates.get((s,x['ex']),nominal)
   assert D(e['amount'])==nominal*int(e['units'])
  out['claims'].append(dict(case=case,book=book,cost=cost,**e))
  groups[k].append(('event',e))
 for t in r['trades']:
  if t.get('symbol',s)!=s:continue
  b,x=t['entry'],t['exit'];assert b['session'] in entry
  profit=D(x['price'])*x['quantity']-D(b['price'])*b['quantity']-D(x['costs']['total'])-D(b['costs']['total'])
  assert profit==D(t['net_pnl'])
  groups[k].append(('trade',t))
 p=r.get('ending_position') if case=='independent' else r['ending_positions'].get(s)
 if p:groups[k].append(('pending',p))
for mode in ['control','conditional']:
 for s in universe:
  for r in load(Path(mode)/(s+'.gz')):collect('independent',r['book'],r['cost'],s,r,mode)
 for path in sorted(Path(mode).glob('ALL_IN*.gz')):
  r=load(path);c=path.stem;book=r['selected_symbols'];assert set(book)<=set(universe)
  for s in universe:collect(c,c.split('_25K_')[1].split('_'+r['scenario']['id'])[0],r['scenario']['id'],s,r,mode)
  cash=peak=D(100000);mdd=D(0);flows=Counter();claims=Counter()
  for f in r['fills']:flows[f['session']]+=(1 if f['side']=='sell' else -1)*D(f['price'])*f['quantity']-D(f['costs']['total'])
  for e in r['journal']:
   if e['kind']=='dividend':claims[e['day']]+=D(e['amount'])
  accrual=D(0)
  for m in r['marks']:
   cash+=flows[m['session']];accrual+=claims[m['session']]
   assert cash==D(m['cash']) and D(m['spendable'])+D(m['pending_cash'])==cash
   value=cash+sum(v['quantity']*D(v['close']) for v in m['position_marks'].values())+accrual
   assert value==D(m.get('conditional_equity',m['equity'])) and accrual==D(m.get('receivable',0))
   peak=max(value,peak);mdd=max(mdd,100*(peak-value)/peak)
   out['equity'].append(dict(case=c,mode=mode,day=m['session'],cash=cash,spendable=m['spendable'],receivables=accrual,equity=value))
  out['portfolio'].append(dict(case=c,mode=mode,closes=r['closed_trades'],open=len(r['ending_positions']),locked=len(r['locked_claims']),base_change=r['account_change'],accrual=accrual,total_change=value-100000,return_pct=(value-100000)/1000,drawdown_pct=round(mdd,3)))
for x in S:
 c,b,cost,s=[x[f] for f in ('case','book','cost','symbol')]
 rec=dict(case=c,book=b,cost=cost,symbol=s,original=D(x['base']),original_count=int(x['closes']),fixed_fill_estimate=D(x['estimate']))
 bymode={}
 for mode in ['control','conditional']:
  g=groups[c,b,cost,s,mode];ts={t['entry']['session']:t for typ,t in g if typ=='trade'}
  assert len(ts)==sum(typ=='trade' for typ,t in g)
  bymode[mode]=ts
  if mode=='control':
   assert len(ts)==int(x['closes']) and sum(D(t['net_pnl']) for t in ts.values())==D(x['base'])
   continue
  extra=Counter()
  for typ,t in g:
   if typ=='event' and t['kind']=='dividend':extra[t['entry']]+=D(t['amount'])
  pnl=[D(t['net_pnl'])+extra[d] for d,t in ts.items()]
  wins=sum(max(0,v) for v in pnl);loss=sum(max(0,-v) for v in pnl)
  rec.update(closes=len(ts),price_net=sum(D(t['net_pnl']) for t in ts.values()),closed_accrual=sum(extra[d] for d in ts),conditional=sum(pnl),pending=sum(typ=='pending' for typ,t in g),pending_accrual=sum(extra[d] for d in extra if d not in ts),blocked=sum(typ=='event' and t['kind']=='blocked' for typ,t in g),unpriced=sum(typ=='event' and t['kind']=='unpriced' for typ,t in g),original_PF=x['net_PF'],conditional_PF=round(wins/loss,4) if loss else 'INF' if wins else '')
  for d in sorted(set(ts)|set(bymode['control'])):
   line=dict(case=c,book=b,cost=cost,symbol=s,entry=d)
   for m,rows in bymode.items():
    t=rows.get(d)
    line[m+'_exit']=t['exit']['session'] if t else None;line[m+'_net']=t['net_pnl'] if t else None
   line['receivable']=extra[d] if d in ts else None
   out['trades'].append(line)
 out['stocks'].append(rec)
for c,b,cost in sorted(set((r['case'],r['book'],r['cost']) for r in out['stocks'])):
 v=[x for x in out['stocks'] if (x['case'],x['book'],x['cost'])==(c,b,cost)]
 assert len(v)==500
 r=dict(case=c,book=b,cost=cost,**{k:sum(y[k] for y in v) for k in list(v[0])[4:-2]})
 assert r['price_net']+r['closed_accrual']==r['conditional']
 out['comparison'].append(r)
for name,rows in out.items():
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
print('Verified',len(out['stocks']),'stock cases and',len(out['equity']),'daily marks')
risk=defaultdict(D)
for m in ['control','conditional']:
 for (c,b,k,s,mode),g in groups.items():
  if mode!=m or c!='independent':continue
  credits=Counter()
  for typ,x in g:
   if typ=='event' and x['kind']=='dividend':credits[x['entry']]+=D(x['amount'])
  for typ,t in g:
   if typ!='trade':continue
   entry=t['entry'];den=entry['quantity']*(D(entry['price'])-D(entry['stop']))
   for tag in ['full']+(['2025-26'] if entry['session']>='2025' else []):
    risk[b,k,tag,m]+=(D(t['net_pnl'])+credits[entry['session']])/den
with open('risk.csv','w') as f:
 w=csv.writer(f);w.writerow(['book','cost','period','control_R','conditional_R'])
 for b,k,tag in sorted({key[:3] for key in risk}):
  w.writerow([b,k,tag,risk[b,k,tag,'control'],risk[b,k,tag,'conditional']])
