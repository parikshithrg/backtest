"""Bind explicit scenarios to authenticated native inputs; never run a strategy."""
import sys,json,hashlib,sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.execution_scenarios import SCENARIOS,ObservedSessions,modeled_price,credit_record,capacity_proxy
from backtests.historical_execution_terms import delivery_cost_coverage
O=R/'outputs/execution-integration-20261220';H=R/'outputs/historical-execution-20261220';E=R/'outputs/execution-handoff-20261219';C=R/'outputs/causal-inputs-20261219';D=R/'outputs/daily-close-20261217';load=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def verify_seal(p):
 for path,h in load(p)['artifact_hashes'].items():assert sha(R/path)==h,path
 return True
def preservation():
 pre=load(D/'coordinator/preservation_before.json')
 for path,h in pre['inputs'].items():assert sha(path)==h,path
 with sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
  for table,n in pre['warehouse_counts'].items():assert db.execute('select count(*) from '+table).fetchone()[0]==n
 return pre['warehouse_counts']
def main():
 with ThreadPoolExecutor(max_workers=4) as pool:
  checks=[pool.submit(verify_seal,p/'audit_seal.json') for p in [H,E,C]];preserved=pool.submit(preservation)
  assert all(t.result() for t in checks);counts=preserved.result()
 assert '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
 native=load(E/'source_audit/native_execution_rows.json')['rows'];causal=load(C/'combined/inputs.json');terms=load(H/'combined/reference_terms.json');events=load(D/'combined/candidate_result.json')['implemented_unit_events']
 dates=ObservedSessions([r['session'] for r in native]);assert len(native)==len(causal['rows'])==3216
 immutable_write(O/'coordinator/scenarios.json',encoded(SCENARIOS))
 all_outputs={};summary={}
 for s in SCENARIOS:
  slots=[]
  for i,(bar,decision) in enumerate(zip(native,causal['rows'])):
   assert decision['decision_session']==bar['session'] and (not i or decision['last_source_session']==dates[i-1])
   session=bar['session'];coverage=delivery_cost_coverage(terms,on=session,brokerage_scope='ZERODHA_RETAIL_INDIVIDUAL_EQUITY_ACTUAL_DELIVERY')
   slots.append(dict(session=session,source_sha256=bar['source_sha256'],raw_open=bar['native_values']['open'],raw_close=bar['native_values']['close'],
    modeled_buy_quote=str(modeled_price(bar['native_values']['open'],'buy',s)),modeled_sell_quote=str(modeled_price(bar['native_values']['open'],'sell',s)),
    source_index=i,decision_state=decision['conditional_state'],previous_volume_source_session=dates[i-1] if i else None,
    previous_native_volume=native[i-1]['native_values']['volume'] if i else None,
    model_max_whole_quantity=capacity_proxy(native[i-1]['native_values']['volume']) if i else 0,
    assumed_purchase_credit=credit_record(dates,i,s),assumed_sale_cash_release=credit_record(dates,i,s),
    known_fee_reference_ids=coverage['known_component_ids'],unresolved_historical_fee_components=coverage['missing_components'],
    residual_reserve_fraction=s['reserve'],known_source_conflicts_retained=bar['retained_source_conflicts'],
    low_conflict_required_by_profile=False,execution_profile='NEXT_OPEN_ONLY_DELIVERY_MODEL_NO_BRACKETS',
    historical_information_certified=False,historical_execution_certified=False,actual_fills_generated=0))
  bonus=[]
  for e in events:
   i=dates.index(e['effective_on']);bonus.append(dict(event_id=e['event_id'],effective_on=e['effective_on'],new_units_per_old_unit=e['new_units_per_old_unit'],
    eligible_rule='MODELED_TRADE_DATE_ECONOMIC_OWNERSHIP',added_units_sellable_only_at=credit_record(dates,i,s),
    full_exit_must_wait_all_lots_credited=True,eligibility_and_credit_historically_certified=False))
  packet=dict(schema='conditional-execution-scenario-inputs-v1',scenario=s,rows=slots,bonus_credit_schedule=bonus,
   conditional_inputs_ready=True,actual_orders_generated=0,actual_fills_generated=0,backtesting_admitted=False,historical_execution_certified=False)
  path=O/'combined'/s['id'].lower()/'inputs.json';immutable_write(path,encoded(packet));all_outputs[str(path.relative_to(R))]=sha(path)
  summary[s['id']]=dict(input_rows=len(slots),conditional_source_decisions=sum(r['decision_state']=='CONDITIONAL_READY' for r in slots),bonus_credit_events=len(bonus),credit_beyond_horizon=sum(r['assumed_purchase_credit']['due_session'] is None for r in slots),actual_fills_generated=0,input_sha256=sha(path))
 parentplan=load(H/'combined/prerequisite_plan.json');plan=json.loads(json.dumps(parentplan));plan['completed_packages']=2;plan['remaining_packages']=1;plan['packages'][1]['state']='COMPLETE_CONDITIONAL_MODEL_INPUTS_ONLY';plan['packages'][2]['state']='PENDING_INDEPENDENT_ADMISSION';immutable_write(O/'combined/prerequisite_plan.json',encoded(plan))
 summary=dict(schema='execution-scenario-integration-summary-v1',state='CONDITIONAL_SCENARIO_INPUTS_PREPARED_NOT_ADMITTED',scenarios=summary,all_scenarios_required=True,scenario_selection_by_profit_forbidden=True,stress_scenarios_are_profit_bounds=False,
  conditional_input_rows=9648,strict_historical_execution_ready_rows=0,next_open_only=True,brackets_intraday_leverage_forbidden=True,source_calendar_and_information_assumptions_retained=True,
  actual_orders_generated=0,actual_fills_computed=0,backtesting_admitted=False,prerequisite_packages_remaining=1,research_milestones_remaining=4,warehouse_counts_unchanged=counts)
 immutable_write(O/'combined/summary.json',encoded(summary))
 inputs=[H/'audit_seal.json',H/'combined/reference_terms.json',H/'input_registry.json',E/'audit_seal.json',E/'source_audit/native_execution_rows.json',C/'audit_seal.json',C/'combined/inputs.json',D/'combined/candidate_result.json',R/'docs/EXECUTION_SCENARIO_POLICY_20261220.md']
 code=[Path(__file__),R/'src/backtests/execution_scenarios.py',R/'tests/test_execution_scenarios.py']
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 manifest=dict(schema='execution-scenario-integration-manifest-v1',input_hashes={str(p.relative_to(R)):sha(p) for p in inputs},code_hashes={str(p.relative_to(R)):sha(p) for p in code},scenario_input_hashes=all_outputs,prior_pins_preserved=True,warehouse_counts_unchanged=counts,warehouse_writes=0,actual_fills_computed=0)
 immutable_write(O/'coordinator/manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
