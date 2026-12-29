"""Frozen entry-only Nifty regime comparison over preserved universe inputs."""
from pathlib import Path
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
from decimal import Decimal as D,localcontext
import argparse,gzip,json,multiprocessing,time
from .baseline_brackets_v2 import SPEC,BRANCHES,serial
from .execution_scenarios import SCENARIOS
from .execution_terms import context
from .exploratory_runner import prepare_episode,audit_path,metrics,digest,sha,write_json,write_gzip,csv_write
from .exploratory_kernel import simulate

_BENCHMARK=None

def apply_entry_filter(actions,dates,gates,arm):
 if arm not in ('control','filtered'):raise ValueError('Exact comparison arm required')
 selected=[];suppressed=Counter()
 for action,day in zip(actions,dates):
  g=gates[day];allowed=g['state']!='UNKNOWN' if arm=='control' else g['state']=='BULLISH'
  if action=='BUY' and not allowed:suppressed[g['state']]+=1;action=None
  selected.append(action)
 return tuple(selected),dict(suppressed)

def run_arm(symbol,episode,bundle,actions,gates,arm):
 selected,suppressed=apply_entry_filter(actions,[b.session for b in bundle.market],gates,arm)
 paths={};metric_rows=[];audits={};annual=[]
 with localcontext(context()):
  for scenario in SCENARIOS:
   for branch in BRANCHES:
    for low,overlays in sorted(episode['low_variants'].items()):
     key=f'{scenario["id"]}_{branch}_{low}'
     r=simulate(bundle,episode['rows'],scenario,branch,low,overlays,selected)
     audits[key]=audit_path(r)
     # Explicitly verify every actual fill was backed by a permitted causal gate.
     for fill in r['fills']:
      if fill['side']=='buy':
       g=gates[fill['session']]
       if g['source_session']>=fill['session'] or g['state']=='UNKNOWN' or arm=='filtered' and g['state']!='BULLISH':raise ValueError('Invalid regime entry')
     m=metrics(dict(symbol=symbol,kind='exploratory_regime_comparison',window=episode['window'],results={key:serial(r)}))[0]
     m.update(episode_id=episode['episode_id'],exposure_observations=sum(x['units']>0 for x in r['marks']),ambiguous_sessions=len(r['ambiguous_sessions']));metric_rows.append(m)
     years=defaultdict(list)
     for t in r['trades']:years[t['exit']['session'][:4]].append(t['net_pnl'])
     for year,pnls in years.items():annual.append(dict(symbol=symbol,episode_id=episode['episode_id'],path=key,year=year,trades=len(pnls),net_pnl=str(sum(pnls,D(0)))))
     r['daily_marks_sha256']=digest(serial(r['marks']))
     if key!='CENTRAL_STOP_FIRST_NATIVE':r['marks']=[]
     paths[key]=serial(r)
 return dict(episode_id=episode['episode_id'],window=episode['window'],metrics=metric_rows,audits=audits,paths=paths,annual=annual,entry_cross_suppression=suppressed)

def initialize(root):
 global _BENCHMARK
 from .regime_filter import load_benchmark
 _BENCHMARK=load_benchmark(root)

def worker(root,out,symbol,manifest_sha,packet_sha):
 from .regime_filter import eligibility
 root=Path(root);out=Path(out);packet_path=root/'outputs/exploratory-universe-20261222-v3/inputs'/f'{symbol}.json.gz'
 receipt=out/'receipts'/f'{symbol}.json'
 if receipt.exists():
  r=json.loads(receipt.read_text())
  if r['manifest_sha256']!=manifest_sha:raise ValueError('Manifest mismatch')
  for arm,h in r['output_sha256'].items():
   if sha(out/arm/'stocks'/f'{symbol}.json.gz')!=h:raise ValueError('Cached result mismatch')
  return r|{'cached':True}
 try:
  if sha(packet_path)!=packet_sha:raise ValueError('Frozen packet changed')
  data=json.loads(gzip.decompress(packet_path.read_bytes()));outputs={'control':[],'filtered':[]};gate_counts=Counter();gate_rows=[]
  for episode in data['episodes']:
   bundle,actions=prepare_episode(episode);gates=eligibility([b.session for b in bundle.market],_BENCHMARK)
   gate_counts.update(g['state'] for g in gates.values())
   for i,(b,action) in enumerate(zip(bundle.market,actions)):
    if action=='BUY':gate_rows.append(dict(symbol=symbol,episode_id=episode['episode_id'],session=b.session,**gates[b.session]))
   for arm in outputs:outputs[arm].append(run_arm(symbol,episode,bundle,actions,gates,arm))
  hashes={}
  for arm,episodes in outputs.items():
   dest=out/arm/'stocks'/f'{symbol}.json.gz';write_gzip(dest,dict(symbol=symbol,manifest_sha256=manifest_sha,input_sha256=packet_sha,metadata={k:v for k,v in data.items() if k!='episodes'},episodes=episodes));hashes[arm]=sha(dest)
  write_gzip(out/'gate_crosses'/f'{symbol}.json.gz',gate_rows)
  r=dict(symbol=symbol,state='COMPLETE' if data['episodes'] else data['status'],episodes=len(data['episodes']),manifest_sha256=manifest_sha,output_sha256=hashes,gate_states=dict(gate_counts),cached=False)
 except Exception as exc:r=dict(symbol=symbol,state='ERROR',error=f'{type(exc).__name__}: {exc}',manifest_sha256=manifest_sha,output_sha256={})
 write_json(receipt,r);return r

def run(root,out,workers=4):
 from .regime_filter import load_benchmark
 from .individual_pf import compare_directories
 root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 base=root/'outputs/exploratory-universe-20261222-v3';old=json.loads((base/'manifest.json').read_text());config=root/'config/research/regime_comparison_v1.json'
 symbols=old['symbols'];benchmark=load_benchmark(root)
 # Source packets and old results are frozen rather than rebuilt differently.
 pins=[config,base/'manifest.json',root/'config/research/benchmark_nifty50_v1.json',root/'outputs/panel-qualification-20261221/split_review/nifty50_close_candidates.json']+sorted((root/'src/backtests').glob('*.py'))
 pins+=[base/'inputs'/f'{s}.json.gz' for s in symbols]+[base/'stocks'/f'{s}.json.gz' for s in symbols]
 manifest=dict(schema='FIXED_REGIME_COMPARISON_RUN_V1',config=json.loads(config.read_text()),baseline_spec=SPEC,symbols=symbols,benchmark_provenance=benchmark['provenance'],pins={str(p.relative_to(root)):sha(p) for p in pins},workers=workers)
 path=out/'manifest.json'
 if path.exists() and json.loads(path.read_text())!=manifest:raise ValueError('Changed frozen run; choose new folder')
 write_json(path,manifest);write_json(out/'benchmark_regimes.json',benchmark);h=digest(manifest);start=time.monotonic();receipts=[]
 print(f'Frozen {len(symbols)} labels, two arms, {workers} workers: {h}',flush=True)
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork'),initializer=initialize,initargs=(str(root),)) as pool:
  futures=[pool.submit(worker,str(root),str(out),s,h,manifest['pins'][str((base/'inputs'/f'{s}.json.gz').relative_to(root))]) for s in symbols]
  for f in as_completed(futures):
   receipts.append(f.result())
   if len(receipts)%25==0 or len(receipts)==len(symbols):
    progress=dict(completed=len(receipts),total=len(symbols),states=dict(Counter(r['state'] for r in receipts)),elapsed_seconds=round(time.monotonic()-start,1));write_json(out/'progress.json',progress);print(json.dumps(progress),flush=True)
 changed=[p for p,h in manifest['pins'].items() if sha(root/p)!=h]
 if changed:write_json(out/'invalidated_run.json',dict(changed=changed));raise ValueError('Pinned code/data changed during execution')
 csv_write(out/'coverage.csv',[{k:v for k,v in r.items() if k not in ('output_sha256','gate_states')}|{'gate_states':json.dumps(r.get('gate_states',{}))} for r in receipts])
 if any(r['state']=='ERROR' for r in receipts):raise ValueError('Stock errors retained in coverage.csv; do not publish as complete')
 report=compare_directories(out/'control',out/'filtered',out)
 write_json(out/'execution_summary.json',dict(states=dict(Counter(r['state'] for r in receipts)),stocks=len(symbols),elapsed_seconds=round(time.monotonic()-start,1),gate_states=dict(sum((Counter(r.get('gate_states',{})) for r in receipts),Counter())),shared_capital_portfolio=False,optimization=False))
 print('Comparison files ready',flush=True);return report
