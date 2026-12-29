"""Verify scoped endpoint evidence, provenance and preservation without returns."""
import sys,json,hashlib,sqlite3
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
O=R/'outputs/economic-window-20261216';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pre=load(O/'coordinator/preservation_before.json')
for path,h in pre['input_hashes'].items():assert sha(Path(path))==h
c=sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
for table,n in pre['warehouse_counts'].items():assert c.execute('select count(*) from '+table).fetchone()[0]==n
c.close()
r=load(O/'combined/candidate_result.json');q=load(O/'continuity/endpoints.json');independent=load(O/'coordinator/independent_endpoint_quotes.json')
assert r['state']=='REVIEW' and not r['blockers'] and len(r['missing_requirements'])==2
assert r['missing_requirements']==['BOUNDED_PRIMARY_ECONOMIC_IDENTITY','BOUNDED_PRIMARY_HELD_UNIT_AND_CLAIM_ACTION_COVERAGE']
for e,a,b in zip(r['endpoints'],q,independent):
 assert e['session']==a['session']==b['session'] and e['close']==a['close']==b['close'] and e['source_sha256']==a['source_sha256']==b['source_sha256']
assert r['endpoints'][0]['raw_isin']=='' and len(r['implemented_unit_events'])==2
assert [(e['effective_on'],e['new_units_per_old_unit']) for e in r['implemented_unit_events']]==[('2009-11-26',{'numerator':2,'denominator':1}),('2017-09-07',{'numerator':2,'denominator':1})]
assert not r['economic_returns_computed'] and not r['backtesting_admitted'] and not r['total_return_admitted'] and not r['execution_admitted'] and not r['prices_modified']
assert not r['cash_distributions_included'] and not r['noncash_unsupported_claims_ignored'] and not r['daily_path_certified'] and not r['exhaustive_session_calendar_certified']
conflicts=load(R/'data/reference/known_market_data_issues.json')['issues'];assert conflicts[0]['fields']==['low'] and conflicts[0]['status']=='unresolved';assert r['retained_nonblocking_conflicts'][0]['fields']==['low']
rawidentity=load(O/'continuity/identity.json');normalized=load(O/'combined/normalized_identity.json');assert rawidentity['historical_economic_identity_supported'] and not normalized['historical_economic_identity_supported'] and normalized['state']=='REVIEW'
proof=load(O/'combined/source_proof.json');caps=legacy=0;types={'pdf':0,'zip':0,'other':0}
for h,p in proof.items():
 body=Path(p['native_path']).read_bytes();assert digest(body)==h and len(body)==p['bytes'];types['pdf' if body.startswith(b'%PDF-') else 'zip' if body.startswith(b'PK') else 'other']+=1
 cap=p.get('capture')
 if cap:
  assert cap['sha256']==h and cap['bytes']==len(body) and cap['status']==200 and cap['url'];assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id'];caps+=1
 old=p.get('capture_metadata') or p.get('original_capture_metadata')
 if old:assert old['sha256']==h and old['bytes']==len(body) and old['status_code']==200 and old['success'] and old['url'];legacy+=1
 assert cap or old
manifest=load(O/'coordinator/manifest.json')
for name,h in manifest['code_hashes'].items():assert sha(R/name)==h
assert manifest['result_sha256']==digest(encoded(r)) and manifest['source_proof_sha256']==digest(encoded(proof))
assert 'Ran 604 tests' in (O/'tests_final.log').read_text()
validation=dict(passed=True,candidate_remains_review=True,strict_missing_requirements=2,verified_native_endpoint_closes=2,implemented_bonus_rules=2,source_bodies_and_attribution_verified=len(proof),capture_id_records_verified=caps,legacy_metadata_records_verified=legacy,source_types=types,first_blank_native_isin_preserved=True,known_low_conflict_preserved=True,original_inputs_and_ledgers_unchanged=True,warehouse_counts_unchanged=pre['warehouse_counts'],strategy_runs=0,economic_returns_computed=False,backtesting_admitted=False)
(O/'independent_verification.json').write_text(json.dumps(validation,indent=2)+'\n')
seal=dict(schema='strict-endpoint-audit-seal-v1',registry_manifest_sha256=sha(O/'coordinator/manifest.json'),candidate_result_sha256=sha(O/'combined/candidate_result.json'),verification_sha256=digest(encoded(validation)),verifier_sha256=sha(Path(__file__)),legacy_original_capture_alias_checked=True,candidate_state='REVIEW',backtesting_admitted=False);seal['seal_id']=digest(encoded(seal));immutable_write(O/'combined/audit_seal.json',encoded(seal));print(json.dumps(validation,indent=2))
