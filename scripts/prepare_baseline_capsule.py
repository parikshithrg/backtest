"""Freeze actual baseline inputs without evaluating a single strategy signal."""
import sys,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.baseline_admission import CONTRACT,REQUIRED_CODE,digest
O=R/'outputs/baseline-admission-20261220';I=R/'outputs/execution-integration-20261220';E=R/'outputs/execution-handoff-20261219';D=R/'outputs/daily-close-20261217';C=R/'outputs/causal-inputs-20261219';H=R/'outputs/historical-execution-20261220';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 for path,h in load(I/'audit_seal.json')['artifact_hashes'].items():assert sha(R/path)==h,path
 source=load(O/'source_audit/report.json');assert source['state']=='PASS'
 assert 'Ran 790 tests' in (O/'coordinator/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
 roles=dict(native=E/'source_audit/native_execution_rows.json',candidate=D/'combined/candidate_result.json',causal=C/'combined/inputs.json',terms=H/'combined/reference_terms.json',source_audit=O/'source_audit/report.json')
 for sid in ['LIGHT','CENTRAL','HEAVY']:roles['scenario_'+sid]=I/'combined'/sid.lower()/'inputs.json'
 capsule=dict(schema='baseline-capsule-v1',contract=CONTRACT,dataset_origin='conditional_actual_history',files={role:dict(path=str(p.relative_to(R)),sha256=sha(p)) for role,p in roles.items()},code_hashes={path:sha(R/path) for path in sorted(REQUIRED_CODE)})
 immutable_write(O/'combined/contract.json',encoded(CONTRACT));immutable_write(O/'combined/capsule.json',encoded(capsule))
 n=len(load(roles['native'])['rows']);assert n==3216
 readiness=dict(schema='baseline-capsule-preparation-v1',state='FROZEN_INPUTS_PENDING_FINAL_GUARD_AUDIT',user_confirmed_defaults=True,contract_sha256=digest(CONTRACT),capsule_sha256=sha(O/'combined/capsule.json'),observations=n,true_cross_warmup=51,potential_decision_dates=n-51,scenario_ids=['LIGHT','CENTRAL','HEAVY'],source_chain_integrity='PASS',strict_historical_state='REVIEW',actual_sma_signals_computed=0,actual_orders_generated=0,actual_fills_computed=0,live_orders_admitted=False)
 immutable_write(O/'combined/preparation.json',encoded(readiness))
 for p in [Path(__file__),R/'src/backtests/baseline_admission.py',R/'src/backtests/conditional_baseline.py',R/'tests/test_baseline_admission.py',R/'tests/baseline_admission_fixture.py']:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 trial=dict(schema='research-trial-preregistration-v1',trial_id='RELIANCE_SMA20_50_FIXED_FIRST_V1',state='PREREGISTERED_NOT_RUN',contract_sha256=digest(CONTRACT),capsule_sha256=sha(O/'combined/capsule.json'),parameters=CONTRACT,actual_strategy_runs=0,parameter_search_performed=False,all_scenarios_mandatory=True)
 immutable_write(O/'combined/trial_preregistration.json',encoded(trial));print(json.dumps(readiness,indent=2))
if __name__=='__main__':main()
