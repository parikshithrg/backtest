#!/usr/bin/env python3
"""Canonical NSE-only source reconciliation and pre-outcome experiment freeze."""
from pathlib import Path
from datetime import datetime
from decimal import Decimal as D
from collections import defaultdict,Counter
import json,csv,hashlib,gzip
ROOT=Path(__file__).resolve().parents[1];SRC=ROOT/'data/sector_index_sma200_v1';OUT=ROOT/'outputs/sector-index-sma200-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def normalize(n):
 n=' '.join(n.upper().split()).replace('S&P CNX ','NIFTY ').replace('CNX ','NIFTY ')
 return {'NIFTY FINANCE':'NIFTY FINANCIAL SERVICES','NIFTY FIN SERVICE':'NIFTY FINANCIAL SERVICES','NIFTY CONSR DURBL':'NIFTY CONSUMER DURABLES','NIFTY HEALTHCARE':'NIFTY HEALTHCARE INDEX','NIFTY OIL AND GAS':'NIFTY OIL & GAS'}.get(n,n)
def main():
 original=json.loads((SRC/'history_manifest.json').read_text());supp=json.loads((SRC/'supplemental_history_manifest.json').read_text());mapping=json.loads((SRC/'industry_sector_mapping.json').read_text())['mapping'];names=set(mapping.values());cells=defaultdict(lambda:defaultdict(list));pins={};bad=[];catalog=Counter();sources=[]
 parents=[r for r in original['results'] if r['status']=='UNAVAILABLE'];replacements=supp['results'];assert all(r['status']=='SAVED' for r in replacements),'Unresolved capped ranges must remain blocked; do not run until inputs reviewed'
 for r in [r for r in original['results'] if r['status']=='SAVED']+replacements:
  p=ROOT/r['path'];assert sha(p)==r['sha256'];pins[str(p)]=sha(p);sources.append(r);data=json.loads(p.read_text())['data']
  for x in data:
   name=normalize(x['EOD_INDEX_NAME']);assert name==r['index'],('Unexpected index',r['index'],name)
   day=datetime.strptime(x['EOD_TIMESTAMP'],'%d-%b-%Y').date().isoformat();assert r['start']<=day<=r['end'],('Outside queried range',day,r['start'],r['end'])
   value=D(str(x['EOD_CLOSE_INDEX_VAL']).replace(',',''));assert value.is_finite() and value>0
   cells[name][day].append((str(value),r['path'],x['EOD_INDEX_NAME']));catalog[x['EOD_INDEX_NAME']]+=1
 # Same-authority daily close archive adds recent new indices and is reconciled, never silently preferred.
 daily=json.loads((SRC/'collection_manifest.json').read_text())
 for r in daily['files']:
  if not r.get('path'):continue
  p=ROOT/r['path'];assert sha(p)==r['sha256'];pins[str(p)]=sha(p)
  for x in csv.DictReader(p.open()):
   name=normalize(x['Index Name'])
   if name not in names:continue
   day=datetime.strptime(x['Index Date'],'%d-%m-%Y').date().isoformat();value=D(x['Closing Index Value'].replace(',',''));assert value.is_finite() and value>0;cells[name][day].append((str(value),r['path'],x['Index Name']))
 series={};coverage=[];conflicts=[]
 for name in sorted(names):
  rs=[]
  for day,values in sorted(cells[name].items()):
   distinct=sorted(set(D(v[0]) for v in values));r=dict(session=day,close=str(distinct[0]),conflicted=len(distinct)>1,versions=[str(v) for v in distinct],sources=sorted(set(v[1] for v in values)),raw_index_names=sorted(set(v[2] for v in values)));rs.append(r)
   if r['conflicted']:conflicts.append(dict(index=name,**r))
  series[name]=rs;coverage.append(dict(index=name,dates=len(rs),first=rs[0]['session'] if rs else None,last=rs[-1]['session'] if rs else None,conflicts=sum(r['conflicted'] for r in rs),has_200=len(rs)>=200,largest_calendar_gap=max(((datetime.fromisoformat(b['session'])-datetime.fromisoformat(a['session'])).days for a,b in zip(rs,rs[1:])),default=0)))
 # Preserve the discarded provider overlap as an explicit review artifact, not calculation input.
 local=json.loads((SRC/'local_sector_candle_snapshot.json').read_text());differences=[]
 for r in local['rows']:
  name=normalize(r['instrument_id'].removeprefix('index:'))
  if name not in series:continue
  candidates=cells[name].get(r['session_date'],[])
  if candidates and any(D(v[0])!=D(str(r['close'])) for v in candidates):differences.append(dict(index=name,session=r['session_date'],discarded_local_close=str(r['close']),canonical_nse_versions=sorted(set(v[0] for v in candidates))))
 (OUT/'discarded_provider_disagreements.json').write_text(json.dumps(differences,indent=2)+'\n');(OUT/'sector_source_conflicts.json').write_text(json.dumps(conflicts,indent=2)+'\n');(OUT/'sector_coverage.json').write_text(json.dumps(coverage,indent=2)+'\n')
 inputs=dict(scope='CANONICAL_NSE_CLOSES_ONLY',mapping=mapping,series=series,flags=['CURRENT_INDUSTRY_EXPOSURE_MAPPING_NOT_HISTORICAL_MEMBERSHIP','OBSERVED_PRICE_INDEX_CALENDAR_NOT_CERTIFIED_COMPLETE','INDEX_BACKCAST_NOT_POINT_IN_TIME_PUBLICATION_CERTIFIED','CONFLICTED_WINDOWS_BLOCK_ENTRY_NO_SOURCE_SUBSTITUTION'],coverage=coverage);(OUT/'sector_inputs.json').write_text(json.dumps(inputs,separators=(',',':'))+'\n')
 prior=ROOT/'outputs/delivery-year-regimes-v1';pins.update(json.loads((prior/'analysis_plan.json').read_text())['pins'])
 for p in prior.iterdir():
  if p.is_file():pins[str(p)]=sha(p)
 manifest=json.loads((ROOT/'outputs/delivery-leadership-cost-corrected-v1/manifest.json').read_text());pins.update(manifest['pins'])
 for p in [SRC/'history_manifest.json',SRC/'supplemental_history_manifest.json',SRC/'collection_manifest.json',SRC/'industry_sector_mapping.json',ROOT/'config/research/sector_index_sma200_v1.json',ROOT/'outputs/universe-readiness-20261215/snapshot/stocks.json',ROOT/manifest['profile'],ROOT/'scripts/build_sector_index_inputs.py',ROOT/'scripts/collect_nse_sector_history.py',ROOT/'src/backtests/verified_cost_study.py',ROOT/'src/backtests/verified_fee_kernel.py',ROOT/'src/backtests/zerodha_delivery_costs.py',ROOT/'src/backtests/product_independent.py',ROOT/'src/backtests/delivery_leadership_study.py']:
  pins[str(p)]=sha(p)
 # Resolve all preservation keys to absolute paths once.
 pins={str((ROOT/p).resolve()):h for p,h in pins.items()}
 for p,h in pins.items():assert sha(Path(p))==h,p
 (OUT/'preservation_pins.json').write_text(json.dumps(pins,indent=2)+'\n');summary=dict(indices=len(series),dates=sum(len(r) for r in series.values()),indices_ge200=sum(c['has_200'] for c in coverage),NSE_internal_conflicts=len(conflicts),discarded_provider_disagreement_rows=len(differences),replaced_capped_parent_requests=len(parents),supplemental_requests=len(replacements),preservation_pins=len(pins),canonical_source='NSE_ONLY_NO_KITE_STITCH',strategy_outcomes_not_run=True);(OUT/'input_freeze.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary));print(json.dumps(coverage))
if __name__=='__main__':main()
