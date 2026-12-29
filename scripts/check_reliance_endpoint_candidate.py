"""Prepare the predeclared strict Reliance endpoint candidate; fail closed."""
import sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.endpoint_input_readiness import prepare_endpoint_inputs
O=R/'outputs/economic-window-20261216';load=lambda p:json.loads(p.read_text())

def main():
 inputs=dict(candidate=O/'coordinator/candidate_contract.json',endpoints=O/'continuity/endpoints.json',identity=O/'continuity/identity.json',actions=O/'actions/action_evidence.json',action_proof=O/'actions/source_proof.json',quote_proof=O/'continuity/native_quote_proof.json',identity_sources=O/'continuity/sources.json',conflicts=R/'data/reference/known_market_data_issues.json')
 data={};hashes={}
 for role,p in inputs.items():
  b=p.read_bytes();data[role]=json.loads(b);hashes[role]=digest(b);immutable_write(O/'coordinator/inputs'/role/p.name,b)
 request=dict(profile=data['candidate']['profile'],series_id='NSE:RELIANCE',requested_from=data['candidate']['requested_from'],requested_through=data['candidate']['requested_to'],endpoint_sessions=[q['session'] for q in data['endpoints']],endpoint_selection='EXPLICIT_FROZEN_OBSERVATIONS',retrospective_only=True,required_fields=['close'],backtesting_admitted=False,execution_admitted=False,total_return_requested=False,causal_sample_selection_admitted=False)
 identity=json.loads(json.dumps(data['identity']));identity['state']='REVIEW';identity['historical_economic_identity_supported']=False;identity['normalization_scope']='Period endpoint primary listed-class bridge is verified; complete intervening economic continuity remains conditional on held-unit/claim coverage.'
 proof={}
 def source(sha,record):
  path=Path(record.get('native_path') or record.get('frozen_path'));body=path.read_bytes();assert digest(body)==sha
  cap=record.get('capture');legacy=record.get('capture_metadata')
  if cap:
   assert cap['sha256']==sha and cap['bytes']==len(body) and cap['status']==200
   assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
  if legacy:assert legacy['sha256']==sha and legacy['bytes']==len(body) and legacy['status_code']==200 and legacy['success']
  target=O/'coordinator/native'/sha[:2]/sha;immutable_write(target,body);proof[sha]=dict(record,native_path=str(target),bytes=len(body))
 for sha,p in data['action_proof'].items():source(sha,p)
 for sha,p in data['quote_proof'].items():source(sha,p)
 for p in data['identity_sources']:source(p['capture']['sha256'],p)
 result=prepare_endpoint_inputs(request,data['endpoints'],identity,data['actions'],proof,conflicts=data['conflicts']['issues'])
 assert result['state']=='REVIEW' and not result['blockers'] and len(result['endpoints'])==2 and len(result['implemented_unit_events'])==2
 assert set(result['missing_requirements'])=={'BOUNDED_PRIMARY_ECONOMIC_IDENTITY','BOUNDED_PRIMARY_HELD_UNIT_AND_CLAIM_ACTION_COVERAGE'}
 partial=dict(schema='endpoint-primary-facts-v1',series_id='NSE:RELIANCE',native_endpoint_closes='VERIFIED',endpoint_primary_listed_class_bridge='VERIFIED_CONDITIONAL',intervening_historical_economic_identity='REVIEW',implemented_bonus_rules=2,capital_ledger_and_rights_scope_verified=True,all_noncash_held_claim_coverage='REVIEW',raw_first_isin_backfilled=False,known_low_conflict_cleared=False,candidate_economic_inputs_released=False,backtesting_admitted=False)
 for name,d in [('request.json',request),('normalized_identity.json',identity),('source_proof.json',proof),('candidate_result.json',result),('partial_capabilities.json',partial)]:immutable_write(O/'combined'/name,encoded(d))
 queue=dict(schema='endpoint-candidate-next-gates-v1',candidate='NSE:RELIANCE2007-2019',intervening_interval={'from':request['endpoint_sessions'][0],'to':request['endpoint_sessions'][1]},unresolved_strict_requirements=result['missing_requirements'],action_evidence_gap=data['actions']['missing_requirements'],needed_proof='Source-bounded complete non-cash holder-claim/reorganization inventory over the interval, joined with period equity-class bridge; capital allotments alone are insufficient.',already_verified=['two native endpoint closes','period endpoint listed ordinary fully-paid class bridge','2009 and2017implemented bonus unit rules','source-bounded capital allotment classification and rights history'],not_required_by_this_endpoint_contract=['exhaustive daily exchange calendar','private holder history','cash dividend payment dates','predictive announcement timestamps'],full_universe_and_other_study_gates_unchanged=True,cash_and_noncash_scope_not_weakened=True,backtesting_admitted=False);immutable_write(O/'combined/next_review_queue.json',encoded(queue))
 code=[Path(__file__),R/'src/backtests/endpoint_input_readiness.py'];ch={str(p.relative_to(R)):digest(p.read_bytes()) for p in code}
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 manifest=dict(schema='strict-endpoint-candidate-manifest-v1',input_hashes=hashes,code_hashes=ch,normalized_identity_sha256=digest(encoded(identity)),source_proof_sha256=digest(encoded(proof)),result_sha256=digest(encoded(result)),full_warehouse_writes=0,backtesting_admitted=False);manifest['audit_id']=digest(encoded(manifest));immutable_write(O/'coordinator/manifest.json',encoded(manifest))
 print(json.dumps(dict(state=result['state'],verified_endpoints=len(result['endpoints']),implemented_unit_events=len(result['implemented_unit_events']),missing_requirements=result['missing_requirements'],blockers=result['blockers'],source_hashes_verified=len(proof),backtesting_admitted=False),indent=2))
if __name__=='__main__':main()
