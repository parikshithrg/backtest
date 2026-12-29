"""Freeze and run the explicitly authorized V2 baseline once; never overwrite artifacts."""
from pathlib import Path
import sys,json,hashlib
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.baseline_brackets_v2 import SPEC,BRANCHES,LOW_CASES,SCENARIOS,run_baseline_v2,serial
O=R/'outputs/baseline-brackets-20261220'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(serial(obj),f,indent=2);f.write('\n')
def rel(p):return str(p.relative_to(R))
def main():
 if (O/'results/result.json').exists() or (O/'trial_receipt.json').exists():raise SystemExit('Existing trial artifacts: refusing automatic rerun/overwrite')
 log=O/'coordinator/full_tests.log';assert 'Ran 806 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
 test=O/'coordinator/test_verification.json';put(test,dict(state='PASS',tests=806,log_path=rel(log),log_sha256=sha(log)))
 paths=[f'{s["id"]}_{b}_{l}' for s in SCENARIOS for b in BRANCHES for l in LOW_CASES]
 prereg=O/'trial_preregistration.json'
 put(prereg,dict(state='PREREGISTERED_NOT_RUN',registered_at_utc=datetime.now(timezone.utc).isoformat(),trial_id=SPEC['trial_id'],spec=SPEC,actual_runs_before_registration=0,actual_signals_before_registration=0,frozen_paths=paths,primary_path=SPEC['primary_path'],prior_v1_trial='NOT_RUN',implementation_sha256=sha(R/'src/backtests/baseline_brackets_v2.py'),runner_sha256=sha(Path(__file__))))
 roles=dict(source_v1_release='outputs/baseline-admission-20261220/admission_release.json',native_ohlc='outputs/execution-handoff-20261219/source_audit/native_execution_rows.json',known_issue='data/reference/known_market_data_issues.json',policy='docs/BASELINE_BRACKETS_V2_POLICY_20261220.md',guard_report='outputs/baseline-brackets-20261220/final_review/report.json',oracle_report='outputs/baseline-brackets-20261220/final_oracle/checks.json',test_report=rel(test),preregistration=rel(prereg))
 pins={p:sha(R/p) for p in [*roles.values(),'src/backtests/baseline_brackets_v2.py',rel(Path(__file__))]}
 receipt=O/'trial_receipt.json';put(receipt,dict(state='CONDITIONALLY_ADMITTED_BRACKET_BASELINE_V2',spec=SPEC,live_orders_admitted=False,implementation_sha256=pins['src/backtests/baseline_brackets_v2.py'],pins=pins,**roles))
 print('Preregistered and sealed; running all 12 paths.',flush=True)
 result=run_baseline_v2(receipt,root=R)
 result['completed_at_utc']=datetime.now(timezone.utc).isoformat();put(O/'results/result.json',result)
 print(json.dumps(dict(state='COMPLETE',paths=len(result['results']),result=rel(O/'results/result.json'))),flush=True)
if __name__=='__main__':main()
