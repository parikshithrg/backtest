"""Offline bounded collection of frozen BSE literal-marker variants and native evidence."""
import argparse,json,sys,fcntl
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from backtests.data_store import digest,encoded,immutable_write,atomic_json
from backtests.public_collection import Warehouse
from backtests.bse_marker_quotes import marker_rows
from audit_cross_exchange_coverage import fingerprint
BATCH=ROOT/'outputs/parallel-collection-b2-20261203'

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if (a.output/'result.json').exists():raise ValueError('Use a fresh output directory')
 planpath=BATCH/'markers/collection_plan.json';planbody=planpath.read_bytes();plan=json.loads(planbody);rows=[]
 if plan['stock_start']!='2000-01-01' or plan['ordinary_gap_fill'] is not False or plan['historical_marker_semantics_certified'] is not False:raise ValueError('Unsupported collection assumptions')
 for s in plan['sources']:
  body=Path(s['source_path']).read_bytes()
  if digest(body)!=s['source_sha256']:raise ValueError('Native source changed')
  got=marker_rows(body,s['bse_code'],s['sessions'],plan['definition_sha256'])
  if len(got)!=s['parsed_marker_rows'] or len(got)!=2*len(s['sessions']):raise ValueError('Variant manifest changed')
  for sid,d,value,payload in got:
   payload['bse_code_basis']='historical_CSV_request_parameter_not_native_row_security_identifier'
   rows.append((s['source_sha256'],sid,d,value,payload))
 if len(rows)!=4792 or len({(s,d,sha) for sha,s,d,v,p in rows})!=4792:raise ValueError('Expected bounded batch changed')
 # Bind every proposed row to the separately generated raw-cell manifest before any write.
 expected=json.loads((BATCH/'markers/raw_quote_variants.json').read_text())
 expected={(x['source_sha256'],x['series_id'].split(':')[1],x['session'],x['raw_marker']):x for x in expected}
 for sha,sid,d,v,payload in rows:
  e=expected[(sha,payload['bse_code'],d,payload['raw_marker'])]
  if payload['raw_row_cells']!=e['raw_row_cells'] or payload['source_csv_line']!=e['source_csv_line_one_based_including_header']:raise ValueError('Independent raw-cell manifest differs')
 native=[];sidecars=[]
 for folder in ['gvt','elecon_timken']:
  summary=json.loads((BATCH/folder/'summary.json').read_text());sidecars.append((folder,summary))
  for s in summary['sources']:native.append(dict(capture=s['capture'],path=s.get('native_path',s['path']),role=folder+'_'+s.get('role','evidence')))
 for s in json.loads((BATCH/'hindzinc/captures.json').read_text()):
  if s.get('valid_pdf'):native.append(dict(capture=s['capture'],path=s['native_path'],role='hindzinc_'+s['name']))
 for s in native:
  b=Path(s['path']).read_bytes();cap=s['capture']
  if digest(b)!=cap['sha256'] or len(b)!=cap['bytes'] or cap['status']!=200:raise ValueError('Native evidence integrity failure')
 with (ROOT/'data/public_collection/collector.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);w=Warehouse(ROOT/'data/public_collection')
  try:
   base=fingerprint(w.db);base.update(max_rowid=w.db.execute('select max(rowid) from observations').fetchone()[0],sources=w.db.execute('select count(*) from sources').fetchone()[0]);immutable_write(a.output/'baseline.json',encoded(base))
   touched={x[1] for x in rows};before={sid:json.loads(m) for sid,m in w.db.execute('select id,metadata from series') if sid in touched};immutable_write(a.output/'prior_series_metadata.json',encoded(before));immutable_write(a.output/'native_source_manifest.json',encoded(native))
   definition=w.db.execute('select path from sources where sha=?',(plan['definition_sha256'],)).fetchone()
   if not definition or digest(Path(definition[0]).read_bytes())!=plan['definition_sha256']:raise ValueError('Publisher legend absent or changed')
   policy=dict(schema='literal-marker-bounded-batch-v2',collection_plan_sha256=digest(planbody),source_request_codes_not_historical_identity=True,stock_start='2000-01-01',ordinary_gap_fill=False,historical_marker_semantics_certified=False,definition_sha256=plan['definition_sha256']);policybody=encoded(policy);cap=w.sources.capture('derived://literal-marker-bounded-batch/'+digest(policybody),policybody)
   inserted=0;registered=set()
   with w.db:
    for s in native:w.source(s['capture'],path=s['path'])
    w.source(cap,body=policybody)
    for sha,sid,day,value,payload in rows:
     if not w.db.execute('select 1 from sources where sha=?',(sha,)).fetchone():raise ValueError('Unregistered native annual source')
     payload['definition_policy_sha256']=cap['sha256']
     if sid not in registered:
      w.register(sid,name='BSE request '+payload['bse_code']+' literal '+('@' if payload['raw_marker'] else 'unmarked')+' row',symbol=payload['bse_code'],asset_class='equity_alternate_market_segment',frequency='daily',currency='INR',unit=payload['unit'],exchange='BSE',bse_code=payload['bse_code'],provider='BSE official historical CSV; raw marker retained',price_basis=payload['price_basis'],identity_status=payload['identity_status'],raw_marker=payload['raw_marker'],bse_code_basis=payload['bse_code_basis'],scope_limit='Separate literal row groups. Request code is not a native historical ISIN/security identifier. Blank form unknown; current publisher legend not certified for historical publication; no ordinary stock gap fill or price splice.')
      registered.add(sid)
     inserted+=w.add(sid,day,sha,value,**payload)
    counts={sha:n for sha,n in w.db.execute("select sha,count(*) from observations where series_id like 'BSE_MARKER:%' and json_extract(payload,'$.definition_policy_sha256')=? group by sha",(cap['sha256'],))}
    for s in plan['sources']:w.receipt(s['source_sha256'],'literal-marker-batch-v2-'+cap['sha256'],counts.get(s['source_sha256'],0))
   for folder,summary in sidecars:immutable_write(w.root/'identity_evidence'/('parallel_b2_'+folder+'_20261203.json'),encoded(summary))
   coverage=w.summary();atomic_json(w.root/'coverage.json',coverage)
   result=dict(schema='parallel-marker-batch-result-v1',parsed_rows=len(rows),inserted_source_versions=inserted,source_files=len(plan['sources']),request_codes=len({s['bse_code'] for s in plan['sources']}),touched_marker_series=len(touched),registered_sources=coverage['source_count'],distinct_observations=coverage['total_observations'],prior_quote_fingerprint=base['sha256'],policy_capture=cap,ordinary_gap_fills=0,unmarked_equals_demat=False)
   immutable_write(a.output/'result.json',encoded(result));print(json.dumps({k:v for k,v in result.items() if k!='policy_capture'},indent=2))
  finally:w.db.close()
if __name__=='__main__':main()
