#!/usr/bin/env python3
from pathlib import Path
import argparse
from backtests.delivery_leadership_study import run
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',default='outputs/delivery-leadership-v1');p.add_argument('--workers',type=int,choices=range(1,5),default=4);a=p.parse_args();run(Path(__file__).resolve().parents[1],a.out,a.workers)
