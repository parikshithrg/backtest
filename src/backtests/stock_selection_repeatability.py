"""Frozen matched stock-selection controls; existing delivery economic engine unchanged."""
from pathlib import Path
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
import json,gzip,random,hashlib,time,multiprocessing
from .backtest_service import atomic_json,gzip_write,csv_write,sha,digest,verify_pins
from .backtest_runtime import prepare_episode
from .nonpositive_rs_walkforward import training_selection,admission_for_book
from .verified_cost_study import calculate
from .sector_nonpositive_rs_study import replay_parity
_CTX=None

def eligible(record):
 return record['training_closed_trades']>=5 and record['known_prior_boundary_claims']==0

def matched_draws(records,repetitions,seed):
 """Sample without replacement within sector/year. Never condition on future outcomes."""
 cells=defaultdict(list)
 for r in records:
  if eligible(r):cells[r['selection_year'],r['sector']].append(r)
 groups={f'RANDOM_{i:03d}':set() for i in range(repetitions)};summary=[]
 for (year,sector),rr in sorted(cells.items()):
  rr=sorted(rr,key=lambda r:r['symbol']);k=sum(r['selected'] for r in rr);pool=[r['symbol'] for r in rr]
  summary.append(dict(selection_year=year,sector=sector,eligible=len(pool),selected=k,unselected=len(pool)-k,saturated=bool(k and k==len(pool))))
  for i,book in enumerate(groups):
   token=f'{seed}|{i}|{year}|{sector}'.encode();rng=random.Random(int.from_bytes(hashlib.sha256(token).digest(),'big'))
   groups[book].update((s,year) for s in rng.sample(pool,k))
 return groups,summary

def compact_trades(symbol,sector,eps,cost):
 result=[];path=cost+'_STOP_FIRST_NATIVE'
 with localcontext() as ctx:
  ctx.prec=60
  for ep in eps:
   for t in ep['paths'][path]['trades']:
    en=t['entry'];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));assert risk>0
    result.append(dict(symbol=symbol,sector=sector,episode_id=ep['episode_id'],entry=en['session'],exit=t['exit']['session'],source_session=en['setup_source_session'],net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],charges=t['model_costs'],net_R=str(D(t['net_pnl'])/risk),initial_risk=str(risk),exit_reason=t['exit']['reason'],holding_observations=t['holding_observations']))
 return result

def worker(symbol):
 c=_CTX;root=Path(c['root']);out=Path(c['out']);source=root/c['policy']['source'];wf=root/c['policy']['walkforward_source'];old=json.loads(gzip.decompress((source/'stocks'/f'{symbol}.json.gz').read_bytes()));prior=json.loads(gzip.decompress((wf/'stocks'/f'{symbol}.json.gz').read_bytes()));entry=c['profile']['symbols'][symbol];assert sha(root/entry['path'])==entry['sha256'];packet=json.loads(gzip.decompress((root/entry['path']).read_bytes()));sector=old['sector_index'] or 'UNMAPPED';records=c['training'][symbol];gates={(g['episode_id'],g['order_session']):g for g in old['signals']};prepared=[]
 for ep in packet.get('episodes',[]):
  b,a=prepare_episode(ep,c['config'])
  if b is None:continue
  gs={}
  for i,(bar,action) in enumerate(zip(b.market,a)):
   if action=='BUY':
    g=gates[ep['episode_id'],bar.session];assert g['source_session']==b.market[i-1].session;gs[bar.session]=g
  prepared.append((ep,b,a,gs))
 # Cache only schedules whose permission differs at an underlying qualified BUY.
 # Full annual assignments remain saved independently, including zero-signal years.
 relevant={int(day[:4]) for ep,b,a,gs in prepared for day,g in gs.items() if g['setup'] and day>='2016-01-01'}
 schedules={};assignments={};yearsets={}
 for book,chosen in c['groups'].items():
  years=sorted(y for s,y in chosen if s==symbol);key=','.join(map(str,sorted(set(years)&relevant))) or 'EMPTY';assignments[book]=key;yearsets[book]=years
  schedules.setdefault(key,set(years)&relevant)
 results={};audit_count=0;fills=0;parities=[]
 for key,years in schedules.items():
  schedule={y:dict(records[y],selected=y in years) for y in range(2016,2027)}
  pp=[(ep,b,a,{day:admission_for_book(g,day,schedule,'REPEATABILITY') for day,g in gs.items()}) for ep,b,a,gs in prepared];cost_results={}
  for cost in ['CENTRAL','HEAVY']:
   eps,rows,claims,outcomes,decisions,audits=calculate(symbol,packet,pp,c['config'],'SETUP',cost);audit_count+=len(audits)
   assert all(not a.get('issues') for a in audits),audits
   for ep in eps:
    for path,r in ep['paths'].items():
     fills+=len(r['fills'])
     for f in r['fills']:
      if f['side']=='buy':assert f['signal_source_session']<f['session'] and int(f['session'][:4]) in years
   if key==assignments['SELECTED5']:
    parities.append(replay_parity(prior['details']['SELECTED5_'+cost],eps,cost))
   native=cost+'_STOP_FIRST_NATIVE';tr=compact_trades(symbol,sector,eps,cost);pending=[o for o in outcomes if o['path']==native and not o['exit']]
   # Full fills/trades and cash audits retained; redundant no-event decisions omitted.
   paths=[dict(episode_id=ep['episode_id'],paths={path:{k:v for k,v in r.items() if k!='decisions'} for path,r in ep['paths'].items()},metrics=ep['metrics']) for ep in eps]
   cost_results[cost]=dict(trades=tr,pending=pending,claims=claims,stock_rows=rows,audits=audits,execution_paths=paths)
  results[key]=cost_results
 d=dict(symbol=symbol,sector=sector,source_flags=packet.get('flags',[]),assignments=assignments,yearsets=yearsets,results=results,selected_parity=parities,audit_count=audit_count,fills=fills,manifest_sha256=c['manifest_sha256']);gzip_write(out/'stocks'/f'{symbol}.json.gz',d)
 return dict(symbol=symbol,schedules=len(schedules),audit_count=audit_count,fills=fills,selected_parity=len(parities),sha256=sha(out/'stocks'/f'{symbol}.json.gz'))

def run(root,out):
 global _CTX
 root=Path(root).resolve();out=root/out;policy=json.loads((root/'config/research/stock_selection_repeatability_v1.json').read_text());plan=json.loads((out/'analysis_plan.json').read_text());verify_pins(plan['pins']);old=json.loads((root/policy['walkforward_source']/'manifest.json').read_text());config=old['policy']['config'];assert config==json.loads((root/'config/research/sector_nonpositive_rs_v1.json').read_text())['config'];profile=json.loads((root/old['profile']).read_text());records=[];training={};stockfiles=[]
 for s in old['symbols']:
  data=json.loads(gzip.decompress((root/policy['source']/'stocks'/f'{s}.json.gz').read_bytes()));tr=[t for ep in data['details']['SETUP_CENTRAL'] for t in ep['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades']];claims=[c for c in data['claims'] if c['book']=='SETUP' and c['path']=='CENTRAL_STOP_FIRST_NATIVE'];rr=[dict(symbol=s,sector=data['sector_index'] or 'UNMAPPED',**training_selection(tr,claims,y,5)) for y in range(2016,2027)];records+=rr;training[s]={r['selection_year']:r for r in rr}
 groups,cells=matched_draws(records,policy['random_repetitions'],policy['seed']);groups['SELECTED5']={(r['symbol'],r['selection_year']) for r in records if r['selected']};active_cells={(r['selection_year'],r['sector']) for r in cells if r['selected']};groups['UNSELECTED_MATCHED']={(r['symbol'],r['selection_year']) for r in records if eligible(r) and not r['selected'] and (r['selection_year'],r['sector']) in active_cells};groups['ELIGIBLE_MATCHED']={(r['symbol'],r['selection_year']) for r in records if eligible(r) and (r['selection_year'],r['sector']) in active_cells}
 assignment=[dict(book=b,symbol=s,selection_year=y) for b,chosen in sorted(groups.items()) for s,y in sorted(chosen)];csv_write(out/'annual_training.csv',records);csv_write(out/'matched_cells.csv',cells);csv_write(out/'assignments.csv',assignment)
 manifest=dict(schema='UNCHANGED_SETUP_MATCHED_RANDOM_STOCK_SELECTION_V1',policy=policy,config=config,profile=old['profile'],symbols=old['symbols'],plan_sha256=sha(out/'analysis_plan.json'),assignments_sha256=sha(out/'assignments.csv'),pins=plan['pins']);assert not (out/'manifest.json').exists();atomic_json(out/'manifest.json',manifest);h=digest(manifest);_CTX=dict(root=str(root),out=str(out),policy=policy,config=config,profile=profile,groups=groups,training=training,manifest_sha256=h);start=time.time();counts=Counter()
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as ex:
  fs=[ex.submit(worker,s) for s in old['symbols']]
  for i,f in enumerate(as_completed(fs),1):
   r=f.result();atomic_json(out/'receipts'/f"{r['symbol']}.json",r);counts.update({k:r[k] for k in ['schedules','audit_count','fills','selected_parity']});atomic_json(out/'progress.json',dict(completed=i,total=500,elapsed_seconds=round(time.time()-start,1),**counts))
   if i%25==0:print(i,'/500',dict(counts),'seconds',round(time.time()-start,1),flush=True)
 verify_pins(plan['pins']);summary=dict(status='COMPLETE_CONDITIONAL_RESEARCH',manifest_sha256=h,stocks=500,random_repetitions=policy['random_repetitions'],assignment_rows=len(assignment),selected_stock_years=len(groups['SELECTED5']),**counts,elapsed_seconds=round(time.time()-start,1),selection_same_both_costs=True,setup_unchanged=True,fresh_OOS=False,validated_edge=False);atomic_json(out/'execution_summary.json',summary);print(json.dumps(summary),flush=True)
