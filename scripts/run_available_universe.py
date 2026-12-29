#!/usr/bin/env python3
"""Run the frozen fixed baseline with explicit exploratory data limitations."""
import argparse
from pathlib import Path
from backtests.exploratory_runner import run
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--workers',type=int,choices=range(1,5),default=4);p.add_argument('--symbols',nargs='*')
a=p.parse_args();run(Path(__file__).resolve().parents[1],a.out,a.workers,a.symbols)
