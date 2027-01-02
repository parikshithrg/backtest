"""Conditional ex-date subledger. Never treat an unverified distribution as spendable."""
import csv,re
from collections import defaultdict
from decimal import Decimal as D,ROUND_CEILING
from pathlib import Path
from datetime import date
RECORDS=defaultdict(list)
with Path(__file__).with_name('events.csv').open() as stream:
 for e in csv.DictReader(stream):
  e['subject_as_returned']=e['subject'];e['kinds']=set(e['kinds'].split('|'))
  RECORDS[e['symbol'],e['ex']].append(e)
RATES={}
PROOFS={}
with Path(__file__).with_name('evidence.csv').open() as stream:
 for z in csv.DictReader(stream):
  refs=RECORDS[z['symbol'],z['ex']]
  assert refs and z['url'].startswith('https://')
  if z['amount']:
   for ref in refs:
    if 'dividend' in ref['kinds']:RATES[ref['id']]=D(z['amount'])
  if z['tradable_on']:
   unit,=[r for r in refs if 'bonus' in r['kinds']]
   PROOFS[unit['id']]=dict(tradable_on=z['tradable_on'],source=z['url'])
def terms(s,es):
 if es[0]['id'] in RATES:return RATES[es[0]['id']],'documented terms'

 if len(es)>1 and s!='RELIANCE':return None,'multiple notices'
 if any('bonus' in e['kinds'] for e in es):return None,'same-day bonus'
 vals=set()
 for e in es:
  text=e['subject_as_returned'].strip()
  if text.startswith('Processed primary'):continue
  if '%' in text or '..' in text:return None,'percentage or malformed'
  m=re.findall(r'\bR[se][.\s-]*(\d+(?:\.\d+)?)',text,re.I)
  if not m:return None,'no explicit amount'
  if 'including' in text.lower():m=m[:1]
  if len(m)>1 and 'and special' not in text.lower():return None,'unclear components'
  vals.add(sum(map(D,m)))
 if len(vals)!=1:return None,'amount unresolved'
 return vals.pop(),'nominal only'

def tick(x):
 return (x/D('.05')).to_integral_value(rounding=ROUND_CEILING)*D('.05')

class Journal:
 def __init__(self,records=None,evidence=None):
  self.records=RECORDS if records is None else records
  self.evidence=PROOFS if evidence is None else evidence
  self.log=[];self.applied=set();self.due=[];self.paid=D(0);self.balance=D(0)
 def release(self,day):
  amount=D(0)
  for x in self.due:
   if x['payable'] and x['payable']<=day and not x['released']:
    x['released']=day;amount+=x['amount']
  self.balance-=amount;self.paid+=amount
  return amount
 def hold(self,p,s,day,kind,reason):
  if p.get('blocked'):return
  p['blocked']=reason
  self.log.append(dict(symbol=s,entry=p['entry']['session'],day=day,kind=kind,reason=reason))
 def before(self,s,day,p,factor):
  if not p or p.get('frozen') or p.get('blocked'):return
  es=self.records.get((s,day),[])
  if not es and factor==1:return
  assert (s,day) not in self.applied
  self.applied.add((s,day))
  q=p['quantity'];info=dict(symbol=s,entry=p['entry']['session'],day=day,units=q)
  assert info['entry']<day
  ds=[e for e in es if 'dividend' in e['kinds']]
  if ds:
   rate,reason=terms(s,ds)
   if rate is None:self.log.append(dict(**info,kind='unpriced',reason=reason))
   else:
    proof=self.evidence.get(ds[0]['id'],{})
    eligible=proof.get('eligible',q)
    assert 0<=eligible<=q and int(eligible)==eligible
    pay=proof.get('paid_on')
    if pay:
     assert proof.get('source') and 'eligible' in proof and date.fromisoformat(pay)>=date.fromisoformat(day)
    rec=dict(**info,kind='dividend',eligible=eligible,rate=rate,amount=rate*eligible,payable=pay,released=None,source=proof.get('source'),event=ds[0]['id'])
    self.log.append(rec);self.due.append(rec);self.balance+=rec['amount']
    special=re.search(r'special dividend(?: of)?\s*-?\s*R[se]\.?\s*(\d+(?:\.\d+)?)',ds[0]['subject'],re.I)
    if special:
     offset=D(special[1]);assert 0<offset<=rate
     if offset>=p['stop']:return self.hold(p,s,day,'blocked','nonpositive special-adjusted bracket')
     for k in ('stop','target'):
      rec['old_'+k]=p[k];p[k]=tick(p[k]-offset);rec['new_'+k]=p[k]
  units=[e for e in es if e['kinds']&{'split','bonus'}]
  if factor!=1 or units:
   if len(units)!=1 or factor<=1:return self.hold(p,s,day,'blocked','unmatched unit action')
   e=units[0];txt=e['subject']
   if 'bonus' in e['kinds']:
    ratio=re.search(r'bonus\s*[-:]?\s*(\d+)\s*:\s*(\d+)',txt,re.I)
    if not ratio or int(ratio[1])!=(factor-1)*int(ratio[2]):return self.hold(p,s,day,'blocked','unsupported bonus ratio')
    proof=self.evidence.get(e['id'],{})
    tradable=proof.get('tradable_on')
    if tradable:assert proof.get('source') and date.fromisoformat(tradable)>=date.fromisoformat(day)
    p.setdefault('restrictions',[]).append((q*(factor-1),tradable))
   else:
    amounts=re.findall(r'R[se]\.?\s*(\d+(?:\.\d+)?)',txt,re.I)
    if len(amounts)!=2 or D(amounts[0])!=factor*D(amounts[1]):return self.hold(p,s,day,'blocked','unsupported split ratio')
   self.log.append(dict(**info,kind='unit',factor=factor,terms=txt))
  for e in es:
   if e['kinds']&{'merger','demerger','rights'} or ('unknown' in e['kinds'] and not re.search('buy.?back|interest payment',e['subject'],re.I)):
    self.hold(p,s,day,'blocked','unverified terms: '+e['subject'])
 def allow_sale(self,p,s,day):
  if p.get('blocked'):return False
  for qty,release in p.get('restrictions',[]):
   if not release:
    self.hold(p,s,day,'blocked','bonus availability unknown');return False
   if day<release:return False
  return True
