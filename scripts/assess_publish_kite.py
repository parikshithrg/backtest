"""Offline parallel quality assessment and isolated daily/five-minute publication."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.kite_quality import run_assessment

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',default='outputs/kite-quality-20261227');p.add_argument('--workers',type=int,default=6)
    args=p.parse_args()
    if not 1<=args.workers<=8:raise SystemExit('Use 1..8 bounded workers')
    path,manifest=run_assessment(ROOT/args.work,args.workers)
    print(json.dumps(dict(publication=str(path),totals=manifest['totals']),indent=2))
