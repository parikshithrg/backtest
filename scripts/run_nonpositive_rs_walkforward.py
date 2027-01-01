#!/usr/bin/env python3
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.nonpositive_rs_walkforward import run
if __name__=='__main__':run(ROOT,'outputs/nonpositive-rs-walkforward-v1')
