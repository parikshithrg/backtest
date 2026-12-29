#!/usr/bin/env python3
from pathlib import Path
import argparse
from backtests.regime_runner import run
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--workers',choices=range(1,5),type=int,default=4);a=p.parse_args();run(Path(__file__).resolve().parents[1],a.out,a.workers)
