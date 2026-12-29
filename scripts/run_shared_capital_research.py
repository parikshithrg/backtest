#!/usr/bin/env python3
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from itertools import product
import argparse,json,multiprocessing,time
from backtests.shared_capital import simulate_portfolio,load_selected
from backtests.exploratory_runner import sha,digest,write_json,write_gzip,csv_write

def task(root,out,case,manifest_hash):
 arm,cost,branch,priority=case;key='_'.join(case);out=Path(out);dest=out/'cases'/f'{key}.json.gz';receipt=out/'receipts'/f'{key}.json'
 if receipt.exists():
  r=json.loads(receipt.read_text())
  if r['manifest_sha256']!=manifest_hash or sha(dest)!=r['sha256']:raise ValueError('Frozen shared-capital cache mismatch')
  return r|dict(cached=True)
 result=simulate_portfolio(root,arm,cost,branch,priority);write_gzip(dest,result);r=dict(case=key,arm=arm,cost=cost,branch=branch,priority=priority,sha256=sha(dest),manifest_sha256=manifest_hash,cached=False)
 write_json(receipt,r);return r

def run(root,out,workers):
 import gzip
 root=Path(root);out=Path(out);out.mkdir(parents=True,exist_ok=True);cfg=root/'config/research/robustness_shared_capital_v1.json';baseline=root/'outputs/regime-comparison-20261222';selected={arm:load_selected(root,arm) for arm in ['control','filtered']};symbols=sorted(set().union(*(s.keys() for s in selected.values())))
 pins=[cfg,baseline/'historical_selection_followthrough.csv',baseline/'individual_pf_summary.json',root/'config/research/benchmark_nifty50_v1.json',root/'outputs/panel-qualification-20261221/split_review/nifty50_close_candidates.json',Path(__file__).resolve()]+sorted((root/'src/backtests').glob('*.py'))
 pins+=[root/'outputs/exploratory-universe-20261222-v3/inputs'/f'{symbol}.json.gz' for symbol in symbols]
 manifest=dict(schema='SHARED_CAPITAL_FROZEN_RUN_V1',contract=json.loads(cfg.read_text()),selected_training_rows=selected,pins={str(p.relative_to(root)):sha(p) for p in pins},workers=workers)
 if (out/'manifest.json').exists() and json.loads((out/'manifest.json').read_text())!=manifest:raise ValueError('Use new directory after code/input changes')
 write_json(out/'manifest.json',manifest);h=digest(manifest);cases=list(product(['control','filtered'],['LIGHT','CENTRAL','HEAVY'],['STOP_FIRST','TARGET_FIRST'],['DEVELOPMENT_PF_DESC','ALPHABETICAL','REVERSE_ALPHABETICAL']));start=time.monotonic();receipts=[]
 print('Frozen36shared-capitalcases;4parallelworkers',flush=True)
 with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
  futures=[pool.submit(task,str(root),str(out),case,h) for case in cases]
  for f in as_completed(futures):
   receipts.append(f.result());print(json.dumps(dict(completed=len(receipts),total=len(cases),elapsed_seconds=round(time.monotonic()-start,1))),flush=True)
 changed=[p for p,old in manifest['pins'].items() if sha(root/p)!=old]
 if changed:write_json(out/'invalidated_run.json',dict(changed=changed));raise ValueError('Source/code changed during run')
 summaries=[];stockrows=[]
 for receipt in sorted(receipts,key=lambda r:r['case']):
  r=json.loads(gzip.decompress((out/'cases'/f'{receipt["case"]}.json.gz').read_bytes()));summaries.append(dict(case=receipt['case'],arm=r['arm'],cost=r['scenario']['id'],branch=r['branch'],priority=r['priority'],selected_stocks=len(r['selected_symbols']),closed_trades=r['closed_trades'],ending_equity_reference=r['ending_equity'],ending_cash_plus_active_marks=r['ending_liquid_equity_mark'],ending_frozen_claim_reference=r['ending_locked_claim_mark'],account_change_reference=r['account_change'],max_drawdown_pct_reference=r['max_drawdown_pct'],frozen_claims=len(r['locked_claims']),unresolved_end_positions=len(r['ending_positions']),capital_rejections=sum(x['reason'] in ['INSUFFICIENT_SHARED_SPENDABLE_CASH','MAX_SHARED_POSITIONS'] for x in r['rejections']),max_occupied_slots=max(x['occupied_slots'] for x in r['marks']),min_spendable_cash=min(float(x['spendable']) for x in r['marks']),cash_and_equity_replay=r.get('cash_replay_check','SEE_INDEPENDENT_AUDIT')))
  for row in r['stock_metrics']:stockrows.append({k:json.dumps(v) if isinstance(v,(dict,list)) else v for k,v in row.items()}|dict(case=receipt['case']))
 csv_write(out/'portfolio_cases.csv',summaries);csv_write(out/'shared_stock_metrics.csv',stockrows);write_json(out/'summary.json',dict(cases=len(cases),workers=workers,elapsed_seconds=round(time.monotonic()-start,1),primary=[r for r in summaries if r['cost']=='CENTRAL' and r['branch']=='STOP_FIRST' and r['priority']=='DEVELOPMENT_PF_DESC'],all_cases=summaries,portfolio_value_is_reference_when_claims_locked=True));print(json.dumps(dict(complete=len(receipts),elapsed_seconds=round(time.monotonic()-start,1))),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--workers',type=int,choices=range(1,5),default=4);a=p.parse_args();run(Path(__file__).resolve().parents[1],Path(a.out).resolve(),a.workers)
