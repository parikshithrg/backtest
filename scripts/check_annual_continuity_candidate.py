"""Apply the reviewed annual coverage join to the unchanged endpoint request."""
import sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.endpoint_input_readiness import prepare_endpoint_inputs
O=R/'outputs/continuity-claims-20261216';C=O/'coordinator_v2';B=O/'combined_v2';P=R/'outputs/economic-window-20261216';load=lambda p:json.loads(p.read_text())

def main():
 paths=dict(request=P/'combined/request.json',endpoints=P/'continuity/endpoints.json',prior_sources=P/'combined/source_proof.json',prior_result=P/'combined/candidate_result.json',join=O/'validation_v2/join_result.json',years=O/'validation_v2/year_packets.json',identity=O/'validation_v2/identity_evidence.json',actions=O/'validation_v2/action_evidence.json',annual_sources=O/'validation_v2/source_proof.json',conflicts=R/'data/reference/known_market_data_issues.json')
 d={};hashes={}
 for role,p in paths.items():
  b=p.read_bytes();d[role]=json.loads(b);hashes[role]=digest(b);immutable_write(C/'inputs'/role/p.name,b)
 # Raw reviewer assertions and attribution stay frozen beside normalized packets.
 for role in ['early','late']:
  for name in ['per_year.json','per_year_v2.json','sources.json','summary.json','validation_v2.json']:
   p=O/role/name
   if p.exists():immutable_write(C/'inputs'/role/name,p.read_bytes());hashes[role+'/'+name]=digest(p.read_bytes())
 proof={};attribution_checks=0
 for group in [d['prior_sources'],d['annual_sources']]:
  for h,p in group.items():
   path=Path(p.get('native_path') or p.get('frozen_path'));body=path.read_bytes();assert digest(body)==h
   cap=p.get('capture') or p.get('capture_metadata') or p.get('original_capture_metadata')
   assert cap and cap['sha256']==h and cap['bytes']==len(body) and cap.get('status',cap.get('status_code'))==200 and cap.get('url')
   if 'capture_id' in cap:assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
   if 'success' in cap:assert cap['success'] is True
   target=C/'native'/h[:2]/h;immutable_write(target,body);proof[h]=dict(p,native_path=str(target),bytes=len(body));attribution_checks+=1
 result=prepare_endpoint_inputs(d['request'],d['endpoints'],d['identity'],d['actions'],proof,conflicts=d['conflicts']['issues'])
 assert len(result['endpoints'])==2 and not result['blockers']
 if d['join']['state']=='SOURCE_BOUNDED_RECONCILED':assert result['state']=='INPUTS_READY' and not result['missing_requirements']
 else:assert result['state']=='REVIEW'
 assert [(q['session'],q['close'],q['source_sha256']) for q in result['endpoints']]==[(q['session'],q['close'],q['source_sha256']) for q in d['prior_result']['endpoints']]
 assert [(e['kind'],e['effective_on'],e['new_units_per_old_unit']) for e in result['implemented_unit_events']]==[(e['kind'],e['effective_on'],e['new_units_per_old_unit']) for e in d['prior_result']['implemented_unit_events']]
 assert not result['economic_returns_computed'] and not result['execution_admitted'] and not result['total_return_admitted'] and not result['backtesting_admitted'] and not result['noncash_unsupported_claims_ignored']
 for name,x in [('candidate_result.json',result),('source_proof.json',proof),('identity_evidence.json',d['identity']),('action_evidence.json',d['actions'])]:immutable_write(B/name,encoded(x))
 summary=dict(schema='annual-continuity-candidate-summary-v1',series_id='NSE:RELIANCE',actual_from=result['actual_endpoint_from'],actual_to=result['actual_endpoint_through'],annual_source_years=len(d['join']['reviewed_fiscal_year_ends']),annual_join_state=d['join']['state'],candidate_state=result['state'],verified_native_closes=2,implemented_bonus_rules=len(result['implemented_unit_events']),source_bodies_verified=len(proof),missing_requirements=result['missing_requirements'],full_universe_release=False,daily_path_certified=False,total_return_admitted=False,causal_sample_selection_admitted=False,execution_admitted=False,returns_computed=False,backtesting_admitted=False)
 immutable_write(O/'combined/summary.json',encoded(summary))
 queue=dict(schema='post-annual-join-requirements-v1',candidate_profile=result['profile'],candidate_state=result['state'],candidate_remaining_requirements=result['missing_requirements'],bounds={'from':result['actual_endpoint_from'],'through':result['actual_endpoint_through']},later_profile_gates=['daily path and declared session clock','cash/distribution accounting for total-return studies','causal information/transform/sample-selection contract','execution fills, credit/availability and explicit model contract'],other_stock_and_full_history_gates_unchanged=True,source_bounded_review_not_absolute_undisclosed_event_absence=True,backtesting_admitted=False);immutable_write(O/'combined/next_review_queue.json',encoded(queue))
 code=[Path(__file__),R/'src/backtests/annual_claim_coverage.py',R/'src/backtests/endpoint_input_readiness.py'];ch={str(p.relative_to(R)):digest(p.read_bytes()) for p in code}
 for p in code:immutable_write(C/'code'/p.relative_to(R),p.read_bytes())
 manifest=dict(schema='annual-continuity-endpoint-manifest-v1',input_hashes=hashes,code_hashes=ch,source_proof_sha256=digest(encoded(proof)),candidate_result_sha256=digest(encoded(result)),request_unchanged=True,warehouse_writes=0,backtesting_admitted=False);manifest['audit_id']=digest(encoded(manifest));immutable_write(C/'manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
