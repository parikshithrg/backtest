"""Prepare the post-collection readiness work queue; do not run audits/backtests."""
from pathlib import Path
import argparse,json,sys,sqlite3
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.readiness_plan import build_plan,queue_csv

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    if a.output.exists():raise ValueError('Use a fresh output directory to preserve prior plans')
    progress=json.loads((ROOT/'data/public_collection/collection_progress.json').read_text());policy=json.loads((ROOT/'config/universe_readiness_v1.json').read_text())
    c=sqlite3.connect((ROOT/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
    try:
        stocks=[]
        for sid,m in c.execute("SELECT id,metadata FROM series WHERE id LIKE 'NSE:%' AND EXISTS(SELECT 1 FROM observations WHERE series_id=series.id)"):
            metadata=json.loads(m)
            if metadata.get('asset_class')=='equity':stocks.append(dict(series_id=sid,asset_class='equity',has_prices=True,metadata=metadata))
    finally:c.close()
    result=build_plan(progress,stocks,policy)
    immutable_write(a.output/'work_plan.json',encoded(result));immutable_write(a.output/'stock_queue.csv',queue_csv(result));immutable_write(a.output/'policy.json',encoded(policy))
    print(json.dumps({k:result[k] for k in ['plan_id','collection_gate','kind','stock_count','workers','worker_loads','snapshot_frozen','backtesting_admitted']},indent=2))
if __name__=='__main__':main()
