"""Check calendar reservation/exposure access; never runs a strategy."""
from pathlib import Path
import argparse,json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.evaluation_split import authorize_date

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--contract',type=Path,default=R/'config/research/evaluation_split_v1.json');p.add_argument('--session',required=True);p.add_argument('--purpose',choices=['development','retrospective_evaluation','prospective_evaluation'],required=True);p.add_argument('--activation',type=Path);a=p.parse_args()
 try:
  v=json.loads(a.contract.read_text());activation=json.loads(a.activation.read_text()) if a.activation else None
  result=authorize_date(v,a.session,purpose=a.purpose,activation=activation,root=R);print(json.dumps(result,indent=2))
 except (ValueError,KeyError) as exc:print(json.dumps(dict(state='REFUSED',reason=str(exc)),indent=2));raise SystemExit(1)
if __name__=='__main__':main()
