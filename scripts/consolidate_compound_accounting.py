"""Incremental six-case accounting evidence overlay; never touches price storage."""
import sys,json,csv,io
from pathlib import Path
from collections import defaultdict,Counter
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.accounting_gate_overlay import validate_followup,CAPABILITIES
from backtests.window_event_gates import annotate_window
O=R/'outputs/compound-accounting-20261216';C=O/'coordinator_v2';P=R/'outputs/event-window-20261216';load=lambda p:json.loads(p.read_text())

def main():
 replay='--replay' in sys.argv;roles=['three_compounds','gpil_vbl','yesbank'];packets={};hashes={};proof={}
 for role in roles:
  p=O/role/'per_case.json';body=p.read_bytes();raw=json.loads(body);hashes[role]=digest(body);immutable_write(C/'inputs'/role/p.name,body)
  for meta in sorted((O/role).glob('*.json')):
   if meta.name=='per_case.json' or not (meta.name.startswith('sources') or meta.name in ('summary.json','manifest.json')):continue
   mb=meta.read_bytes();immutable_write(C/'inputs'/role/meta.name,mb);hashes[role+'/'+meta.name]=digest(mb)
  vals=raw.values() if isinstance(raw,dict) else raw
  for packet in vals:
   if packet['case_id'] in packets:raise ValueError('Duplicate followup case')
   packets[packet['case_id']]=packet
   for e in packet.get('primary_evidence',[]):
    h=e['source_sha256'];path=Path(e['native_path']);b=path.read_bytes();assert digest(b)==h
    target=C/'native'/h[:2]/h;immutable_write(target,b);proof[h]=dict(frozen_path=str(target),bytes=len(b))
 capture_count=0
 def check_captures(value):
  nonlocal capture_count
  if isinstance(value,list):
   for item in value:check_captures(item)
  elif isinstance(value,dict):
   if isinstance(value.get('capture'),dict):
    cap=value['capture'];h=cap['sha256']
    if h in proof:
     assert cap['status']==200 and cap['bytes']==proof[h]['bytes']
     assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
     proof[h].setdefault('captures',{})[cap['capture_id']]=cap;capture_count+=1
   for k,v in value.items():
    if k!='capture':check_captures(v)
 for p in (C/'inputs').glob('*/*.json'):check_captures(load(p))
 assert all(p.get('captures') for p in proof.values())
 for name in ['event_catalog.json','results.json']:
  p=P/'combined'/name;body=p.read_bytes();hashes['parent_'+name]=digest(body);immutable_write(C/'inputs/parent'/name,body)
 original=load(P/'combined/event_catalog.json');byid={e['case_id']:e for e in original};assert len(byid)==136 and len(packets)==6 and set(packets)<=set(byid)
 assert all(p['symbol']==byid[key]['symbol'] for key,p in packets.items())
 expected={'360ONE','CGCL','BAJFINANCE','GPIL','VBL','YESBANK'};assert {p['symbol'] for p in packets.values()}==expected
 normalized={}
 for key,raw in packets.items():
  p=json.loads(json.dumps(raw));p.setdefault('verified_non_ratio_facts',{})
  if p['symbol']=='YESBANK':
   p['verified_capabilities']={k:'REVIEW' for k in CAPABILITIES};p['verified_capabilities']['declared_entitlement_basis']='NOT_APPLICABLE';p['canonical_entitlement']=None
   p['dated_facts']=[{'date':p['scheme_effective_on'],'role':'RECONSTRUCTION_EFFECTIVE'},{'date':p['actual_depository_release_on'],'role':'ACTUAL_DEPOSITORY_RELEASE_SOD'}]
   p['verified_non_ratio_facts'].update(threshold_policy_verified=p['threshold_policy_verified'],covered_threshold_units=p['covered_threshold_units'],threshold_operator=p['threshold_operator'],threshold_resolution_scope=p['threshold_resolution_scope'])
   p['capability_qualifiers']={'holder_fraction_settlement':'Final-scheme threshold verified; actual shareholder aggregate, custody/cohort and fractional implementation remain unverified.'}
  # Dated issuer reports do not certify arbitrary holder receipt or sellability.
  if p['symbol']=='GPIL' and p['verified_capabilities'].get('credit_timing')=='PASS':
   p['verified_capabilities']['credit_timing']='REVIEW';p['verified_non_ratio_facts']['issuer_reported_depository_execution_dates_verified']=True
  if p['symbol']=='BAJFINANCE' and p['verified_capabilities'].get('listing_tradability')=='PASS':
   p['verified_capabilities']['listing_tradability']='REVIEW';p['verified_non_ratio_facts']['issuer_reported_listing_date_verified']=True
  normalized[key]=p
 checked={key:validate_followup(p) for key,p in normalized.items()}
 catalog=[]
 for old in original:
  e=dict(old)
  if e['case_id'] in checked:
   p=packets[e['case_id']];v=checked[e['case_id']];e['latest_accounting_review']=v;e['canonical_entitlement']=v['canonical_entitlement'];e['declared_terms_state']=p.get('state','SOURCE_QUALIFIED_ACCOUNTING_REVIEW')
   facts={(f['date'],f['role']):f for f in e['dated_facts']}
   facts.update({(f['date'],f['role']):f for f in v['dated_facts']});e['dated_facts']=[facts[k] for k in sorted(facts)]
   # Replace only reviewed case gates. Whole-series coverage and application
   # policy remain independent; a PASS never admits an execution engine.
   e['accounting_gates']=['REVIEW_'+k.upper() for k in v['remaining_capability_reviews']]
   e['accounting_gates']+=['WHOLE_SERIES_ACTION_CALENDAR_IDENTITY_COVERAGE','APPLICABLE_HOLDER_AND_STUDY_POLICY']
   e['source_qualifications']={k:p[k] for k in ('remaining_gates','annual_notation_conflict_retained','formal_annual_report_corrigendum_located','source_hierarchy_rationale','source_conflict_resolution_scope','implemented_entitlement_conflict_unresolved') if k in p}
  catalog.append(e)
 catalog.sort(key=lambda e:e['case_id']);symbol_events=defaultdict(list)
 for e in catalog:symbol_events[e['symbol']].append(e)
 oldresults=load(P/'combined/results.json');new=[];changed=0;cachehits=0;code=[R/'src/backtests/accounting_gate_overlay.py',R/'src/backtests/window_event_gates.py',Path(__file__)];codehash=digest(encoded({str(p.relative_to(R)):digest(p.read_bytes()) for p in code}))
 for r in oldresults:
  s=r['symbol']
  if s not in expected:new.append(r);continue
  key=digest(encoded(dict(parent=r,events=symbol_events[s],code_hash=codehash)));cache=R/'data/compound_accounting_cache'/(key+'.json')
  if cache.exists():
   d=load(cache);assert d['result_hash']==digest(encoded(d['result']));nr=d['result'];cachehits+=1
  else:
   nr=dict(r,windows=[annotate_window(w,symbol_events[s]) for w in r['windows']],latest_accounting_overlay_cases=[e['case_id'] for e in symbol_events[s] if e['case_id'] in checked]);immutable_write(cache,encoded(dict(result=nr,result_hash=digest(encoded(nr)))))
  new.append(nr);changed+=nr!=r
 summary=dict(schema='compound-accounting-overlay-summary-v1',cases=6,stocks=500,changed_stock_results=changed,unaffected_stock_results_reused=500-len(expected),affected_cache_hits=cachehits,capability_pass_counts={cap:sum(p['verified_capabilities'][cap]=='PASS' for p in checked.values()) for cap in CAPABILITIES},canonical_entitlements={p['symbol']:p['canonical_entitlement'] for p in checked.values()},retained_raw_windows=sum(len(r['windows']) for r in new),retained_raw_rows=sum(r['raw_description_rows'] for r in new),economic_study_windows_released=0,backtesting_admitted=False,price_factors_applied=0)
 out=O/('cached_replay_v2' if replay else 'combined_v2');immutable_write(out/'case_results.json',encoded(packets));immutable_write(out/'checked_capabilities.json',encoded(checked));immutable_write(out/'normalized_source_scopes.json',encoded(normalized));immutable_write(out/'event_catalog.json',encoded(catalog));immutable_write(out/'results.json',encoded(new));immutable_write(out/'summary.json',encoded(summary))
 queue=dict(schema='source-qualified-accounting-next-gates-v1',cases=[dict(case_id=p['case_id'],symbol=p['symbol'],remaining_capabilities=p['remaining_capability_reviews'],qualifications=packets[p['case_id']].get('remaining_gates',[])) for p in checked.values()],shared_window_coverage_gates=['corporate_action_completeness','historical_economic_identity','exhaustive_exchange_calendar','applicable_holder_and_execution_policy'],remaining_ordinary_boundary_gates_not_in_this_six_case_review=True,economic_study_windows_released=0,backtesting_admitted=False);immutable_write(out/'next_review_queue.json',encoded(queue))
 f=io.StringIO();fields=['symbol','case_id',*CAPABILITIES,'entitlement_numerator','entitlement_denominator','capability_scopes_json','verified_non_ratio_facts_json','backtesting_admitted'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for p in sorted(checked.values(),key=lambda p:p['symbol']):
  q=p['canonical_entitlement'] or {};w.writerow(dict(symbol=p['symbol'],case_id=p['case_id'],**p['verified_capabilities'],entitlement_numerator=q.get('numerator'),entitlement_denominator=q.get('denominator'),capability_scopes_json=json.dumps(p['capability_qualifiers'],sort_keys=True),verified_non_ratio_facts_json=json.dumps(p['verified_non_ratio_facts'],sort_keys=True),backtesting_admitted=False))
 immutable_write(out/'cases.csv',f.getvalue().encode());immutable_write(C/'native_proof.json',encoded(proof))
 for p in code:immutable_write(C/'code'/p.relative_to(R),p.read_bytes())
 manifest=dict(schema='compound-accounting-incremental-manifest-v1',inputs=hashes,code_hash=codehash,native_proof_hash=digest(encoded(proof)),affected_symbols=sorted(expected),warehouse_writes=0,backtesting_admitted=False);manifest['overlay_id']=digest(encoded(manifest));immutable_write(C/'manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
