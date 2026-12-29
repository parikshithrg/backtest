"""Issue a fixed conditional research receipt; never invoke the actual strategy."""
import sys,json,hashlib
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.baseline_admission import CONTRACT,digest,resolve_release,REQUIRED_CODE
O=R/'outputs/baseline-admission-20261220';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 source=O/'source_audit/report.json';guard=O/'guard_review/production_review.json'
 assert load(source)['state']=='PASS' and load(guard)['state']=='PASS'
 assert 'Ran 790 tests' in (O/'coordinator/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
 capsule=O/'combined/capsule.json';c=load(capsule)
 assert digest(c['contract'])==digest(CONTRACT)
 for path,h in c['code_hashes'].items():assert sha(R/path)==h,path
 for role,ref in c['files'].items():assert sha(R/ref['path'])==ref['sha256'],role
 tests=dict(schema='baseline-synthetic-test-verification-v1',state='PASS',project_tests=790,new_baseline_tests=17,source_checks=29,independent_guard_checks=166,log_sha256=sha(O/'coordinator/full_tests.log'),contract_sha256=digest(CONTRACT),capsule_sha256=sha(capsule),actual_sma_signals_computed=0,actual_strategy_runs=0,actual_fills_computed=0)
 test_path=O/'coordinator/test_verification.json';immutable_write(test_path,encoded(tests))
 roles={'source':str(source.relative_to(R)),'guard':str(guard.relative_to(R)),'tests':str(test_path.relative_to(R))}
 audit=dict(schema='fixed-baseline-admission-audit-v1',state='CONDITIONALLY_ADMITTED_FIXED_BASELINE',strict_historical_state='REVIEW',model_run_ready=True,live_orders_admitted=False,
  contract_sha256=digest(CONTRACT),capsule_sha256=sha(capsule),audit_report_roles=roles,audit_report_hashes={v:sha(R/v) for v in roles.values()},
  user_confirmed_defaults=True,conditional_scope='RELIANCE2007_2019_FIXED_SMA20_50_ONE_SHARE_100000_ALL3SCENARIOS',
  strict_limits_retained=['historicalpublication/revisionavailability','all-infees/aggregation/rounding','tick/liquidity/clearingcalendar','modeledsecurity/bonus/cashcreditandeligibility','currentconstituent/historicaluniversecoverage','cashdividendsexcluded'],
  actual_strategy_runs=0,actual_orders_generated=0,actual_fills_computed=0,prerequisite_packages_remaining=0,pilot_research_milestones_remaining=3,broader_research_headings_remaining=4,
  no_guaranteed_profit_or_edge_claim=True,no_parameter_search_performed=True)
 audit_path=O/'admission_audit.json';immutable_write(audit_path,encoded(audit))
 release=dict(schema='fixed-baseline-admission-release-v1',audit_path=str(audit_path.relative_to(R)),audit_sha256=sha(audit_path),capsule_path=str(capsule.relative_to(R)),capsule_sha256=sha(capsule))
 release_path=O/'admission_release.json';immutable_write(release_path,encoded(release))
 # Verify the real capsule through the public resolver, while signal execution
 # is patched to fail if accidentally called by audit preparation.
 with patch('backtests.baseline_admission.crossover',side_effect=AssertionError('Audit must not calculate actual signals')),patch('backtests.conditional_baseline.crossover',side_effect=AssertionError('Audit must not calculate actual signals')):
  bundle=resolve_release(release_path,root=R)
 assert bundle.dataset_origin=='conditional_actual_history' and len(bundle.market)==3216 and sum(bundle.decision_allowed)==3165
 smoke=dict(schema='baseline-receipt-readiness-smoke-v1',state='PASS',receipt_sha256=sha(release_path),capsule_sha256=sha(capsule),observations=len(bundle.market),true_cross_warmup=51,potential_decision_dates=sum(bundle.decision_allowed),origin=bundle.dataset_origin,signal_function_forbidden_during_smoke=True,actual_strategy_runs=0,actual_sma_signals_computed=0,actual_fills_computed=0,conditional_model_ready=True,strict_historical_reconstruction_ready=False)
 immutable_write(O/'receipt_smoke.json',encoded(smoke));print(json.dumps(smoke,indent=2))
if __name__=='__main__':main()
