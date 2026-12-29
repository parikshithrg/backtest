#!/usr/bin/env python3
from pathlib import Path
import argparse,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.mean_reversion import run
p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'outputs/mean-reversion-20261228'));p.add_argument('--workers',type=int,choices=range(1,5),default=4);a=p.parse_args();run(ROOT,a.out,a.workers)
