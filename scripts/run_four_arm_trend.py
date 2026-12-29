#!/usr/bin/env python3
"""Run the frozen four-arm daily trend comparison without modifying old runs."""
from pathlib import Path
import argparse,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.four_arm_trend import run
p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'outputs/four-arm-trend-20261228'));p.add_argument('--workers',type=int,choices=range(1,5),default=4);a=p.parse_args();run(ROOT,a.out,a.workers)
