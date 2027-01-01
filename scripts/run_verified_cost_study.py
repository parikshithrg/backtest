#!/usr/bin/env python3
from pathlib import Path
from backtests.verified_cost_study import run
if __name__=='__main__':run(Path(__file__).resolve().parents[1],Path(__file__).resolve().parents[1]/'outputs/delivery-leadership-cost-corrected-v1',4)
