#!/usr/bin/env python3
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.sector_nonpositive_rs_study import run
if __name__=='__main__':run(ROOT,'outputs/sector-nonpositive-rs-backtest-v1')
