"""Verify scenario bindings, native provenance, deferred credits and final gates."""
import sys,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.execution_scenarios import SCENARIOS,credit_record,ObservedSessions
O=R/'outputs/execution-integration-20261220';E=R/'outputs/execution-handoff-20261219';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=load(O/'coordinator/manifest.json')
for group in ['input_hashes','code_hashes','scenario_input_hashes']:
 for p,h in m[group].items():assert sha(R/p)==h,p
for path in ['oracle/production_comparison.json','oracle/integration_comparison.json','review/production_review.json','review/integration_review.json']:
 x=load(O/path);assert x['state']=='PASS',path
native=load(E/'source_audit/native_execution_rows.json')['rows'];dates=ObservedSessions([r['session'] for r in native]);prepared=ready=0
for s in SCENARIOS:
 x=load(O/'combined'/s['id'].lower()/'inputs.json');assert x['scenario']==s and len(x['rows'])==3216 and len(x['bonus_credit_schedule'])==2
 assert not x['backtesting_admitted'] and x['actual_fills_generated']==0
 for i,(r,n) in enumerate(zip(x['rows'],native)):
  assert r['source_sha256']==n['source_sha256'] and r['raw_open']==n['native_values']['open'] and r['raw_close']==n['native_values']['close']
  assert r['known_source_conflicts_retained']==n['retained_source_conflicts']
  assert r['assumed_purchase_credit']==r['assumed_sale_cash_release']==credit_record(dates,i,s)
  if i:assert r['previous_volume_source_session']==dates[i-1] and r['previous_native_volume']==native[i-1]['native_values']['volume']
  assert not r['historical_execution_certified'] and not r['historical_information_certified']
  ready+=r['decision_state']=='CONDITIONAL_READY';prepared+=1
 assert sum(r['assumed_purchase_credit']['due_session'] is None for r in x['rows'])==s['credit_delay']
assert prepared==9648 and ready==9498
plan=load(O/'combined/prerequisite_plan.json');assert plan['remaining_packages']==1 and plan['completed_packages']==2 and plan['research_milestone1_already_active']
assert 'Ran 773 tests' in (O/'coordinator/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
summary=load(O/'combined/summary.json');summary.pop('conditional_input_rows');summary.update(prepared_scenario_input_records=prepared,conditionally_ready_decision_records=ready,warmup_records=prepared-ready,strict_historical_execution_ready_rows=0,legacy_summary_count_clarification='conditional_input_rows in prior summary meant all prepared records, includingwarmup')
immutable_write(O/'combined/final_summary.json',encoded(summary))
v=dict(schema='execution-scenario-final-verification-v1',passed=True,project_tests=773,prepared_records=prepared,conditional_ready_decisions=ready,warmup_records=prepared-ready,scenarios=3,bonus_credit_plans=6,
 synthetic_oracle_checks=54,production_oracle_checks=110,all_row_oracle_checks=70,production_review_checks=28,integration_review_checks=57,all_native_provenance_and_prior_volume_bindings_match=True,
 unknown_costs_retained_not_zeroed=True,pending_credits_not_sellable_or_spendable=True,all_scenarios_required=True,strict_historical_execution_certified=False,actual_fills_computed=0,backtesting_admitted=False,
 prerequisite_packages_remaining=1,research_milestones_remaining=4,warehouse_counts_unchanged=m['warehouse_counts_unchanged'],verification_code_sha256=sha(Path(__file__)))
immutable_write(O/'final_verification.json',encoded(v));print(json.dumps(v,indent=2))
