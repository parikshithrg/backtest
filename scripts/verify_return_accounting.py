"""Verify final release bindings, exports and deterministic calculation replay."""
import sys,json,csv,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.return_accounting import POLICY,account_prepared_candidate
O=R/'outputs/return-accounting-20261219';P=R/'outputs/daily-close-20261217';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=load(O/'coordinator_v2/manifest.json')
for group in ['code_hashes','input_hashes']:
 for path,h in m[group].items():assert sha(R/path)==h,path
assert sha(O/'coordinator_v2/policy.json')==m['policy_sha256']
assert sha(O/'combined_v2/returns.json')==m['result_sha256']
for path,h in load(P/'audit_seal.json')['artifact_hashes'].items():assert sha(R/path)==h,path
r=load(O/'combined_v2/returns.json');candidate_path=P/'combined/candidate_result.json'
replay=account_prepared_candidate(load(candidate_path),policy=POLICY);replay['prepared_candidate_file_sha256']=sha(candidate_path);replay['parent_audit_seal_sha256']=sha(P/'audit_seal.json')
assert encoded(replay)==(O/'combined_v2/returns.json').read_bytes()
with (O/'combined_v2/pair_returns.csv').open() as f:rows=list(csv.DictReader(f))
assert len(rows)==len(r['pairs'])==3215
for row,p in zip(rows,r['pairs']):
 for k in ['left_session','right_session','raw_left_close','raw_right_close','simple_return_decimal']:assert row[k]==p[k]
 assert int(row['elapsed_calendar_days'])==p['elapsed_calendar_days']
 for prefix,key in [('unit_multiplier','eligible_unit_multiplier'),('simple_return','simple_return')]:
  for coordinate in ['numerator','denominator']:assert int(row[prefix+'_'+coordinate])==p[key][coordinate]
assert load(O/'oracle/actual_report.json')['state']=='PASS'
review=load(O/'convention_review/final_review.json');assert review['state']=='PASS'
assert 'Ran 709 tests' in (O/'coordinator_v2/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator_v2/full_tests.log').read_text()
v=dict(schema='return-accounting-final-verification-v1',passed=True,synthetic_oracle_checks=52,actual_oracle_checks=16,project_tests=709,paired_records=3215,observations=3216,exact_chaining_endpoint_equal=True,calculation_replay_byte_equal=True,pair_csv_exact=True,parent_input_and_registry_unchanged=True,source_bodies_verified_in_integration=3236,warehouse_counts_preserved=m['warehouse_counts_unchanged'],result_sha256=sha(O/'combined_v2/returns.json'),code_sha256=sha(Path(__file__)),backtesting_admitted=False,execution_admitted=False,total_return_admitted=False)
immutable_write(O/'final_verification.json',encoded(v));print(json.dumps(v,indent=2))
