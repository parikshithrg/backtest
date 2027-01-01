"""One frozen sector-index SMA200 experiment; reuses verified execution unchanged."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
import json,gzip,time,multiprocessing
from .backtest_service import sha,digest,atomic_json,gzip_write,csv_write,verify_pins
from .backtest_runtime import prepare_episode
from .verified_cost_study import calculate
from .execution_terms import context
from .baseline_brackets_v2 import serial
_CTX=None
FLAGS=['ACTUAL_NSE_SECTOR_INDEX200_REPLACES_NIFTY50_MARKET_GATE','STOCK_LEADERSHIP_VS_SECTOR_INDEX_NOT_OLD_PEER_PROXY','CURRENT_INDUSTRY_EXPOSURE_MAPPING_NOT_HISTORICAL_INDEX_MEMBERSHIP','INDEX_BACKCAST_AND_HISTORICAL_PUBLICATION_NOT_CERTIFIED','OBSERVED_INDEX_CLOCK_NOT_FULL_EXCHANGE_CALENDAR','ALREADY_VIEWED_HISTORY_NOT_FRESH_OOS','INDEPENDENT_EPISODE_ACCOUNTS_NOT_SHARED_CAPITAL','CONSTANT_CURRENT_FEE_SCENARIO_NOT_HISTORICAL_FEES']

def build_sector_states(rows):
 dates=[r['session'] for r in rows]
 if dates!=sorted(set(dates)):raise ValueError('Unique ordered sector dates required')
 result={}
 with localcontext() as ctx:
  ctx.prec=60
  for i,r in enumerate(rows):
   base=dict(source_session=r['session'],state='UNKNOWN',reason='LESS_THAN200_OBSERVED_CLOSES',observations=min(i+1,200),close=r['close'],sma200='',sector_return20='',return_start='',sma200_slope20='',slope_state='UNKNOWN')
   if i<199:result[r['session']]=base;continue
   window=rows[i-199:i+1]
   if any(x['conflicted'] for x in window):base['reason']='CONFLICTED_SECTOR200_WINDOW';result[r['session']]=base;continue
   values=[F(x['close']) for x in window];sma=sum(values,F(0))/200;v=F(r['close']);avg=D(sma.numerator)/D(sma.denominator);base.update(state='ABOVE200' if v>sma else 'NOT_ABOVE200',reason='EXACT_SOURCE_OBSERVED_WINDOW',sma200=str(avg))
   if not any(x['conflicted'] for x in rows[i-20:i+1]):base.update(sector_return20=str(D(r['close'])/D(rows[i-20]['close'])-1),return_start=rows[i-20]['session'])
   if i>=219 and not any(x['conflicted'] for x in rows[i-219:i-19]):
    prior=sum((F(x['close']) for x in rows[i-219:i-19]),F(0))/200;base.update(sma200_slope20=str(sma/prior-1),slope_state='RISING' if sma>prior else 'NONRISING')
   result[r['session']]=base
 return result

def sector_admission(previous,episode_rows,states,index,industry):
 base=dict(reference=False,setup=False,state='UNKNOWN',source_session=previous,sector_index=index,industry=industry)
 if index is None:return dict(base,reason='UNMAPPED_INDUSTRY')
 gate=states.get(previous)
 if gate is None:return dict(base,reason='EXACT_SECTOR_SESSION_MISSING')
 if gate['source_session']!=previous:raise ValueError('Noncausal sector source')
 base.update(sector_state=gate['state'],sector_close=gate['close'],sector_sma200=gate['sma200'],sector_slope_state=gate['slope_state'])
 if gate['state']=='UNKNOWN' or not gate['return_start']:return dict(base,reason=gate['reason'])
 earlier=gate['return_start']
 if earlier>=previous:raise ValueError('Noncausal return endpoints')
 if earlier not in episode_rows or previous not in episode_rows:return dict(base,reason='STOCK_SECTOR_ENDPOINTS_NOT_IN_SAME_EPISODE')
 with localcontext() as ctx:
  ctx.prec=60
  prices=[D(episode_rows[d]['research_price']['close']) for d in [earlier,previous]]
  if any(not v.is_finite() or v<=0 for v in prices):raise ValueError('Invalid stock research closes')
  stock=prices[1]/prices[0]-1;sector=D(gate['sector_return20']);leader=stock>sector
 return dict(base,reference=leader,setup=leader and gate['state']=='ABOVE200',state='SECTOR_LEADER_ABOVE200' if leader and gate['state']=='ABOVE200' else 'LEADER_SECTOR_NOT_ABOVE200' if leader else 'STOCK_NOT_SECTOR_LEADER',reason='KNOWN_COVERAGE',stock_return=str(stock),sector_return=str(sector),return_start=earlier)

def worker(symbol):
 ctx=_CTX;root=Path(ctx['root']);out=Path(ctx['out']);entry=ctx['profile']['symbols'][symbol];p=root/entry['path'];assert sha(p)==entry['sha256'];packet=json.loads(gzip.decompress(p.read_bytes()));packet=dict(packet,flags=sorted(set(packet.get('flags',[])+FLAGS)));industry=ctx['industries'].get(symbol);index=ctx['mapping'].get(industry);states=ctx['states'].get(index,{});prepared=[];signals=[]
 for ep in packet.get('episodes',[]):
  b,a=prepare_episode(ep,ctx['policy']['config'])
  if b is None:continue
  ad={};episode_rows={r['session']:r for r in ep['rows']}
  for i,(bar,action) in enumerate(zip(b.market,a)):
   if action!='BUY':continue
   previous=b.market[i-1].session;g=sector_admission(previous,episode_rows,states,index,industry);g['episode_id']=ep['episode_id'];ad[bar.session]=g;signals.append(dict(symbol=symbol,order_session=bar.session,engine_decision_allowed=b.decision_allowed[i],**g))
  prepared.append((ep,b,a,ad))
 details={};rows=[];claims=[];outcomes=[];decisions=[];audits=[]
 for book in ['REFERENCE','SETUP']:
  for cost in ctx['policy']['config']['costs']:
   eps,rs,cs,os,ds,aa=calculate(symbol,packet,prepared,ctx['policy']['config'],book,cost);details[book+'_'+cost]=eps
   for r in rs:
    r.update(sector_index=index or '',industry=industry or '',sector_history_available=bool(states),known_sector200_crosses=sum(g['reason']=='KNOWN_COVERAGE' for g in signals))
    if not index:r.update(status='EXCLUDED_UNMAPPED_SECTOR',pf_screen_eligible=False)
    elif not states:r.update(status='EXCLUDED_NO_SECTOR_HISTORY',pf_screen_eligible=False)
    elif not any(x['state']!='UNKNOWN' for x in states.values()):r.update(status='EXCLUDED_LT200_VALID_SECTOR_OBSERVATIONS',pf_screen_eligible=False)
    elif not any(g['reason']=='KNOWN_COVERAGE' for g in signals):r.update(coverage_state='NO_KNOWN_SECTOR_STOCK_ENDPOINT_CROSS')
   rows+=rs;claims+=cs;outcomes+=os;decisions+=ds;audits+=aa
 result=dict(symbol=symbol,sector_index=index,industry=industry,manifest_sha256=ctx['manifest_sha256'],signals=signals,details=details,stock_rows=rows,claims=claims,outcomes=outcomes,decisions=decisions,audits=audits,source_flags=packet['flags']);gzip_write(out/'stocks'/f'{symbol}.json.gz',result);return dict(symbol=symbol,sha256=sha(out/'stocks'/f'{symbol}.json.gz'),signal_count=len(signals))

def run(root,out):
 global _CTX
 root=Path(root).resolve();out=root/out;policy_path=root/'config/research/sector_index_sma200_v1.json';policy=json.loads(policy_path.read_text());old=json.loads((root/'outputs/delivery-leadership-cost-corrected-v1/manifest.json').read_text());profile=json.loads((root/old['profile']).read_text());inputs=json.loads((out/'sector_inputs.json').read_text());snap=json.loads((root/'outputs/universe-readiness-20261215/snapshot/stocks.json').read_text());industries={r['metadata']['symbol']:r['metadata']['industry'] for r in snap};states={name:build_sector_states(rows) for name,rows in inputs['series'].items()};pins=json.loads((out/'preservation_pins.json').read_text())
 for p in [policy_path,root/'src/backtests/sector_index_study.py',root/'scripts/run_sector_index_study.py',out/'sector_inputs.json']:
  pins[str(p)]=sha(p)
 for e in profile['symbols'].values():pins[str(root/e['path'])]=e['sha256']
 verify_pins(pins);manifest=dict(schema='ACTUAL_SECTOR200_REPLACES_MARKET_PROXY_V1',policy=policy,profile=old['profile'],pins=pins,symbols=sorted(profile['symbols']),workers=4);assert not (out/'manifest.json').exists();atomic_json(out/'manifest.json',manifest);h=digest(manifest);_CTX=dict(root=str(root),out=str(out),policy=policy,profile=profile,industries=industries,mapping=inputs['mapping'],states=states,manifest_sha256=h);start=time.time();atomic_json(out/'sector_states.json',states)
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(worker,s) for s in manifest['symbols']]
  for i,f in enumerate(as_completed(fs),1):
   r=f.result();atomic_json(out/'receipts'/f"{r['symbol']}.json",r)
   if i%100==0:print(i,'/500',flush=True)
 verify_pins(pins);rows=[];signals=[];claims=[];outcomes=[];decisions=[];audits=[]
 for sym in manifest['symbols']:
  d=json.loads(gzip.decompress((out/'stocks'/f'{sym}.json.gz').read_bytes()));rows+=d['stock_rows'];signals+=d['signals'];claims+=d['claims'];outcomes+=d['outcomes'];decisions+=d['decisions'];audits+=d['audits']
 for name,rs in [('stock_wise_results.csv',rows),('primary_stock_results.csv',[r for r in rows if r['path'].endswith('_NATIVE')]),('crossover_admissions.csv',signals),('unresolved_claims.csv',claims),('entry_outcomes.csv',outcomes),('execution_decisions.csv',decisions),('path_cash_audits.csv',audits)]:csv_write(out/name,rs)
 summary=dict(status='COMPLETE_CONDITIONAL_SECTOR_INDEX_EXPERIMENT',stocks=len(manifest['symbols']),manifest_sha256=h,primary_rows=sum(r['path'].endswith('_NATIVE') for r in rows),all_rows=len(rows),claims=len(claims),all_crossover_signals=len(signals),eligible_setup_signals=sum(g['setup'] and g['engine_decision_allowed'] for g in signals),eligible_control_signals=sum(g['reference'] and g['engine_decision_allowed'] for g in signals),signal_states=dict(Counter(g['reason'] for g in signals)),elapsed_seconds=round(time.time()-start,1),nifty50_gate=False,actual_engine_resimulation=True,parameter_search=False,fresh_OOS=False,frontend_changed=False,validated_edge=False)
 atomic_json(out/'summary.json',summary);print(json.dumps(summary),flush=True)
