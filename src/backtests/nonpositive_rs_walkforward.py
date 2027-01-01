"""Fixed earlier-only annual stock selection; unchanged nonpositive-RS execution."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
import json,gzip,time,multiprocessing
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,verify_pins
from .backtest_runtime import prepare_episode
from .verified_cost_study import calculate
from .sector_nonpositive_rs_study import replay_parity
_CTX=None
FLAGS=['EARLIER_EXIT_ONLY_ANNUAL_STOCK_SELECTION_ACTUALLY_SIMULATED','EXPLORATORY_MIN5_NOT_STATISTICAL_QUALIFICATION','STRICT_MIN20_REFERENCE_RETAINED','UNCHANGED_NONPOSITIVE_RS_SETUP_HISTORICAL_DATA_ALREADY_VIEWED']

def training_selection(trades,claims,year,minimum):
 cutoff=f'{year}-01-01'
 earlier=[t for t in trades if t['entry']['session']<cutoff and t['exit']['session']<cutoff]
 known=[c for c in claims if c['known_on']<cutoff]
 with localcontext() as ctx:
  ctx.prec=60;ps=[D(t['net_pnl']) for t in earlier];gain=sum((p for p in ps if p>0),D(0));loss=-sum((p for p in ps if p<0),D(0));pf=str(gain/loss) if loss else 'INF' if gain else '';net=gain-loss;best=max(ps) if ps else None;omitted=net-best if best is not None else None;pfpass=gain>loss;selected=len(ps)>=minimum and pfpass and not known
 return dict(selection_year=year,cutoff=cutoff,minimum_closed_trades=minimum,selected=selected,training_closed_trades=len(ps),training_PF=pf,training_net_pnl=str(net),training_last_exit=max((t['exit']['session'] for t in earlier),default=''),training_first_entry=min((t['entry']['session'] for t in earlier),default=''),known_prior_boundary_claims=len(known),training_no_closed_losses=bool(gain) and not loss,training_largest_net_winner=str(best) if best is not None else '',training_net_after_best_omitted=str(omitted) if omitted is not None else '',training_positive_after_best_omitted=len(ps)>1 and omitted>0 if omitted is not None else False,reason='KNOWN_PRIOR_BOUNDARY_CLAIM' if known else 'INSUFFICIENT_CLOSED_TRADES' if len(ps)<minimum else 'PF_NOT_ABOVE1' if not pfpass else 'EARLIER_PF_SAMPLE_PASS',sample_flag='NO_CLOSED_TRADES' if not ps else 'FEWER_THAN5' if len(ps)<5 else '5_TO9' if len(ps)<10 else '10_TO19' if len(ps)<20 else '20_PLUS',selection_is_statistical_qualification=False)

def admission_for_book(base,order,selection,book):
 previous=base['source_session']
 if previous>=order:raise ValueError('Underlying signal source must precede entry')
 if book=='REFERENCE':return dict(base,reference=base['setup'],setup=base['setup'],selection_protocol='SHADOW_REFERENCE')
 year=int(order[:4]);record=selection.get(year);chosen=bool(record and record['selected'])
 if record and record['cutoff']>order:raise ValueError('Selection cutoff cannot follow order')
 return dict(base,reference=base['setup'],setup=base['setup'] and chosen,selection_protocol=book,selection_year=year,selection_cutoff=record['cutoff'] if record else '',stock_selected=chosen,training_closed_trades=record['training_closed_trades'] if record else 0,training_PF=record['training_PF'] if record else '')

def worker(symbol):
 ctx=_CTX;root=Path(ctx['root']);out=Path(ctx['out']);source=root/ctx['policy']['source_release'];old=json.loads(gzip.decompress((source/'stocks'/f'{symbol}.json.gz').read_bytes()));entry=ctx['profile']['symbols'][symbol];p=root/entry['path'];assert sha(p)==entry['sha256'];packet=json.loads(gzip.decompress(p.read_bytes()));packet=dict(packet,flags=sorted(set(packet.get('flags',[])+FLAGS)));shadow=[t for e in old['details']['SETUP_CENTRAL'] for t in e['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades']];claims=[c for c in old['claims'] if c['book']=='SETUP' and c['path']=='CENTRAL_STOP_FIRST_NATIVE'];schedules={};selection_rows=[]
 for book,minimum in [('SELECTED5',5),('STRICT20',20)]:
  schedules[book]={y:training_selection(shadow,claims,y,minimum) for y in range(2016,2027)}
  selection_rows.extend(dict(symbol=symbol,sector=old['sector_index'] or 'UNMAPPED',protocol=book,**r) for r in schedules[book].values())
 gates={(g['episode_id'],g['order_session']):g for g in old['signals']};prepared_base=[]
 for ep in packet.get('episodes',[]):
  b,a=prepare_episode(ep,ctx['policy']['config'])
  if b is None:continue
  records={}
  for i,(bar,action) in enumerate(zip(b.market,a)):
   if action=='BUY':
    base=gates[ep['episode_id'],bar.session];assert base['source_session']==b.market[i-1].session and base['engine_decision_allowed']==b.decision_allowed[i];records[bar.session]=base
  prepared_base.append((ep,b,a,records))
 details={};rows=[];newclaims=[];outcomes=[];decisions=[];audits=[];parity=[]
 for book in ['REFERENCE','SELECTED5','STRICT20']:
  prepared=[]
  for ep,b,a,records in prepared_base:prepared.append((ep,b,a,{day:admission_for_book(g,day,schedules.get(book,{}),book) for day,g in records.items()}))
  for cost in ctx['policy']['config']['costs']:
   internal='REFERENCE' if book=='REFERENCE' else 'SETUP';eps,rs,cs,os,ds,aa=calculate(symbol,packet,prepared,ctx['policy']['config'],internal,cost);details[book+'_'+cost]=eps
   if book=='REFERENCE':parity.append(replay_parity(old['details']['SETUP_'+cost],eps,cost))
   for collection in [rs,cs,os,ds,aa]:
    for r in collection:r['book']=book
   for r in rs:
    original=next(x for x in old['stock_rows'] if x['book']=='SETUP' and x['path']==r['path']);r.update(sector_index=old['sector_index'] or '',industry=old['industry'] or '')
    if original['status'].startswith('EXCLUDED') or original['status']=='UNSUPPORTED_ASSET_SCOPE':r.update(status=original['status'],pf_screen_eligible=False)
   rows+=rs;newclaims+=cs;outcomes+=os;decisions+=ds;audits+=aa
 result=dict(symbol=symbol,sector_index=old['sector_index'],industry=old['industry'],manifest_sha256=ctx['manifest_sha256'],selection_rows=selection_rows,details=details,stock_rows=rows,claims=newclaims,outcomes=outcomes,decisions=decisions,audits=audits,baseline_parity=parity,source_flags=packet['flags']);gzip_write(out/'stocks'/f'{symbol}.json.gz',result);return dict(symbol=symbol,sha256=sha(out/'stocks'/f'{symbol}.json.gz'),manifest_sha256=ctx['manifest_sha256'])

def run(root,out):
 global _CTX
 root=Path(root).resolve();out=root/out;policy_path=root/'config/research/sector_nonpositive_rs_walkforward_v1.json';policy=json.loads(policy_path.read_text());source=root/policy['source_release'];old=json.loads((source/'manifest.json').read_text());base=json.loads((root/policy['strategy_policy']).read_text());assert policy['config']==base['config'];profile=json.loads((root/old['profile']).read_text());pins=json.loads((out/'preservation_pins.json').read_text())
 for p in [policy_path,root/'src/backtests/nonpositive_rs_walkforward.py',root/'scripts/run_nonpositive_rs_walkforward.py',out/'analysis_plan.json']:pins[str(p)]=sha(p)
 verify_pins(pins);manifest=dict(schema='ACTUAL_EARLIER_ONLY_NONPOSITIVE_RS_ANNUAL_SELECTION_V1',policy=policy,profile=old['profile'],symbols=old['symbols'],pins=pins,workers=4);assert not (out/'manifest.json').exists();atomic_json(out/'manifest.json',manifest);h=digest(manifest);_CTX=dict(root=str(root),out=str(out),policy=policy,profile=profile,manifest_sha256=h);start=time.time()
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(worker,s) for s in manifest['symbols']]
  for i,f in enumerate(as_completed(fs),1):
   r=f.result();atomic_json(out/'receipts'/f"{r['symbol']}.json",r)
   if i%100==0:print(i,'/500',flush=True)
 verify_pins(pins);rows=[];selection=[];claims=[];outcomes=[];decisions=[];audits=[];parity=[]
 for s in manifest['symbols']:
  d=json.loads(gzip.decompress((out/'stocks'/f'{s}.json.gz').read_bytes()));rows+=d['stock_rows'];selection+=d['selection_rows'];claims+=d['claims'];outcomes+=d['outcomes'];decisions+=d['decisions'];audits+=d['audits'];parity.extend(dict(symbol=s,**r) for r in d['baseline_parity'])
 for name,records in [('stock_wise_results.csv',rows),('primary_stock_results.csv',[r for r in rows if r['path'].endswith('_NATIVE')]),('annual_selection.csv',selection),('unresolved_claims.csv',claims),('entry_outcomes.csv',outcomes),('execution_decisions.csv',decisions),('path_cash_audits.csv',audits),('baseline_parity.csv',parity)]:csv_write(out/name,records)
 summary=dict(status='COMPLETE_CONDITIONAL_EARLIER_ONLY_SELECTION',manifest_sha256=h,stocks=500,primary_rows=sum(r['path'].endswith('_NATIVE') for r in rows),all_path_rows=len(rows),selection_rows=len(selection),selected5_stock_years=sum(r['selected'] and r['protocol']=='SELECTED5' for r in selection),strict20_stock_years=sum(r['selected'] and r['protocol']=='STRICT20' for r in selection),all_path_claim_rows=len(claims),baseline_replay_financial_paths_exact=True,training_selection_case='CENTRAL_SHADOW_LOCKED_FOR_BOTH_COSTS',actual_execution_resimulation=True,strategy_rules_changed=False,parameter_search=False,elapsed_seconds=round(time.time()-start,1),fresh_OOS=False,validated_edge=False);atomic_json(out/'summary.json',summary);print(json.dumps(summary),flush=True)
