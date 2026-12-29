"""Integrate native CLOSE evidence, annual unit coverage and independent clocks."""
import sys,json,csv,io
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.daily_close_inputs import prepare_daily_close_inputs,DAILY_PROFILE
O=R/'outputs/daily-close-20261217';P=R/'outputs/continuity-claims-20261216/combined_v2';load=lambda p:json.loads(p.read_text())

def main():
 paths=dict(plan=O/'coordinator/daily_contract.json',rows=O/'prices_v2/rows.json',prices_summary=O/'prices_v2/summary.json',price_proof=O/'prices_v2/source_proof.json',price_manifest=O/'prices_v2/manifest.json',identity=P/'identity_evidence.json',actions=P/'action_evidence.json',annual_proof=P/'source_proof.json',annual_candidate=P/'candidate_result.json',clock=O/'clock/summary.json',clock_rows=O/'clock/date_clock_rows.json',clock_pairs=O/'clock/pair_clock_metadata.json',clock_seal=O/'clock/artifact_seal.json',conflicts=R/'data/reference/known_market_data_issues.json')
 d={};hashes={}
 for role,p in paths.items():
  b=p.read_bytes();d[role]=json.loads(b);hashes[role]=digest(b);immutable_write(O/'coordinator/inputs'/role/p.name,b)
 assert d['prices_summary']['state']=='VERIFIED' and d['annual_candidate']['state']=='INPUTS_READY'
 sourceproof={}
 for group in [d['annual_proof'],d['price_proof']]:
  for h,p in group.items():
   source=Path(p.get('native_path') or p.get('frozen_path'));b=source.read_bytes();assert digest(b)==h and p['bytes']==len(b)
   # Reuse immutable source objects. Do not duplicate thousands of archives.
   for name in ('capture','capture_metadata','original_capture_metadata'):
    cap=p.get(name)
    if not cap:continue
    assert cap['sha256']==h and cap['bytes']==len(b) and cap.get('status',cap.get('status_code'))==200
    if 'capture_id' in cap:assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
    if 'success' in cap:assert cap['success'] is True
   assert any(p.get(n,{}).get('url') for n in ('capture','capture_metadata','original_capture_metadata'))
   sourceproof[h]=dict(p,native_path=str(source),bytes=len(b))
 request=dict(profile=DAILY_PROFILE,series_id='NSE:RELIANCE',requested_from=d['plan']['requested_from'],requested_through=d['plan']['requested_through'],expected_endpoint_sessions=[d['plan']['actual_from'],d['plan']['actual_through']],observation_selection='ALL_ACTUAL_FROZEN_CLOSE_OBSERVATIONS',required_fields=['close'],return_clock='OBSERVED_CLOSE_PAIRS',retrospective_only=True,backtesting_admitted=False,execution_admitted=False,total_return_requested=False,causal_sample_selection_admitted=False)
 observations=d['rows']['rows'];result=prepare_daily_close_inputs(request,observations,d['identity'],d['actions'],sourceproof,conflicts=d['conflicts']['issues'],observation_inventory=d['prices_summary']['observations_inventory'],clock_evidence=d['clock'],clock_date_rows=d['clock_rows'])
 assert result['state']=='INPUTS_READY' and not result['missing_requirements'] and not result['blockers']
 assert result['observation_count']==3216 and result['pair_count']==3215 and result['raw_close_vector'][0]==d['annual_candidate']['endpoints'][0] and result['raw_close_vector'][-1]==d['annual_candidate']['endpoints'][-1]
 assert not result['full_session_clock_certified'] and not result['economic_returns_computed'] and not result['backtesting_admitted']
 for name,x in [('request.json',request),('candidate_result.json',result),('source_proof.json',sourceproof)]:immutable_write(O/'combined'/name,encoded(x))
 summary=dict(schema='daily-close-candidate-summary-v1',series_id='NSE:RELIANCE',actual_from=result['actual_endpoint_from'],actual_through=result['actual_endpoint_through'],state=result['state'],native_closes=3216,observed_close_pairs=3215,elapsed_calendar_days=d['clock']['elapsed_calendar_days'],weekend_observations=len(d['clock']['observed_weekend_dates']),unit_events=len(result['implemented_unit_events']),source_bodies_bound=len(sourceproof),observed_close_clock='READY',elapsed_calendar_clock='READY',certified_exchange_session_clock=d['clock']['readiness']['certified_exchange_session'],annualization_basis=None,full_universe_release=False,prices_modified=False,economic_returns_computed=False,backtesting_admitted=False);immutable_write(O/'combined/summary.json',encoded(summary))
 f=io.StringIO();fields=['session','close','raw_symbol','trading_series','raw_isin','eligible_units_numerator','eligible_units_denominator','observed_close_ordinal','elapsed_calendar_days','source_sha256'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for row,basis,clock in zip(result['raw_close_vector'],result['row_unit_basis'],d['clock_rows']):
  q=basis['eligible_units_per_initial_close_unit'];w.writerow({**{k:row[k] for k in ['session','close','raw_symbol','trading_series','raw_isin','source_sha256']},'eligible_units_numerator':q['numerator'],'eligible_units_denominator':q['denominator'],'observed_close_ordinal':clock['observed_close_ordinal'],'elapsed_calendar_days':clock['elapsed_calendar_days']})
 immutable_write(O/'combined/daily_closes.csv',f.getvalue().encode());f=io.StringIO();fields=['left_session','right_session','elapsed_calendar_days','raw_left_close','raw_right_close','unit_multiplier_numerator','unit_multiplier_denominator','event_ids'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for pair in result['pair_inputs']:
  q=pair['eligible_unit_multiplier'];w.writerow({**{k:pair[k] for k in fields if k in pair},'unit_multiplier_numerator':q['numerator'],'unit_multiplier_denominator':q['denominator'],'event_ids':'|'.join(pair['event_ids'])})
 immutable_write(O/'combined/pair_clock_inputs.csv',f.getvalue().encode())
 queue=dict(schema='post-daily-close-requirements-v1',prepared_profile=DAILY_PROFILE,prepared_state='INPUTS_READY',source_bounded_reference_coverage=d['clock']['source_bounded_reference_coverage'],unresolved_calendar_dates=d['clock']['unresolved_calendar_dates'],full_exchange_session_clock='REVIEW',next_profiles=['explicit return-accounting and annualization policy before calculating returns','cash/distribution accounting if total-return profile requested','causal transforms/sample-selection and information availability','execution/fill/credit contract if simulation requested'],other_stock_and_full_history_requirements_unchanged=True,backtesting_admitted=False);immutable_write(O/'combined/next_review_queue.json',encoded(queue))
 code=[Path(__file__),R/'src/backtests/daily_close_inputs.py',R/'src/backtests/daily_close_evidence.py',R/'src/backtests/daily_return_clock.py',R/'src/backtests/endpoint_input_readiness.py'];ch={str(p.relative_to(R)):digest(p.read_bytes()) for p in code}
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 manifest=dict(schema='daily-close-candidate-manifest-v1',input_hashes=hashes,code_hashes=ch,source_proof_sha256=digest(encoded(sourceproof)),candidate_sha256=digest(encoded(result)),raw_sources_reused_not_reduplicated=True,warehouse_writes=0,backtesting_admitted=False);manifest['preparation_run_id']=digest(encoded(manifest));immutable_write(O/'coordinator/manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
