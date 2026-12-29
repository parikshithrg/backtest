"""Final ready-state verification with actual strategy entrypoints forbidden."""
import sys,json,hashlib
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.baseline_admission import resolve_release,CONTRACT,digest
O=R/'outputs/baseline-admission-20261220';I=R/'outputs/execution-integration-20261220';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 for name,count in [('source_audit/report.json',29),('guard_review/production_review.json',166),('guard_review/post_receipt_smoke.json',42)]:
  x=load(O/name);assert x['state']=='PASS' and x['check_count']==count
 release=O/'admission_release.json'
 with patch('backtests.baseline_admission.crossover',side_effect=AssertionError('No actual audit SMA')),patch('backtests.conditional_baseline.crossover',side_effect=AssertionError('No actual audit SMA')),patch('backtests.conditional_baseline.run_first_baseline',side_effect=AssertionError('No actual audit strategy')),patch('backtests.conditional_baseline._ConditionalDeliveryLedger',side_effect=AssertionError('No actual audit ledger')):
  bundle=resolve_release(release,root=R)
 assert len(bundle.market)==3216 and sum(bundle.decision_allowed)==3165 and bundle.dataset_origin=='conditional_actual_history'
 assert bundle.contract['requested_entry_quantity']==1 and bundle.contract['initial_model_cash']=='100000'
 assert digest(load(O/'combined/contract.json'))==digest(CONTRACT)
 assert 'Ran 790 tests' in (O/'coordinator/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
 plan=load(I/'combined/prerequisite_plan.json');plan['completed_packages']=3;plan['remaining_packages']=0;plan['packages'][2]['state']='COMPLETE_FIXED_CONDITIONAL_ADMISSION';plan['pilot_readiness']='CONDITIONALLY_COMPLETE';plan['pilot_research_milestones_remaining']=3;plan['broader_universe_readiness']='REVIEW_NOT_RELEASED';immutable_write(O/'combined/prerequisite_plan.json',encoded(plan))
 report=dict(schema='baseline-final-admission-verification-v1',state='PASS',conditional_first_backtest_ready=True,strict_historical_reconstruction_ready=False,source_checks=29,guard_checks=166,post_receipt_checks=42,project_tests=790,observations=3216,potential_decision_dates=3165,completed_bar_warmup=51,
  user_confirmed_defaults=True,all_scenarios_mandatory=True,actual_strategy_calls_forbidden_during_audit=True,actual_strategy_runs=0,actual_sma_signals_computed=0,actual_orders_generated=0,actual_fills_computed=0,
  prerequisite_packages_remaining=0,pilot_research_milestones_remaining=3,broader_research_headings_remaining=4,live_orders_admitted=False,release_sha256=sha(release),code_sha256=sha(Path(__file__)))
 immutable_write(O/'final_verification.json',encoded(report));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
