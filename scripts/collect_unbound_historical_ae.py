"""Preserve reviewed literal AE securities without fabricating successor identities."""
from pathlib import Path
import argparse,json,sys,hashlib,fcntl
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from backtests.public_collection import Warehouse
from backtests.data_store import atomic_json,encoded,digest,utc_now
from backtests.historical_ae_unbound import rows,validate_policy
from audit_cross_exchange_coverage import fingerprint

def collect(out,policy_path=None):
 if out.exists():raise ValueError('Use a fresh output directory')
 p=json.loads((policy_path or ROOT/'data/public_collection/identity_evidence/literal_ae_anchors_20261202.json').read_text());d=json.loads((ROOT/'data/public_collection/series_evidence/nse_ae_1998.json').read_text());validate_policy(p,d)
 archives=json.loads((ROOT/'outputs/historical-series-review-20261202/staged_source_archives.json').read_text());out.mkdir(parents=True)
 with (ROOT/'data/public_collection/collector.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);w=Warehouse(ROOT/'data/public_collection')
  try:
   baseline=fingerprint(w.db);baseline['max_rowid']=w.db.execute('select max(rowid) from observations').fetchone()[0];atomic_json(out/'baseline.json',baseline);parsed=[]
   for a in archives:
    b=Path(a['path']).read_bytes()
    if hashlib.sha256(b).hexdigest()!=a['sha256'] or not w.db.execute('select 1 from sources where sha=?',(a['sha256'],)).fetchone():raise ValueError('Archive hash/registration mismatch')
    parsed.extend((a['sha256'],*r) for r in rows(b,p,a['sessions']))
   if not parsed:raise ValueError('No selected raw records')
   body=encoded(p);cap=w.sources.capture('derived://literal-historical-ae-anchors/'+digest(body),body);inserted=0
   with w.db:
    for r in p['sources']:w.source(r['capture'],path=r['path'])
    w.source(cap,body=body)
    for sid in sorted({r[1] for r in parsed}):
     sample=next(r[4] for r in parsed if r[1]==sid)
     w.register(sid,name=sample['security_name_as_printed']+' — historical AE',symbol=sample['raw_symbol'],asset_class='historical_market_segment_security',frequency='daily',currency='INR',unit=sample['unit'],exchange='NSE',trading_series='AE',price_basis=sample['price_basis'],identity_status=sample['identity_status'],instrument_type_status='printed_security_label_only_not_common_equity_certified',identity_anchor_source_sha256=sample['identity_anchor_source_sha256'],definition_source_sha256=p['definition_source_sha256'],identity_bindings_sha256=cap['sha256'],scope_start=p['scope_start'],scope_end=p['scope_end'],scope_limit='Literal historic security label only; no successor, current-security, ISIN or common-equity-type certification.')
    for sha,sid,day,value,payload in parsed:
     payload.update(identity_bindings_sha256=cap['sha256'],instrument_type_status='printed_security_label_only_not_common_equity_certified');inserted+=w.add(sid,day,sha,value,**payload)
    counts={}
    for sid in {r[1] for r in parsed}:
     for sha,payload in w.db.execute('select sha,payload from observations where series_id=?',(sid,)):
      if json.loads(payload).get('identity_bindings_sha256')==cap['sha256']:counts[sha]=counts.get(sha,0)+1
    for a in archives:w.receipt(a['sha256'],'literal-historical-ae-v1-'+cap['sha256'],counts.get(a['sha256'],0))
   summary=w.summary();atomic_json(w.root/'coverage.json',summary);atomic_json(out/'coverage_after.json',summary);result=dict(status='COLLECTED_LITERAL_HISTORICAL_SEGMENT_ONLY',inserted=inserted,parsed_rows=len(parsed),series=len({r[1] for r in parsed}),archives_verified=len(archives),policy_capture=cap,finished_at_utc=utc_now());atomic_json(out/'collection_result.json',result);print(json.dumps({k:v for k,v in result.items() if k!='policy_capture'},indent=2))
  finally:w.db.close()
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--policy',type=Path);a=p.parse_args();collect(a.output.resolve(),a.policy.resolve() if a.policy else None)
