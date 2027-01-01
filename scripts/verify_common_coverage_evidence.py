#!/usr/bin/env python3
"""Read-only independent source-ledger/common-domain audit. No execution engine imports."""
from pathlib import Path
from decimal import Decimal as D,getcontext
from collections import defaultdict,Counter
import json,csv,gzip,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/common-coverage-evidence-v1'
def read(f):return list(csv.DictReader((OUT/f).open()))
def load(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(a,b):return abs(D(a)-D(b))<D('1e-53')
def main():
 getcontext().prec=60;plan=json.loads((OUT/'analysis_plan.json').read_text());pins=json.loads((OUT/'preservation_pins.json').read_text())
 for f,h in pins.items():assert sha(Path(f))==h,f
 manifests=[json.loads((ROOT/p/'manifest.json').read_text()) for p in sorted({b['source'] for b in plan['books'].values()})];m=manifests[0];assert all(x['profile']==m['profile'] and x['policy']['config']==m['policy']['config'] and x['symbols']==m['symbols'] for x in manifests)
 ledger=read('actual_source_trade_ledger.csv');lookup={(t['symbol'],t['book'],t['cost'],t['episode_id'],t['entry']):t for t in ledger};assert len(lookup)==len(ledger);by=defaultdict(list);stockby=defaultdict(list);yearby=defaultdict(list);sectorby=defaultdict(list);pending=read('pending_entries.csv');pendingby=defaultdict(list)
 for t in ledger:by[t['book'],t['cost']].append(t);stockby[t['symbol'],t['book'],t['cost']].append(t);yearby[t['book'],t['cost'],int(t['entry'][:4])].append(t);sectorby[t['book'],t['cost'],t['sector']].append(t)
 for p in pending:pendingby[p['book'],p['cost']].append(p)
 expectedmask=set();gates=tradechecks=buychecks=epchecks=0;profile=json.loads((ROOT/m['profile']).read_text());sectors={};original={};expectedpend=[]
 for s in m['symbols']:
  allsources={p:load(ROOT/p/'stocks'/f'{s}.json.gz') for p in {b['source'] for b in plan['books'].values()}};base=allsources['outputs/sector-index-sma200-v1'];pos=allsources['outputs/sector-positive-rs-backtest-v1'];np=allsources['outputs/sector-nonpositive-rs-backtest-v1'];ix={ (g['episode_id'],g['order_session']):g for g in base['signals']};px={(g['episode_id'],g['order_session']):g for g in pos['signals']};nx={(g['episode_id'],g['order_session']):g for g in np['signals']};assert ix.keys()==px.keys()==nx.keys();sectors[s]=base['sector_index'] or 'UNMAPPED';assert sha(ROOT/profile['symbols'][s]['path'])==profile['symbols'][s]['sha256']
  for key,g in ix.items():
   p,n=px[key],nx[key];assert g['source_session']==p['source_session']==n['source_session']<key[1];assert g['engine_decision_allowed']==p['engine_decision_allowed']==n['engine_decision_allowed'];assert p['rs_class']==n['rs_class'];assert g['setup']==p['reference']==n['reference'];assert p['setup']==(g['setup'] and p['rs_class']=='RS_POSITIVE');assert n['setup']==(g['setup'] and n['rs_class']=='RS_NONPOSITIVE');gates+=1
   if g['reason']=='KNOWN_COVERAGE' and g['engine_decision_allowed'] and p['rs_class']!='RS_UNKNOWN':expectedmask.add((s,key[0],key[1]))
  windows=None
  for book,spec in plan['books'].items():
   data=allsources[spec['source']]
   for cost in plan['costs']:
    eps=data['details'][spec['book']+'_'+cost];win=[(e['episode_id'],e['window']) for e in eps]
    if windows is None:windows=win
    assert windows==win
    original[s,book,cost]=next(r for r in data['stock_rows'] if r['book']==spec['book'] and r['path']==cost+'_STOP_FIRST_NATIVE')
    for ep in eps:
     epchecks+=1;r=ep['paths'][cost+'_STOP_FIRST_NATIVE']
     for f in r['fills']:
      if f['side']=='buy':
       assert (s,ep['episode_id'],f['session']) in expectedmask
       g=ix[ep['episode_id'],f['session']] if book in ['LEADER_REFERENCE','SECTOR200_LEADER'] else px[ep['episode_id'],f['session']] if book=='POSITIVE_RS' else nx[ep['episode_id'],f['session']]
       gate='reference' if book=='LEADER_REFERENCE' else 'setup';assert g[gate] and g['engine_decision_allowed'];buychecks+=1
     for t in r['trades']:
      en,ex=t['entry'],t['exit'];row=lookup[s,book,cost,ep['episode_id'],en['session']];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));gross=D(ex['quantity'])*D(ex['price'])-D(t['entry_notional']);fees=D(en['costs']['total'])+D(ex['costs']['total']);net=gross-fees;assert D(row['gross_pnl'])==gross==D(t['gross_pnl']);assert D(row['fees'])==fees==D(t['model_costs']);assert D(row['net_pnl'])==net==D(t['net_pnl']);assert D(row['net_R'])==net/risk;assert D(row['gross_R'])==gross/risk;assert D(row['charge_R'])==fees/risk;assert row['source_session']==en['setup_source_session']<row['entry']<=row['exit'];tradechecks+=1
    expectedpend.extend((s,book,cost,p['episode_id'],p['entry'],p['outcome']) for p in data['outcomes'] if p['book']==spec['book'] and p['path']==cost+'_STOP_FIRST_NATIVE' and not p['exit'])
 assert tradechecks==len(ledger);assert sorted(expectedpend)==sorted((p['symbol'],p['book'],p['cost'],p['episode_id'],p['entry'],p['outcome']) for p in pending)
 published=read('known_crossover_opportunities.csv');assert expectedmask=={(r['symbol'],r['episode_id'],r['order_session']) for r in published};slots={(s,int(d[:4])) for s,e,d in expectedmask};assert slots=={(r['symbol'],int(r['entry_year'])) for r in read('common_slots.csv')};slotcounts=Counter(s for s,y in slots);yearslots=Counter(y for s,y in slots)
 def check(row,ts,ps,den,individual=False):
  net=sum((D(t['net_pnl']) for t in ts),D(0));nr=sum((D(t['net_R']) for t in ts),D(0));assert int(row['closed_trades'])==len(ts);assert D(row['closed_net_pnl'])==net;assert close(row['sum_net_R'],nr);assert int(row['common_stock_year_slots'])==den
  if den:assert close(row['net_R_per_common_slot'],nr/den)
  else:assert row['net_R_per_common_slot']==''
  if ts:assert close(row['mean_net_R'],nr/len(ts))
  else:assert row['mean_net_R']==''
  assert int(row['open_entries'])==sum(p['outcome']=='OPEN_AT_RETAINED_END' for p in ps);assert int(row['unresolved_entries'])==sum(p['outcome']=='UNRESOLVED_BOUNDARY' for p in ps)
  if individual:
   g=sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])>0),D(0));l=-sum((D(t['net_pnl']) for t in ts if D(t['net_pnl'])<0),D(0));assert row['PF']==(str(g/l) if l else 'INF' if g else '')
 counts=Counter()
 for r in read('stock_wise_evidence.csv'):
  k=r['symbol'],r['book'],r['cost'];ps=[p for p in pendingby[r['book'],r['cost']] if p['symbol']==r['symbol']];check(r,stockby[k],ps,slotcounts[r['symbol']],True);orig=original[k];assert int(orig['closed_trades'])==int(r['closed_trades']);assert orig['individual_stock_profit_factor']==r['PF'];assert D(orig['closed_net_pnl'])==D(r['closed_net_pnl']);assert int(orig['unresolved_boundary_claims'])==int(r['unresolved_entries']);counts['stock_rows']+=1
 for r in read('stock_year_evidence.csv'):
  key=r['symbol'],r['book'],r['cost'];y=int(r['entry_year']);tt=[t for t in stockby[key] if int(t['entry'][:4])==y];pp=[p for p in pendingby[r['book'],r['cost']] if p['symbol']==r['symbol'] and int(p['entry'][:4])==y];check(r,tt,pp,int((r['symbol'],y) in slots),True);counts['dense_stock_year_rows']+=1
 for r in read('overall_evidence.csv'):check(r,by[r['book'],r['cost']],pendingby[r['book'],r['cost']],len(slots));assert 'PF' not in r;counts['overall_rows']+=1
 for r in read('period_evidence.csv'):
  a,b=plan['periods'][r['period']];tt=[t for t in by[r['book'],r['cost']] if a<=t['entry']<=b];pp=[p for p in pendingby[r['book'],r['cost']] if a<=p['entry']<=b];den=sum(int(a[:4])<=y<=int(b[:4]) for s,y in slots);check(r,tt,pp,den);counts['period_rows']+=1
 for r in read('yearly_evidence.csv'):
  y=int(r['entry_year']);pp=[p for p in pendingby[r['book'],r['cost']] if int(p['entry'][:4])==y];check(r,yearby[r['book'],r['cost'],y],pp,yearslots[y]);counts['year_rows']+=1
 for r in read('all_year_omissions.csv'):
  y=int(r['omitted_entry_year']);tt=[t for t in by[r['book'],r['cost']] if int(t['entry'][:4])!=y];pp=[p for p in pendingby[r['book'],r['cost']] if int(p['entry'][:4])!=y];check(r,tt,pp,len(slots)-yearslots[y]);counts['omission_rows']+=1
 for r in read('paired_stock_effects.csv'):
  a=stockby[r['symbol'],r['candidate'],r['cost']];b=stockby[r['symbol'],r['reference'],r['cost']];nr=sum((D(t['net_R']) for t in a),D(0))-sum((D(t['net_R']) for t in b),D(0));assert close(r['delta_sum_net_R'],nr);assert D(r['delta_closed_net_pnl'])==sum((D(t['net_pnl']) for t in a),D(0))-sum((D(t['net_pnl']) for t in b),D(0));counts['paired_stock_effects']+=1
 for r in read('paired_filter_effects.csv'):
  a=by[r['candidate'],r['cost']];b=by[r['reference'],r['cost']];delta=sum((D(t['net_R']) for t in a),D(0))-sum((D(t['net_R']) for t in b),D(0));assert close(r['delta_sum_net_R'],delta);assert close(r['delta_R_per_common_slot'],delta/len(slots));counts['paired_overall_effects']+=1
 for r in read('sector_evidence.csv'):
  pp=[p for p in pendingby[r['book'],r['cost']] if p['sector']==r['sector']];den=sum(sectors[s]==r['sector'] for s,y in slots);check(r,sectorby[r['book'],r['cost'],r['sector']],pp,den);counts['sector_rows']+=1
 for r in read('paired_year_effects.csv'):
  y=int(r['entry_year']);a=yearby[r['candidate'],r['cost'],y];b=yearby[r['reference'],r['cost'],y];delta=sum((D(t['net_R']) for t in a),D(0))-sum((D(t['net_R']) for t in b),D(0));assert close(r['delta_sum_net_R'],delta)
  if yearslots[y]:assert close(r['delta_R_per_common_slot'],delta/yearslots[y])
  else:assert r['delta_R_per_common_slot']==''
  counts['paired_year_effects']+=1
 # Source economic paths and all preserved files remain immutable.
 for f,h in pins.items():assert sha(Path(f))==h,f
 result=dict(status='PASS',source_pins_preserved=len(pins),raw_signal_comparisons=gates,common_known_crossovers=len(expectedmask),common_stock_year_slots=len(slots),common_stocks=len(slotcounts),source_episode_windows=epchecks,actual_native_buy_admissions=buychecks,actual_native_trade_accounts=tradechecks,exact_pending_outcomes=len(pending),**counts,engine_rerun=False,independent_second_execution_engine=False,source_or_strategy_changes=False,fresh_OOS=False,validated_edge=False)
 (OUT/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
