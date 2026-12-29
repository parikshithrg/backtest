"""Independently verify the fixed bounded annual join and unchanged price inputs."""
import sys,json,hashlib,sqlite3
from pathlib import Path
from datetime import date,timedelta
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
O=R/'outputs/continuity-claims-20261216';P=R/'outputs/economic-window-20261216';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pre=load(O/'coordinator/preservation_before.json')
for p,h in pre['inputs'].items():assert sha(Path(p))==h
c=sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
for t,n in pre['warehouse_counts'].items():assert c.execute('select count(*) from '+t).fetchone()[0]==n
c.close()
req=load(P/'combined/request.json');assert req==load(O/'coordinator_v2/inputs/request/request.json');assert sha(P/'combined/request.json')==pre['inputs'][str((P/'combined/request.json').resolve())]
r=load(O/'combined_v2/candidate_result.json');old=load(P/'combined/candidate_result.json');assert r['state']=='INPUTS_READY' and not r['missing_requirements'] and not r['blockers'];assert old['state']=='REVIEW'
assert r['endpoints']==old['endpoints'] and r['endpoints'][0]['raw_isin']==''
assert [(e['kind'],e['effective_on'],e['new_units_per_old_unit']) for e in r['implemented_unit_events']]==[(e['kind'],e['effective_on'],e['new_units_per_old_unit']) for e in old['implemented_unit_events']]
assert not r['noncash_unsupported_claims_ignored'] and not r['cash_distributions_included'] and not r['daily_path_certified'] and not r['economic_returns_computed'] and not r['total_return_admitted'] and not r['execution_admitted'] and not r['backtesting_admitted']
years=load(O/'validation_v2/year_packets.json');assert len(years)==14 and sorted(p['fiscal_year_end'] for p in years)==list(range(2007,2021))
kinds={'split','bonus','rights','demerger','merger','consolidation','capital_reduction','other_held_unit_or_claim_change'};assertions=0;cursor=date(2006,4,1);annual_hashes=set()
for p in sorted(years,key=lambda p:p['fiscal_year_end']):
 fy=p['fiscal_year_end'];assert p['coverage_from']==f'{fy-1}-04-01' and p['coverage_to']==f'{fy}-03-31';assert date.fromisoformat(p['coverage_from'])==cursor;cursor=date.fromisoformat(p['coverage_to'])+timedelta(days=1)
 assert p['series_id']=='NSE:RELIANCE' and p['security_class']=='ORDINARY_FULLY_PAID_EQUITY' and p['face_value_inr']=='10' and p['currency']=='INR'
 assert p['full_annual_report_verified'] and not p.get('unresolved_claims') and not p.get('unresolved_requirements')
 assert p['identity_review']['state']=='SOURCE_BOUNDED_RECONCILED' and set(p['category_reviews'])==kinds
 source_year={ref['source_sha256'] for ref in p['references']};assert len(source_year)==1;annual_hashes.update(source_year)
 for kind,review in p['category_reviews'].items():
  assert review['state']=='SOURCE_BOUNDED_RECONCILED' and review['review_method']=='PRIMARY_SECTIONS_AND_POSITIVE_EVENT_RECONCILIATION' and review['review_rationale'] and not review.get('unresolved_requirements');assert source_year&{ref['source_sha256'] for ref in review['references']};assertions+=1
assert cursor==date(2020,4,1) and len(annual_hashes)==14 and assertions==112
join=load(O/'validation_v2/join_result.json');assert join['state']=='SOURCE_BOUNDED_RECONCILED' and not join['identity_coverage_gaps'] and not join['held_claim_coverage_gaps'] and not join['missing_requirements'] and not join['blockers']
mandatory=[e for e in join['event_inventory'] if e['in_candidate_scope'] and e['assertion']['existing_holder_role']=='MANDATORY_EXISTING_HOLDER_UNIT_CHANGE'];assert len(mandatory)==2
assert all(e['assertion']['new_units_per_old_unit']=={'numerator':2,'denominator':1} for e in mandatory)
assert not [e for e in join['event_inventory'] if e['in_candidate_scope'] and e['assertion']['existing_holder_role']=='MANDATORY_EXISTING_HOLDER_CLAIM_CHANGE']
assert load(O/'validation_v2/validation.json')['replay_identical']
proof=load(O/'combined_v2/source_proof.json');metadata=0;types={'pdf':0,'zip':0,'other':0}
for h,p in proof.items():
 body=Path(p['native_path']).read_bytes();assert digest(body)==h and len(body)==p['bytes'];types['pdf' if body.startswith(b'%PDF-') else 'zip' if body.startswith(b'PK') else 'other']+=1
 cap=p.get('capture') or p.get('capture_metadata') or p.get('original_capture_metadata');assert cap['sha256']==h and cap['bytes']==len(body) and cap.get('status',cap.get('status_code'))==200 and cap['url'];metadata+=1
 if 'capture_id' in cap:assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
 if 'success' in cap:assert cap['success'] is True
assert annual_hashes<=set(proof)
known=load(R/'data/reference/known_market_data_issues.json');assert known['issues'][0]['status']=='unresolved' and known['issues'][0]['fields']==['low'];assert r['retained_nonblocking_conflicts'][0]['fields']==['low']
manifest=load(O/'coordinator_v2/manifest.json')
for p,h in manifest['code_hashes'].items():assert sha(R/p)==h
assert manifest['candidate_result_sha256']==digest(encoded(r));assert 'Ran 636 tests' in (O/'tests_final_v2.log').read_text()
result=dict(passed=True,candidate_state=r['state'],fixed_request_and_endpoints_preserved=True,fiscal_years_reviewed=14,source_bound_category_assertions=112,annual_report_hashes=14,source_bodies_and_metadata_verified=len(proof),source_types=types,implemented_bonus_events=2,known_low_conflict_and_blank_isin_preserved=True,source_bounded_not_absolute_event_absence=True,provisional_and_raw_packets_preserved=True,prior_inputs_and_ledgers_unchanged=True,warehouse_counts_unchanged=pre['warehouse_counts'],prices_modified=0,economic_returns_computed=False,backtesting_admitted=False)
immutable_write(O/'independent_verification_v2.json',encoded(result));seal=dict(schema='annual-join-endpoint-audit-seal-v1',candidate_sha256=sha(O/'combined_v2/candidate_result.json'),verification_sha256=digest(encoded(result)),join_id=join['join_id'],manifest_sha256=sha(O/'coordinator_v2/manifest.json'),verifier_sha256=sha(Path(__file__)),input_profile_only=True,backtesting_admitted=False);seal['seal_id']=digest(encoded(seal));immutable_write(O/'combined_v2/audit_seal.json',encoded(seal));print(json.dumps(result,indent=2))
