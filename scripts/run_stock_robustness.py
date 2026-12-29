#!/usr/bin/env python3
from pathlib import Path
import argparse
from backtests.stock_robustness import run_robustness
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--workers',type=int,choices=range(1,5),default=4);a=p.parse_args();run_robustness(Path(__file__).resolve().parents[1],a.out,a.workers)
