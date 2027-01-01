#!/usr/bin/env python3
"""Fixed top-cap research batch. Reuse sealed execution; no parameter search."""
from pathlib import Path
import sys,json,gzip,csv,hashlib,multiprocessing,time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
from itertools import groupby
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import sha,atomic_json,gzip_write,csv_write,verify_pins,digest
from backtests.backtest_runtime import prepare_episode
from backtests.verified_cost_study import calculate
from backtests.mean_reversion import prepared_episodes as mr_prepared
from backtests.individual_pf import trade_stats
from backtests.four_arm_trend import all_trades
from backtests.execution_terms import context
from backtests.intraday_service import IntradayService
from backtests.intraday_engine import normalize,parse_session,basis_gate,crossover_actions,Book,FLAGS
from backtests.kite_quality import AnalyticalDataset

OUT=ROOT/'outputs/top10-marketcap-strategies-v1'
SOURCES={'LEADER_REFERENCE':('sector-index-sma200-v1','REFERENCE'),
 'SECTOR200_LEADER':('sector-index-sma200-v1','SETUP'),
 'POSITIVE_RS':('sector-positive-rs-backtest-v1','SETUP'),
 'NONPOSITIVE_RS':('sector-nonpositive-rs-backtest-v1','SETUP')}

def load(p):
 p=Path(p)
 return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())

def close_channel(features):
 """Close-only Donchian interpretation, strict lagged thresholds and next open."""
 closes=[b.forward_close for b in features];a=[None]*len(closes)
 for i in range(20,len(closes)-1):
  if closes[i]>max(closes[i-20:i]):a[i+1]='BUY'
  elif closes[i]<min(closes[i-10:i]):a[i+1]='EXIT'
 return tuple(a)

def opening_range(bars):
 a=[None]*len(bars)
 if len(bars)<5:return a
 hi=max(b['hi'] for b in bars[:3]);lo=min(b['lo'] for b in bars[:3])
 for i in range(3,len(bars)-1):
  if bars[i-1]['cl']<=hi<bars[i]['cl']:a[i+1]='LONG'
  elif bars[i-1]['cl']>=lo>bars[i]['cl']:a[i+1]='SHORT'
 return a

def daily_worker(symbol):
 plan=load(OUT/'analysis_plan.json');profile=load(ROOT/load(ROOT/'data/daily_delivery/latest.json')['profile_path'])
 entry=profile['symbols'][symbol];p=ROOT/entry['path'];assert sha(p)==entry['sha256'];packet=load(p)
 config=load(ROOT/'config/research/sector_index_sma200_v1.json')['config']
 old={name:load(ROOT/'outputs'/folder/'stocks'/f'{symbol}.json.gz') for name,(folder,book) in SOURCES.items()}
 mrpolicy=load(ROOT/'config/research/mean_reversion_rsi2_v1.json')
 result={'symbol':symbol,'details':{},'stock_rows':[],'claims':[],'signals':[],'audits':[],'parity':[],'data_flags':packet.get('flags',[])}
 for strategy in plan['daily']['strategies']:
  cfg=dict(config);prepared=[]
  if strategy=='RSI2_PULLBACK':
   pp,records=mr_prepared(packet,mrpolicy);cfg.update(fast=5,slow=200)
   for ep,b,a in pp:
    ad={bar.session:dict(reference=True,setup=True,source_session=b.market[i-1].session) for i,(bar,act) in enumerate(zip(b.market,a)) if act=='BUY'}
    prepared.append((ep,b,a,ad))
   result['signals'] += [dict(strategy=strategy,**r) for r in records]
  else:
   previous=old.get(strategy);signalmap={(x['episode_id'],x['order_session']):x for x in previous['signals']} if previous else {}
   for ep in packet.get('episodes',[]):
    b,a=prepare_episode(ep,cfg)
    if b is None:continue
    if strategy=='CLOSE_CHANNEL20_10':a=close_channel(b.features)
    ad={}
    for i,(bar,act) in enumerate(zip(b.market,a)):
     if act=='BUY':
      g=signalmap[ep['episode_id'],bar.session] if previous else dict(reference=True,setup=True,source_session=b.market[i-1].session)
      assert g['source_session']<bar.session
      ad[bar.session]=g
     if act:result['signals'].append(dict(strategy=strategy,episode_id=ep['episode_id'],order_session=bar.session,source_session=b.market[i-1].session,action=act,admission=ad.get(bar.session)))
    prepared.append((ep,b,a,ad))
  book=SOURCES[strategy][1] if strategy in SOURCES else 'SETUP'
  for cost in ['CENTRAL','HEAVY']:
   eps,rows,claims,outcomes,decisions,audits=calculate(symbol,packet,prepared,cfg,book,cost)
   # Exactly replay the already-run sector studies: check financial paths, not just PF.
   if strategy in SOURCES:
    prior=old[strategy]['details'][book+'_'+cost];assert len(prior)==len(eps)
    for before,after in zip(prior,eps):
     assert before['episode_id']==after['episode_id']
     for path in after['paths']:
      assert before['paths'][path]['daily_marks_sha256']==after['paths'][path]['daily_marks_sha256'],(symbol,strategy,cost,path)
    result['parity'].append(dict(strategy=strategy,cost=cost,financial_paths_exact=True))
   # Rename legacy signal-specific reason labels for adapters; economics unchanged.
   for e in eps:
    for path,r in e['paths'].items():
     for f in r['fills']:
      f['signal_strategy']=strategy
      if f.get('reason')=='SMA_sticky_exit' and strategy in ['RSI2_PULLBACK','CLOSE_CHANNEL20_10']:
       f['execution_adapter_reason']=f['reason'];f['reason']=strategy+'_STICKY_EXIT'
   result['details'][strategy+'_'+cost]=eps
   for row in rows:
    row.update(strategy=strategy,cost=cost,timeframe='DAILY',book='LONG_ONLY',primary=row['path'].endswith('_NATIVE'),below_20_trades=row['closed_trades']<20,observed_start=min((e['window'][0] for e in eps),default=''),observed_end=max((e['window'][1] for e in eps),default=''),coverage_comparable_across_strategies=False)
    result['stock_rows'].append(row)
   result['claims'] += [dict(strategy=strategy,cost=cost,**c) for c in claims]
   result['audits'] += [dict(strategy=strategy,cost=cost,**a) for a in audits]
 gzip_write(OUT/'daily'/f'{symbol}.json.gz',result)
 return dict(symbol=symbol,rows=len(result['stock_rows']),parity=len(result['parity']))

def intraday_worker(symbol):
 svc=IntradayService();reader=svc.reader;assessment=reader.assessment(symbol);member=assessment['member'];entry=svc.raw['symbols'][symbol];packet=load(ROOT/entry['path']);assert sha(ROOT/entry['path'])==entry['sha256']
 native={r['session']:r for e in packet.get('episodes',[]) for r in e['rows']}
 discrepancies={f['session'] for f in assessment['known_collection_flags'] if f['code']=='DAILY_INTRADAY_RANGE_DIFFERENCE_REVIEW'}
 bp=svc.version/'stocks'/symbol/'basis_differences.json';assert sha(bp)==assessment['artifact_sha256']['basis_differences.json'];discrepancies|={r['session'] for r in load(bp)}
 taskhash={str(t['id']):t['sha'] for t in assessment['source_tasks'] if t['interval']=='5minute'}
 out=OUT/'intraday'/symbol;out.mkdir(parents=True,exist_ok=True);books={};configs={};statecounts=Counter();first=last='';signals=[]
 for cost,slip in [('CENTRAL','0.001'),('HEAVY','0.0025')]:
  c=normalize(dict(symbols=[symbol],slippage_fraction=slip,branches=['STOP_FIRST']))
  configs[cost]=c
  for strategy in ['SMA20_50_5MIN','OPENING_RANGE15']:
   for direction in c['books']:books[strategy,cost,direction]=Book(direction,'STOP_FIRST',c,svc.anchor)
 trades_path=out/'trades.jsonl.gz'
 with gzip.open(trades_path,'wt',compresslevel=3) as tf,gzip.open(out/'sessions.jsonl.gz','wt',compresslevel=3) as sf:
  for day,gg in groupby(reader.rows(symbol),lambda r:r['timestamp'][:10]):
   rows=list(gg)
   if not configs['CENTRAL']['start']<=day<=configs['CENTRAL']['end']:continue
   bars=None
   if member['Series']!='EQ':state='CURRENT_SERIES_'+member['Series']+'_INTRADAY_BLOCKED'
   else:
    try:bars=parse_session(rows);state=basis_gate(bars,native.get(day),day in discrepancies)
    except (ValueError,KeyError):state='SESSION_CONTRACT_FAILED'
   statecounts[state]+=1;sf.write(json.dumps(dict(session=day,state=state))+'\n')
   if not state.startswith('CONDITIONAL_'):continue
   first=first or day;last=day
   acts={'SMA20_50_5MIN':crossover_actions(bars,configs['CENTRAL']),'OPENING_RANGE15':opening_range(bars)}
   for strategy,a in acts.items():
    for i,act in enumerate(a):
     if act:signals.append(dict(session=day,strategy=strategy,action=act,source_bar=bars[i-1]['timestamp'],order_bar=bars[i]['timestamp']))
    for cost in ['CENTRAL','HEAVY']:
     for direction in configs[cost]['books']:
      def emit(t):
       t.update(symbol=symbol,strategy=strategy,cost=cost)
       for side in ['entry','exit']:t[side]['source_sha256']=taskhash[str(t[side]['source_task_id'])]
       if strategy=='OPENING_RANGE15' and t['exit']['reason']=='OPPOSITE_SMA_CROSSOVER':t['exit']['execution_adapter_reason']=t['exit']['reason'];t['exit']['reason']='OPPOSITE_OPENING_RANGE_BREAKOUT'
       tf.write(json.dumps(t,separators=(',',':'))+'\n')
      with localcontext(context()):books[strategy,cost,direction].run_day(bars,a,emit)
 results=[]
 for (strategy,cost,direction),b in books.items():
  with localcontext(context()):r=b.stats()
  r.update(symbol=symbol,strategy=strategy,cost=cost,timeframe='5MIN',primary=True,path=cost+'_STOP_FIRST_NATIVE',observed_start=first,observed_end=last,status='UNRESOLVED_EXECUTION' if b.locked else 'COMPLETE_CONDITIONAL' if first else 'NO_ADMITTED_SESSIONS',data_flags=FLAGS,unresolved_boundary_claims=int(bool(b.locked)),terminal_open_entries=0,pf_screen_eligible=bool(first) and not b.locked)
  results.append(r)
 atomic_json(out/'summary.json',dict(symbol=symbol,results=results,session_states=dict(statecounts),signals=signals,source_flags=assessment.get('global_flags',[]),cost_scope='HEAVY_INTRADAY_SLIPPAGE_ONLY_SAME_CASH_CLOCK'))
 return dict(symbol=symbol,rows=len(results),session_states=dict(statecounts))

def run():
 plan=load(OUT/'analysis_plan.json');profilepath=ROOT/load(ROOT/'data/daily_delivery/latest.json')['profile_path'];profile=load(profilepath)
 ranked=plan['ranking']['rows'];symbols=[r['symbol'] for r in ranked if r['symbol'] in profile['symbols']]
 assert len(symbols)==10
 service=IntradayService();v=service.validate(dict(symbols=symbols,branches=['STOP_FIRST']));intra_manifest=service.manifest(v)
 pins=load(OUT/'preservation_pins.json');pins.update(intra_manifest['pins']);pins[str(profilepath)]=sha(profilepath)
 for s in symbols:
  p=ROOT/profile['symbols'][s]['path'];pins[str(p)]=sha(p)
  for folder,book in set(SOURCES.values()):
   p=ROOT/'outputs'/folder/'stocks'/f'{s}.json.gz';pins[str(p)]=sha(p)
 for p in [Path(__file__).resolve(),ROOT/'tests/test_top10_marketcap.py',ROOT/'config/research/mean_reversion_rsi2_v1.json',ROOT/'config/research/sector_index_sma200_v1.json']:pins[str(p)]=sha(p)
 manifest=dict(plan=plan,symbols=symbols,pins=pins,intraday_source_manifest=intra_manifest,dataset_profile=str(profilepath.relative_to(ROOT)),engine_changed=False,parameter_search=False)
 assert not (OUT/'manifest.json').exists(),'Preserve previous attempts'
 verify_pins(pins);atomic_json(OUT/'manifest.json',manifest);start=time.monotonic()
 for label,fn in [('DAILY',daily_worker),('INTRADAY',intraday_worker)]:
  with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
   fs={pool.submit(fn,s):s for s in symbols}
   for i,f in enumerate(as_completed(fs),1):
    result=f.result();atomic_json(OUT/'progress.json',dict(stage=label,completed=i,total=len(symbols),last=result,elapsed_seconds=round(time.monotonic()-start,1)));print(label,i,'/',len(symbols),result['symbol'],flush=True)
 rows=[];claims=[];parity=[]
 for s in symbols:
  d=load(OUT/'daily'/f'{s}.json.gz');rows+=d['stock_rows'];claims+=d['claims'];parity += [dict(symbol=s,**x) for x in d['parity']];rows+=load(OUT/'intraday'/s/'summary.json')['results']
 ranks={r['symbol']:r for r in ranked}
 for row in rows:row.update(rank=ranks[row['symbol']]['rank'],universe_scope=ranks[row['symbol']]['scope'],market_cap_INR_crore=ranks[row['symbol']]['market_cap_INR_crore'])
 csv_write(OUT/'all_path_stock_results.csv',rows);csv_write(OUT/'stock_wise_results.csv',[r for r in rows if r['primary']]);csv_write(OUT/'daily_unresolved_claims.csv',claims);csv_write(OUT/'sector_replay_parity.csv',parity);csv_write(OUT/'ranking.csv',ranked)
 verify_pins(pins);atomic_json(OUT/'summary.json',dict(status='COMPLETE_WITH_LIMITATIONS',tested_symbols=symbols,primary_top10_tested=9,primary_top10_missing=1,supplemental_symbols=['KOTAKBANK'],primary_result_rows=sum(r['primary'] for r in rows),all_path_rows=len(rows),daily_strategy_books=7,intraday_strategy_books=6,six_families_covered=True,unsupported_families=plan['unsupported'],sector_exact_financial_replays=len(parity),elapsed_seconds=round(time.monotonic()-start,1),fresh_OOS=False,validated_edge=False))
 print(json.dumps(load(OUT/'summary.json')),flush=True)

if __name__=='__main__':run()
