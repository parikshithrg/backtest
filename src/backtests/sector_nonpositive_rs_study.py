"""One frozen nonpositive-sector-RS entry filter; reuses the verified execution kernel."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
import json,gzip,time,multiprocessing
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,verify_pins
from .backtest_runtime import prepare_episode
from .verified_cost_study import calculate
_CTX=None
FLAGS=['NONPOSITIVE_SECTOR_VS_NIFTY_RS20_ACTUAL_ENTRY_FILTER','EXACT_PRE_ENTRY_SAME_SECTOR20_ENDPOINTS_NO_YEAR_END_INFORMATION','ONE_FIXED_INSPECTED_HISTORY_HYPOTHESIS_NOT_FRESH_OOS']

def filtered_admission(base,order_session,sector_prices,nifty):
 g=dict(base,original_reference=base['reference'],original_setup=base['setup'],base_reason=base['reason'],reference=base['setup'],setup=False,rs_class='RS_UNKNOWN',rs_value='',rs_reason='MISSING_EXACT_ENDPOINTS')
 source=base['source_session']
 if source>=order_session:raise ValueError('RS source must strictly precede entry')
 start=base.get('return_start')
 if not start:return g
 if start>=source:raise ValueError('Noncausal RS return window')
 if any(d not in sector_prices or d not in nifty for d in [start,source]):return g
 a,b,c,d=[F(v) for v in [sector_prices[start],sector_prices[source],nifty[start],nifty[source]]]
 if min(a,b,c,d)<=0:raise ValueError('Positive price-index closes required')
 rs=(b/a)/(d/c)-1
 with localcontext() as ctx:
  ctx.prec=60;value=str(D(rs.numerator)/D(rs.denominator))
 g.update(rs_class='RS_POSITIVE' if rs>0 else 'RS_NONPOSITIVE',rs_value=value,rs_reason='EXACT_SAME_SECTOR20_ENDPOINTS',setup=base['setup'] and rs<=0)
 return g

def replay_parity(old_eps,new_eps,cost):
 count=0;paths=0;old={e['episode_id']:e for e in old_eps};assert set(old)=={e['episode_id'] for e in new_eps}
 for e in new_eps:
  before=old[e['episode_id']];assert set(before['paths'])==set(e['paths'])
  for path,r in e['paths'].items():
   o=before['paths'][path];assert o['daily_marks_sha256']==r['daily_marks_sha256'],(e['episode_id'],path,'daily financial path');assert len(o['trades'])==len(r['trades']);assert len(o['fills'])==len(r['fills'])
   for a,b in zip(o['trades'],r['trades']):
    for k in ['net_pnl','gross_pnl','model_costs','entry_notional','holding_observations','holding_calendar_days','same_day_exit']:assert a[k]==b[k],(e['episode_id'],path,k)
    for side in ['entry','exit']:
     for k in ['session','quantity','price','costs']:assert a[side][k]==b[side][k],(e['episode_id'],path,side,k)
    assert a['exit']['reason']==b['exit']['reason'];count+=1
   paths+=1
 return dict(cost=cost,closed_trades=count,episode_paths=paths,financial_path_exact=True)

def worker(symbol):
 c=_CTX;root=Path(c['root']);out=Path(c['out']);old=json.loads(gzip.decompress((root/c['policy']['source_release']/'stocks'/f'{symbol}.json.gz').read_bytes()));entry=c['profile']['symbols'][symbol];p=root/entry['path'];assert sha(p)==entry['sha256'];packet=json.loads(gzip.decompress(p.read_bytes()));packet=dict(packet,flags=sorted(set(packet.get('flags',[])+FLAGS)));index=old['sector_index'];prices=c['prices'].get(index,{});signals={(r['episode_id'],r['order_session']):r for r in old['signals']};prepared=[];newsignals=[]
 for ep in packet.get('episodes',[]):
  b,a=prepare_episode(ep,c['policy']['config'])
  if b is None:continue
  ad={}
  for i,(bar,action) in enumerate(zip(b.market,a)):
   if action!='BUY':continue
   base=signals[ep['episode_id'],bar.session];assert base['source_session']==b.market[i-1].session and base['engine_decision_allowed']==b.decision_allowed[i];g=filtered_admission(base,bar.session,prices,c['nifty']);ad[bar.session]=g;newsignals.append(g)
  prepared.append((ep,b,a,ad))
 details={};rows=[];claims=[];outcomes=[];decisions=[];audits=[];parity=[]
 for book in ['REFERENCE','SETUP']:
  for cost in c['policy']['config']['costs']:
   eps,rs,cs,os,ds,aa=calculate(symbol,packet,prepared,c['policy']['config'],book,cost);details[book+'_'+cost]=eps
   if book=='REFERENCE':parity.append(replay_parity(old['details']['SETUP_'+cost],eps,cost))
   for r in rs:
    original=next(x for x in old['stock_rows'] if x['book']=='SETUP' and x['path']==r['path']);r.update(sector_index=index or '',industry=old['industry'] or '')
    if original['status'].startswith('EXCLUDED') or original['status']=='UNSUPPORTED_ASSET_SCOPE':r.update(status=original['status'],pf_screen_eligible=False)
   rows+=rs;claims+=cs;outcomes+=os;decisions+=ds;audits+=aa
 result=dict(symbol=symbol,sector_index=index,industry=old['industry'],manifest_sha256=c['manifest_sha256'],signals=newsignals,details=details,stock_rows=rows,claims=claims,outcomes=outcomes,decisions=decisions,audits=audits,baseline_parity=parity,source_flags=packet['flags']);gzip_write(out/'stocks'/f'{symbol}.json.gz',result);return dict(symbol=symbol,manifest_sha256=c['manifest_sha256'],sha256=sha(out/'stocks'/f'{symbol}.json.gz'))

def run(root,out):
 global _CTX
 root=Path(root).resolve();out=root/out;policy_path=root/'config/research/sector_nonpositive_rs_v1.json';policy=json.loads(policy_path.read_text());source=root/policy['source_release'];old=json.loads((source/'manifest.json').read_text());base=json.loads((root/policy['base_policy']).read_text());assert policy['config']==base['config'],'Only RS gate may change';profile=json.loads((root/old['profile']).read_text());inputs=json.loads((source/'sector_inputs.json').read_text());bp=json.loads((root/policy['nifty_profile']).read_text());blocked=set(bp['blocked_regime_dates']);nr=json.loads((root/policy['nifty_candidates']).read_text())['rows'];nifty={r['session']:r['close'] for r in nr if r.get('all_version_closes_agree') is not False and r['session'] not in blocked};prices={k:{r['session']:r['close'] for r in rows if not r['conflicted']} for k,rows in inputs['series'].items()};pins=json.loads((out/'preservation_pins.json').read_text())
 for p in [policy_path,root/'src/backtests/sector_nonpositive_rs_study.py',root/'scripts/run_sector_nonpositive_rs.py',out/'analysis_plan.json']:pins[str(p)]=sha(p)
 verify_pins(pins);manifest=dict(schema='ACTUAL_NONPOSITIVE_SECTOR_RS_ENTRY_FILTER_V1',policy=policy,profile=old['profile'],symbols=old['symbols'],pins=pins,workers=4);assert not (out/'manifest.json').exists(),'Preserve previous attempts';atomic_json(out/'manifest.json',manifest);h=digest(manifest);_CTX=dict(root=str(root),out=str(out),policy=policy,profile=profile,prices=prices,nifty=nifty,manifest_sha256=h);start=time.time()
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(worker,s) for s in manifest['symbols']]
  for i,f in enumerate(as_completed(fs),1):
   r=f.result();atomic_json(out/'receipts'/f"{r['symbol']}.json",r)
   if i%100==0:print(i,'/500',flush=True)
 verify_pins(pins);rows=[];signals=[];claims=[];outcomes=[];decisions=[];audits=[];parity=[]
 for sym in manifest['symbols']:
  d=json.loads(gzip.decompress((out/'stocks'/f'{sym}.json.gz').read_bytes()));rows+=d['stock_rows'];signals+=d['signals'];claims+=d['claims'];outcomes+=d['outcomes'];decisions+=d['decisions'];audits+=d['audits']
  parity.extend(dict(symbol=sym,**r) for r in d['baseline_parity'])
 for name,data in [('stock_wise_results.csv',rows),('primary_stock_results.csv',[r for r in rows if r['path'].endswith('_NATIVE')]),('crossover_admissions.csv',signals),('unresolved_claims.csv',claims),('entry_outcomes.csv',outcomes),('execution_decisions.csv',decisions),('path_cash_audits.csv',audits),('baseline_parity.csv',parity)]:csv_write(out/name,data)
 summary=dict(status='COMPLETE_CONDITIONAL_ACTUAL_RS_FILTER_BACKTEST',manifest_sha256=h,stocks=500,primary_rows=sum(r['path'].endswith('_NATIVE') for r in rows),all_path_rows=len(rows),raw_crossovers=len(signals),eligible_baseline_signals=sum(g['reference'] and g['engine_decision_allowed'] for g in signals),eligible_filtered_signals=sum(g['setup'] and g['engine_decision_allowed'] for g in signals),rs_states=dict(Counter(g['rs_class'] for g in signals)),all_path_claim_rows=len(claims),baseline_replay_financial_path_exact=True,actual_execution_resimulation=True,only_rule_change='ADD_NONPOSITIVE_SECTOR_RS_ENTRY_GATE',elapsed_seconds=round(time.time()-start,1),parameter_search=False,frontend_changed=False,validated_edge=False);atomic_json(out/'summary.json',summary);print(json.dumps(summary),flush=True)
