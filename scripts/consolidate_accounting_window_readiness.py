"""Prepare purpose-specific readiness registry without price or strategy admission."""
import sys,json,csv,io
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
O=R/'outputs/accounting-window-20261216';load=lambda p:json.loads(p.read_text())

def main():
 paths=dict(applicability=O/'applicability/per_case.json',applicability_summary=O/'applicability/summary.json',profiles=O/'windows/combined/summary.json',selections=O/'windows/combined/selections.json',window_manifest=O/'windows/manifest.json',settlement=O/'settlement/per_case.json',receipts=O/'unit_receipts/receipts.json',receipt_cases=O/'unit_receipts/cases.json',receipt_manifest=O/'unit_receipts/manifest.json')
 data={};hashes={}
 for role,p in paths.items():
  b=p.read_bytes();data[role]=json.loads(b);hashes[role]=digest(b);immutable_write(O/'coordinator/inputs'/role/p.name,b)
 app=data['applicability'];assert len(app)==136
 ready={cid:p for cid,p in app.items() if p['profiles']['retrospective_entitlement_arithmetic']['state']=='VERIFIED_FOR_EXPLICIT_HYPOTHETICAL_ARITHMETIC'}
 assert set(ready)==set(data['receipt_cases']) and len(ready)==14 and len(data['receipts'])==70
 for r in data['receipts']:
  p=ready[r['case_id']];assert p['symbol']==r['symbol'] and r['scope']['hypothetical_not_actual_holding'] and not r['backtesting_admitted']
  assert r['scope']['no_holder_receipt_or_tradability_assumed'] and not r['scope']['causal_sample_selection_admitted']
 selections=data['selections'];assert len(selections['raw_description'])==17021 and len(selections['native_labelled_recorded_pairs'])==9964
 registry={}
 for profile,items in selections.items():
  registry[profile]=dict(profile=profile,state='INPUTS_AVAILABLE' if items else 'REVIEW',ready_windows=len(items),ready_stocks=len({w['symbol'] for w in items}),selection_manifest_path=str(paths['selections']),selection_manifest_sha256=hashes['selections'],input_scope_only=True,economic_return_study_admitted=False,causal_sample_selection_certified=False,backtesting_admitted=False)
 registry['retrospective_entitlement_arithmetic']=dict(profile='retrospective_entitlement_arithmetic',state='VERIFIED_FOR_EXPLICIT_HYPOTHETICAL_ARITHMETIC',ready_event_cases=14,stocks=13,prepared_quantities=70,prepared_manifest_path=str(paths['receipt_manifest']),prepared_manifest_sha256=hashes['receipt_manifest'],eligible_hypothetical_units_only=True,fractional_settlement_assumed=False,economic_return_study_admitted=False,backtesting_admitted=False)
 # Keep institutional source facts separate from actual account assertions.
 settlement=data['settlement'];assert len(settlement)==6
 for cid,p in settlement.items():
  assert cid in app and p['symbol']==app[cid]['symbol'] and p['backtesting_admitted'] is False
  assert all(v!='PASS' for v in p['account_level_capabilities'].values())
 sources=[];proof={}
 for meta in sorted((O/'settlement').glob('*.json')):
  if meta.name not in ('sources.json','summary.json','manifest.json'):continue
  immutable_write(O/'coordinator/inputs/settlement_metadata'/meta.name,meta.read_bytes())
 def captures(v):
  if isinstance(v,list):
   for x in v:captures(x)
  elif isinstance(v,dict):
   if isinstance(v.get('capture'),dict):
    c=v['capture'];h=c['sha256'];p=Path(v.get('native_path') or v.get('path'));b=p.read_bytes();assert digest(b)==h and len(b)==c['bytes'] and c['status']==200
    assert digest(encoded({k:x for k,x in c.items() if k!='capture_id'}))==c['capture_id']
    target=O/'coordinator/native'/h[:2]/h;immutable_write(target,b);proof[h]=dict(frozen_path=str(target),capture=c)
   for k,x in v.items():
    if k!='capture':captures(x)
 for p in (O/'coordinator/inputs/settlement_metadata').glob('*.json'):captures(load(p))
 for p in settlement.values():
  for e in p['primary_evidence']:assert e['source_sha256'] in proof
 immutable_write(O/'coordinator/settlement_source_proof.json',encoded(proof))
 summary=dict(schema='purpose-specific-readiness-registry-v1',boundary_cases_reviewed=136,retrospective_unit_arithmetic_cases=14,unit_arithmetic_source_review_cases=121,non_split_unit_ratio_not_applicable=1,hypothetical_unit_calculations=70,raw_description_windows=17021,native_labelled_recorded_pair_windows=9964,stocks=500,settlement_cases_reviewed=6,settlement_primary_sources=len(proof),raw_prices_modified=0,return_studies_admitted=0,execution_admitted=False,backtesting_admitted=False)
 queue=dict(schema='purpose-qualified-readiness-next-gates-v1',retrospective_arithmetic_cases_needing_public_unit_evidence=[cid for cid,p in app.items() if p['profiles']['retrospective_entitlement_arithmetic']['state']=='REVIEW'],economic_window_requirements=data['profiles']['profiles']['mechanical_economic_return_inputs']['missing_capability_window_counts'],return_clock_scope='Current economic profile requires complete-session path; endpoint-only contracts may differ and need separate audited preparation.',causal_only_requirements=['DECISION_TIME_INFORMATION_AVAILABILITY','CAUSAL_TRANSFORM_AND_SAMPLE_SELECTION'],settlement_cases={cid:p.get('remaining_gates',[]) for cid,p in settlement.items()},not_blanket_requirements_for_generic_retrospective_profiles=['ACTUAL_PRIVATE_HOLDER_RECORDS','PRE_EVENT_ANNOUNCEMENT_TIMESTAMPS'],economic_windows_released=0,backtesting_admitted=False)
 for name,d in [('registry.json',registry),('summary.json',summary),('settlement_cases.json',settlement),('next_review_queue.json',queue)]:immutable_write(O/'combined'/name,encoded(d))
 code=[Path(__file__),R/'src/backtests/accounting_applicability.py',R/'src/backtests/window_profile_readiness.py',R/'scripts/prepare_unit_arithmetic_receipts.py'];ch={str(p.relative_to(R)):digest(p.read_bytes()) for p in code}
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 frozen=dict(schema='accounting-window-registry-manifest-v1',input_hashes=hashes,code_hashes=ch,source_proof_hash=digest(encoded(proof)),warehouse_writes=0,backtesting_admitted=False);frozen['registry_id']=digest(encoded(frozen));immutable_write(O/'coordinator/manifest.json',encoded(frozen));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
