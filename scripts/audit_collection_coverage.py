"""Publish source-based coverage gaps and historical symbol segments."""
import argparse
import csv
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.collection_reader import read_report,connect
from backtests.coverage_audit import audit
from backtests.data_store import atomic_json


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT/'data/public_collection')
    p.add_argument('--output',type=Path,default=ROOT/'outputs/symbol-history-v1')
    args=p.parse_args();c=connect(args.root)
    try:report=audit(c,read_report(args.root))
    finally:c.close()
    args.output.mkdir(parents=True,exist_ok=True)
    atomic_json(args.output/'coverage_audit.json',report)
    with (args.output/'identity_segments.csv').open('w',newline='') as f:
        fields=['series_id','raw_symbol','identity_status','observations','first','last']
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(report['identity_segments'])
    atomic_json(args.root/'coverage_audit.json',report)
    print(json.dumps({k:v for k,v in report.items() if k not in ('coverage','identity_segments')},indent=2))


if __name__=='__main__':main()
