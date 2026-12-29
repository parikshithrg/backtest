"""Freeze accepted scope and run all ordinary-stock audits offline in parallel."""
import argparse,json,sys,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.readiness_evidence import build_evidence_inventory
from backtests.readiness_runner import freeze_snapshot,audit_existing

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--reuse-snapshot',action='store_true');p.add_argument('--workers',type=int,default=4);a=p.parse_args();root=ROOT/'data/public_collection'
 if not a.reuse_snapshot:
  c=sqlite3.connect((root/'market.sqlite3').as_uri()+'?mode=ro',uri=True)
  try:symbols=[sid[4:] for sid,m in c.execute("select id,metadata from series where id like 'NSE:%' and exists(select 1 from observations where series_id=series.id)") if json.loads(m).get('asset_class')=='equity']
  finally:c.close()
  inventory=build_evidence_inventory(ROOT,symbols);policy=json.loads((ROOT/'config/universe_readiness_v2.json').read_text());manifest=freeze_snapshot(root,a.output,policy,inventory);print(json.dumps(dict(phase='snapshot_frozen',**manifest)),flush=True)
 summary=audit_existing(a.output,ROOT/'data/readiness_cache',workers=a.workers,result_name='cached_replay' if (a.output/'audit/summary.json').exists() else 'audit');print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
