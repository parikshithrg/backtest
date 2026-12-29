"""Authenticate parent releases and prepare clearly conditional causal input rows."""
import sys,csv,io,json,hashlib,sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.causal_inputs import POLICY,prepare_causal_inputs
P=R/'outputs/daily-close-20261217';Q=R/'outputs/return-accounting-20261219';O=R/'outputs/causal-inputs-20261219';load=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def verify_seal(p):
 for path,h in load(p)['artifact_hashes'].items():assert sha(R/path)==h,path
 return True
def preserved():
 pre=load(P/'coordinator/preservation_before.json')
 for p,h in pre['inputs'].items():assert sha(p)==h,p
 with sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
  for t,n in pre['warehouse_counts'].items():assert db.execute('select count(*) from '+t).fetchone()[0]==n
 return pre['warehouse_counts']
def main():
 with ThreadPoolExecutor(max_workers=3) as pool:
  tasks=[pool.submit(verify_seal,p/'audit_seal.json') for p in [P,Q]]
  preservation=pool.submit(preserved)
  assert all(t.result() for t in tasks);counts=preservation.result()
 report=load(O/'availability_review/report.json');assert report['audit_state']=='PASS'
 assert report['counts']['strict_historical_close_available_timestamps']==0 and report['counts']['strict_historical_event_available_timestamps']==0
 for p,h in report['input_hashes'].items():
  path=Path(p);path=path if path.is_absolute() else R/path
  assert sha(path)==h,p
 assert '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
 candidate=load(P/'combined/candidate_result.json')
 # Retrieval facts were audited, not inferred as historical availability receipts.
 availability=dict(schema='historical-availability-inventory-v1',price_availability={},event_availability={},historical_availability_state='REVIEW',inventory_report_sha256=sha(O/'availability_review/report.json'),no_historical_timestamps_invented=True)
 immutable_write(O/'coordinator/availability.json',encoded(availability));immutable_write(O/'coordinator/policy.json',encoded(POLICY))
 result=prepare_causal_inputs(candidate['raw_close_vector'],candidate['implemented_unit_events'],price_availability={},event_availability={},policy=POLICY)
 result.update(series_id='NSE:RELIANCE',actual_from=candidate['actual_endpoint_from'],actual_through=candidate['actual_endpoint_through'],parent_candidate_sha256=sha(P/'combined/candidate_result.json'),availability_report_sha256=sha(O/'availability_review/report.json'),retained_nonblocking_conflicts=candidate['retained_nonblocking_conflicts'],unresolved_calendar_dates=candidate['clock_evidence']['unresolved_calendar_dates'],raw_prices_overwritten=False,source_bounded_identity_and_action_coverage=True)
 assert result['conditional_ready']==3166 and result['strict_ready']==0 and not result['historical_information_certified']
 immutable_write(O/'combined/inputs.json',encoded(result));summary={k:v for k,v in result.items() if k!='rows'}
 summary['warmup_not_ready']=50;summary['first_conditional_decision']=next(r['decision_session'] for r in result['rows'] if r['conditional_state']=='CONDITIONAL_READY')
 summary['last_source_session']=result['rows'][-1]['last_source_session'];summary['state']='CONDITIONAL_INPUTS_PREPARED_STRICT_AVAILABILITY_REVIEW'
 immutable_write(O/'combined/summary.json',encoded(summary))
 f=io.StringIO();fields=['decision_session','decision_phase','source_window_start','last_source_session','usable_prior_observations','warmup_complete','conditional_state','strict_state','forward_close_numerator','forward_close_denominator','applied_event_ids'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for r in result['rows']:
  q=r['conditional_last_forward_close'];w.writerow({**{k:r[k] for k in fields if k in r},'forward_close_numerator':q['numerator'] if q else '', 'forward_close_denominator':q['denominator'] if q else '','applied_event_ids':'|'.join(r['applied_event_ids'])})
 immutable_write(O/'combined/decision_inputs.csv',f.getvalue().encode())
 inputs=[P/'combined/candidate_result.json',P/'audit_seal.json',Q/'audit_seal.json',Q/'input_registry.json',O/'availability_review/report.json',R/'docs/CAUSAL_INPUT_POLICY_20261219.md']
 code=[Path(__file__),R/'src/backtests/causal_inputs.py',R/'tests/test_causal_inputs.py']
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 m=dict(schema='causal-input-integration-v1',input_hashes={str(p.relative_to(R)):sha(p) for p in inputs},code_hashes={str(p.relative_to(R)):sha(p) for p in code},policy_sha256=sha(O/'coordinator/policy.json'),availability_sha256=sha(O/'coordinator/availability.json'),result_sha256=sha(O/'combined/inputs.json'),warehouse_counts_unchanged=counts,previous_input_pins_preserved=True,warehouse_writes=0,network_requests=0,historical_information_certified=False,backtesting_admitted=False)
 immutable_write(O/'coordinator/manifest.json',encoded(m));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
