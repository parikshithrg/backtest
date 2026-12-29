"""Freeze, run or inspect reproducible per-stock research batches (no network)."""
from pathlib import Path
import argparse,json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write,digest
from backtests.universe_runner import code_pins,sha,packet_from_frozen_reliance,run_plan,verify_admission,safe
from backtests.universe_inputs import RECIPE

def freeze(output,trial_id,catalog_path=None):
 output=output.resolve()
 if not output.is_relative_to(R):raise ValueError('Project-local plan directory required')
 universe=R/'outputs/universe-readiness-20261215/snapshot/stocks.json';stocks=json.loads(universe.read_text())
 if len(stocks)!=500:raise ValueError('Expected original frozen500 universe')
 receipt=R/'outputs/baseline-brackets-20261220/trial_receipt.json';packet=packet_from_frozen_reliance(R,receipt);p=output/'packets/RELIANCE.json';immutable_write(p,encoded(packet))
 catalog={};catalog_pin={}
 if catalog_path:
  catalog_path=safe(R,str(catalog_path));source=json.loads(catalog_path.read_text())
  if source.get('schema')!='REVIEWED_UNIVERSE_ADMISSIONS_V1':raise ValueError('Reviewed admission catalog required')
  for e in source['entries']:
   if e['symbol'] in catalog or e['symbol'] not in {s['symbol'] for s in stocks}:raise ValueError('Unknown/duplicate admission symbol')
   candidate=safe(R,e['packet_path'])
   if sha(candidate)!=e['packet_sha256']:raise ValueError('Catalog packet changed')
   verify_admission(R,e,json.loads(candidate.read_text()));catalog[e['symbol']]=dict(e,state='ADMITTED')
  catalog_pin={str(catalog_path.relative_to(R)):sha(catalog_path)}
 entries=[]
 for stock in sorted(stocks,key=lambda s:s['symbol']):
  symbol=stock['symbol']
  if symbol in catalog:entries.append(catalog[symbol])
  elif symbol=='RELIANCE':entries.append(dict(symbol=symbol,state='ADMITTED',packet_path=str(p.relative_to(R)),packet_sha256=sha(p),admission=dict(kind='FROZEN_RELIANCE_V2',receipt_path=str(receipt.relative_to(R)),receipt_sha256=sha(receipt))))
  else:entries.append(dict(symbol=symbol,state='REVIEW',reasons=['NO_QUALIFIED_EXECUTION_PACKET_FOR_REGISTERED_RECIPE','Raw data/window input readiness alone does not admit a strategy simulation']))
 pins={str(universe.relative_to(R)):sha(universe),str(receipt.relative_to(R)):sha(receipt)}
 # Revalidate every original receipt dependency once at each batch boundary.
 pins.update(json.loads(receipt.read_text())['pins']);pins.update(catalog_pin)
 plan=dict(schema='LEAN_UNIVERSE_PLAN_V1',trial_id=trial_id,scope='CURRENT500_SNAPSHOT_ISOLATED_STOCK_RESEARCH_EXISTING_ADMISSIONS_ONLY',recipe=RECIPE,code_pins=code_pins(R),input_pins=pins,entries=entries,survivorship_bias='CURRENT_CONSTITUENT_SNAPSHOT_NOT_POINT_IN_TIME_HISTORICAL_UNIVERSE',qualifications=['Only RELIANCE2007–2019 has an imported conditional execution admission','No new strategy hypothesis or unseen-data test','Input audit reports attest reviewed scope; runtime hashes bind bytes, not truth'])
 immutable_write(output/'plan.json',encoded(plan));return dict(plan=str(output/'plan.json'),stocks=len(entries),admitted=sum(e['state']=='ADMITTED' for e in entries),review=sum(e['state']=='REVIEW' for e in entries),recipe_sha256=digest(encoded(RECIPE)))

def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
 f=sub.add_parser('freeze');f.add_argument('--output',type=Path,required=True);f.add_argument('--trial-id',required=True);f.add_argument('--catalog',type=Path)
 r=sub.add_parser('run');r.add_argument('--plan',type=Path,required=True);r.add_argument('--output',type=Path,required=True);r.add_argument('--workers',type=int,default=4)
 a=p.parse_args()
 if a.command=='freeze':print(json.dumps(freeze(a.output,a.trial_id,a.catalog),indent=2))
 else:
  outcome,status=run_plan(R,a.plan,a.output,workers=a.workers);print(json.dumps(status,indent=2));raise SystemExit(1 if status['states'].get('ERROR') else 0)
if __name__=='__main__':main()
