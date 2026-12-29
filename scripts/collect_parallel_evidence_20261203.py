"""Register parallel public evidence and collect four isolated raw-marker quote variants."""
import argparse,json,sys,fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from backtests.data_store import DatasetStore,encoded,digest,immutable_write,atomic_json
from backtests.public_collection import Warehouse
from backtests.bse_marker_quotes import marker_rows
from audit_cross_exchange_coverage import fingerprint
BATCH=ROOT/'outputs/parallel-collection-20261203'

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if (a.output/'result.json').exists():raise ValueError('Result frozen: use a fresh output directory')
 force=json.loads((BATCH/'force/summary.json').read_text());calendar=json.loads((BATCH/'calendar/source_manifest.json').read_text());conflicts=json.loads((BATCH/'conflicts/findings.json').read_text());neuland=json.loads((BATCH/'neuland/evidence.json').read_text())
 sources=[]
 for x in force['sources']:sources.append(dict(capture=x['capture'],path=x['native_path'],role='force_'+x['name']))
 for x in calendar['sources']:sources.append(dict(capture=x['capture'],path=x['path'],role='calendar_context_not_authority'))
 for x in conflicts['sources']:sources.append(dict(capture=x['capture'],path=x['path'],role='conflicts_'+x['role']))
 for x in json.loads((BATCH/'neuland/captures.json').read_text()):
  if 'capture' in x:sources.append(dict(capture=x['capture'],path=x['path'],role='neuland_'+x['name']))
 for s in sources:
  body=Path(s['path']).read_bytes();cap=s['capture']
  if digest(body)!=cap['sha256'] or len(body)!=cap['bytes'] or cap['status']!=200:raise ValueError('Invalid source bytes/capture')
 definition=conflicts['official_marker_definition'];defsha=definition['source_sha256'];js=next(Path(s['path']).read_bytes() for s in sources if s['capture']['sha256']==defsha)
 if b'@ Shares traded in Physical form' not in js or b'dematflagExist' not in js:raise ValueError('Publisher marker evidence missing')
 policy=dict(schema='literal-bse-marker-collection-v1',working_start='2000-01-01',definition=definition,cases=[dict(code=c['bse_code'],day=c['session']) for c in conflicts['cases']],no_ordinary_quote_selection=True,historical_marker_semantics_certified=False)
 policybody=encoded(policy);parsed=[]
 variants=json.loads((BATCH/'conflicts/raw_quote_variants.json').read_text())
 for code,day in [(c['bse_code'],c['session']) for c in conflicts['cases']]:
  case=[x for x in variants if x['bse_code']==code];sha=case[0]['source_sha256'];body=Path(case[0]['source_path']).read_bytes()
  if digest(body)!=sha:raise ValueError('Native annual CSV changed')
  got=marker_rows(body,code,[day],defsha)
  if len(got)!=2 or {x[3]['raw_marker'] for x in got}!={'','@'}:raise ValueError('Expected one raw @ and one unmarked row')
  for sid,d,v,payload in got:
   expected=next(x for x in case if x['raw_marker']==payload['raw_marker'])
   if payload['raw_row_cells']!=expected['raw_row_cells'] or payload['source_csv_line']!=expected['source_csv_line_one_based_including_header']:raise ValueError('Independent raw-row manifest differs')
   parsed.append((sha,sid,d,v,payload))
 with (ROOT/'data/public_collection/collector.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);w=Warehouse(ROOT/'data/public_collection')
  try:
   baseline=fingerprint(w.db);baseline['max_rowid']=w.db.execute('select max(rowid) from observations').fetchone()[0];baseline['source_count']=w.db.execute('select count(*) from sources').fetchone()[0];immutable_write(a.output/'baseline.json',encoded(baseline));immutable_write(a.output/'source_manifest.json',encoded(sources))
   cap=w.sources.capture('derived://literal-bse-marker-collection/'+digest(policybody),policybody)
   inserted=0
   with w.db:
    for s in sources:w.source(s['capture'],path=s['path'])
    w.source(cap,body=policybody)
    for sha,sid,day,value,payload in parsed:
     payload['definition_policy_sha256']=cap['sha256']
     if not w.db.execute('select 1 from sources where sha=?',(sha,)).fetchone():raise ValueError('Unregistered annual price source')
     w.register(sid,name='BSE '+payload['bse_code']+' literal '+('@' if payload['raw_marker'] else 'unmarked')+' historical row',symbol=payload['bse_code'],asset_class='equity_alternate_market_segment',frequency='daily',currency='INR',unit=payload['unit'],exchange='BSE',bse_code=payload['bse_code'],provider='BSE official historical CSV; raw marker retained',price_basis=payload['price_basis'],identity_status=payload['identity_status'],raw_marker=payload['raw_marker'],scope_limit='Separate literal marker rows only. No blank=demat assumption, no certified historical ISIN, no ordinary BSE/NSE gap fill or price splice.')
     inserted+=w.add(sid,day,sha,value,**payload)
    for sha in {p[0] for p in parsed}:
     n=w.db.execute("select count(*) from observations where sha=? and series_id like 'BSE_MARKER:%'",(sha,)).fetchone()[0];w.receipt(sha,'literal-marker-v1-'+cap['sha256'],n)
   for name,data in [('parallel_force_identity_20261203.json',force),('parallel_neuland_identity_20261203.json',neuland),('parallel_bse_marker_20261203.json',conflicts)]:immutable_write(w.root/'identity_evidence'/name,encoded(data))
   coverage=w.summary();atomic_json(w.root/'coverage.json',coverage)
   result=dict(schema='parallel-collection-result-v1',inserted_source_versions=inserted,parsed_marker_rows=len(parsed),standalone_marker_series=4,ordinary_gaps_closed=0,nse_gap_fills=0,active_reference_absences=18945,active_stocks=113,source_count=coverage['source_count'],total_observations=coverage['total_observations'],definition_policy_capture=cap,prior=baseline)
   immutable_write(a.output/'result.json',encoded(result));print(json.dumps({k:v for k,v in result.items() if k not in ('definition_policy_capture','prior')},indent=2))
  finally:w.db.close()
if __name__=='__main__':main()
