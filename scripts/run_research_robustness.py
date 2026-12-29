#!/usr/bin/env python3
from pathlib import Path
import argparse,json,time
from backtests.exploratory_runner import sha,write_json
from backtests.stock_robustness import run_robustness
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--workers',type=int,choices=range(1,5),default=4);a=p.parse_args();root=Path(__file__).resolve().parents[1];out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
pins=[root/'config/research/robustness_shared_capital_v1.json',root/'outputs/regime-comparison-20261222/manifest.json']+sorted((root/'src/backtests').glob('*.py'))
for arm in ['control','filtered']:pins+=sorted((root/'outputs/regime-comparison-20261222'/arm/'stocks').glob('*.json.gz'))
m=dict(scope='STOCK_ROBUSTNESS_AND_EXPANDING_SELECTION',frozen_config=json.loads((root/'config/research/robustness_shared_capital_v1.json').read_text()),pins={str(p.relative_to(root)):sha(p) for p in pins},workers=a.workers)
if (out/'manifest.json').exists():raise ValueError('Choose new output directory; original attempts are preserved')
write_json(out/'manifest.json',m);s=run_robustness(root,out,a.workers);changed=[p for p,h in m['pins'].items() if sha(root/p)!=h]
if changed:write_json(out/'invalidated_run.json',dict(changed=changed));raise ValueError('Inputs or code changed during run')
print(json.dumps({k:{n:v for n,v in x.items() if n!='annual'} for k,x in s['arms'].items()}))
