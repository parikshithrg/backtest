"""Collect reviewed pre-restructuring NSE securities from frozen verified archives."""
from pathlib import Path
import argparse,sys,json,hashlib,fcntl
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from backtests.public_collection import Warehouse
from backtests.legacy_securities import rows,validate_policy
from backtests.data_store import atomic_json,encoded,digest,utc_now
from audit_cross_exchange_coverage import fingerprint

def collect(plan,out):
 if (out/'collection_result.json').exists():raise ValueError('Frozen result exists; use a new output folder')
 policy=json.loads((ROOT/'data/public_collection/identity_evidence/legacy_lt_geshipping_boundaries_20261202.json').read_text());validate_policy(policy);archives=json.loads((plan/'staged_archives.json').read_text());out.mkdir(parents=True,exist_ok=True)
 with (ROOT/'data/public_collection/collector.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);w=Warehouse(ROOT/'data/public_collection')
  try:
   baseline=json.loads((out/'baseline.json').read_text()) if (out/'baseline.json').exists() else fingerprint(w.db)
   if baseline['source_versions']!=w.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0]:raise ValueError('Stale baseline')
   baseline['max_rowid']=w.db.execute('SELECT MAX(rowid) FROM observations').fetchone()[0];atomic_json(out/'baseline_details.json',baseline);atomic_json(out/'coverage_before.json',w.summary())
   for profile in policy['profiles'].values():
    sid=profile['related_current_series'];m=json.loads(w.db.execute('SELECT metadata FROM series WHERE id=?',(sid,)).fetchone()[0]);first=w.db.execute('SELECT MIN(session) FROM observations WHERE series_id=?',(sid,)).fetchone()[0]
    if m['isin']!=profile['new_listing_isin'] or first!=profile['new_listing_date']:raise ValueError('Current security disagrees with verified listing boundary')
   parsed=[];reports=[]
   for a in archives:
    body=Path(a['path']).read_bytes()
    if hashlib.sha256(body).hexdigest()!=a['sha256'] or not w.db.execute('SELECT 1 FROM sources WHERE sha=?',(a['sha256'],)).fetchone():raise ValueError('Archive checksum/registration mismatch')
    records=list(rows(body,policy,a['sessions']));parsed.extend((a['sha256'],*r) for r in records);reports.append(dict(source_sha256=a['sha256'],sessions=a['sessions'],selected_rows=len(records)))
   if not parsed:raise ValueError('No reviewed legacy quotes')
   rawpolicy=encoded(policy);cap=w.sources.capture('derived://legacy-nse-security-boundaries/'+digest(rawpolicy),rawpolicy);count=0;inserted_by_source=Counter()
   with w.db:
    for s in policy['sources']:w.source(s['capture'],path=s['path'])
    w.source(cap,body=rawpolicy)
    for sid in sorted({r[1] for r in parsed}):
     sample=next(p for sha,s,d,v,p in parsed if s==sid);profile=policy['profiles'][sample['raw_symbol']]
     w.register(sid,name=profile['issuer']+' — legacy '+sample['raw_symbol']+' '+sample['trading_series'],symbol=sample['raw_symbol'],asset_class='equity_historical_security',frequency='daily',currency='INR',unit=sample['unit'],exchange='NSE',trading_series=sample['trading_series'],
         related_nse_series=profile['related_current_series'],relationship_type=sample['relationship_type'],provider='NSE official bhavcopy',price_basis=sample['price_basis'],identity_status=sample['identity_status'],legacy_policy_sha256=cap['sha256'],
         last_old_eq_date=profile['last_old_eq_date'],related_new_listing_date=profile['new_listing_date'],related_new_listing_isin=profile['new_listing_isin'],
         scope_limit='Standalone pre-scheme quoted security. No adjustment, entitlement conversion or price splice. Pre-anchor historical identity and old ISIN continuity remain unverified.')
    for sha,sid,day,value,payload in parsed:
     payload['legacy_policy_sha256']=cap['sha256'];added=w.add(sid,day,sha,value,**payload);count+=added;inserted_by_source[sha]+=added
    for a in archives:w.receipt(a['sha256'],'legacy-nse-securities-v1-'+cap['sha256'],inserted_by_source[a['sha256']])
   coverage=w.summary();atomic_json(w.root/'coverage.json',coverage);atomic_json(out/'coverage_after.json',coverage)
   result=dict(status='COMPLETED_STANDALONE_LEGACY_COLLECTION',inserted_source_versions=count,parsed_rows=len(parsed),series=len({r[1] for r in parsed}),archives_verified=len(archives),archive_results=reports,policy_capture=cap,first=min(r[2] for r in parsed),last=max(r[2] for r in parsed),finished_at_utc=utc_now());atomic_json(out/'collection_result.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ('archive_results','policy_capture')},indent=2))
  finally:w.db.close()
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();collect(a.plan.resolve(),a.output.resolve())
