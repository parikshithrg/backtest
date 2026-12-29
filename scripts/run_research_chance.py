#!/usr/bin/env python3
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse
from pathlib import Path
from backtests.research_chance import run
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',default='outputs/research-confirmation-20261228/chance');p.add_argument('--workers',type=int,default=2);a=p.parse_args();run(Path(__file__).resolve().parents[1],a.out,a.workers)
