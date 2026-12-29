"""Consolidate four source chronologies and ten declared entitlement bases."""
import json,sys,csv,multiprocessing,time
from pathlib import Path
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor,as_completed
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.readiness_runner import file_hash,copy_verified
from backtests.compound_unit_rules import reconcile_declared_claims,entitlement_for_units,positive_number
O=R/'outputs/unit-followup-20261216';PARENT=R/'outputs/unit-boundaries-20261216';BASE=R/'outputs/universe-readiness-20261215';load=lambda p:json.loads(p.read_text())


def compound_result(packet,original):
 terms=packet['event_terms'];basis=packet['entitlement_basis'];source_hashes=sorted({p['source_sha256'] for p in packet['primary_evidence']});t=dict(old_face=terms['old_face_value_inr'],new_face=terms['new_face_value_inr'],bonus_numerator=terms['bonus_numerator'],bonus_denominator=terms['bonus_denominator'])
 if basis=='POST_SPLIT':mode='POST_SPLIT_UNITS'
 elif basis=='PRE_SPLIT':
  fv=packet.get('bonus_share_face_value_inr',terms.get('bonus_share_face_value_inr'))
  if fv is None:mode='UNKNOWN'
  elif positive_number(fv)==positive_number(t['old_face']):mode='OLD_UNITS_OLD_FACE_THEN_SPLIT'
  elif positive_number(fv)==positive_number(t['new_face']):mode='OLD_UNITS_NEW_FACE_ALLOTMENT'
  else:mode='UNKNOWN'
 else:mode='UNKNOWN'
 claims=[dict(explicit_terms=t,entitlement_basis=mode,basis_verified=bool(packet['basis_verified']),implementation_verified=bool(packet['implementation_verified']),source_hashes=source_hashes)]
 # Compare literal parsed API terms to implemented issuer terms, never to prices.
 api_terms=[x for e in original['unit_event_candidates'] for x in e['explicit_terms']]
 splits={(positive_number(x['old_face_value_inr']),positive_number(x['new_face_value_inr'])) for x in api_terms if x['kind']=='split'};bonuses={Fraction(x['declared_bonus_units'],x['existing_units']) for x in api_terms if x['kind']=='bonus'}
 api_agrees=splits=={(positive_number(t['old_face']),positive_number(t['new_face']))} and bonuses=={positive_number(t['bonus_numerator'])/positive_number(t['bonus_denominator'])}
 if packet.get('source_ratio_conflict') or 'CONFLICT' in packet.get('status',''):
  state='REVIEW_PRIMARY_RATIO_CONFLICT';rule=None;reason='Conflicting primary ratio notation retained; no canonical multiplier selected'
 elif not api_agrees:
  state='REVIEW_API_ISSUER_TERM_DISAGREEMENT';rule=None;reason='Literal API and issuer declarations differ'
 else:
  checked=reconcile_declared_claims(claims);state=checked['state'];rule=checked['canonical_rule'];reason=checked['reason']
 fixtures=[entitlement_for_units(q,rule) for q in [0,1,2,7,100]] if rule else []
 return dict(schema='compound-unit-followup-v1',case_id=packet['case_id'],symbol=packet['symbol'],state=state,canonical_rule=rule,reason=reason,declared_basis=mode,api_issuer_terms_agree=api_agrees,whole_old_unit_fixtures=fixtures,source_packet=packet,original_event_evidence=original,holding_scope='Eligible fully paid ordinary whole old units under source terms; other cohorts and settlement timing remain gated',price_factors_applied=False,backtesting_admitted=False)


def timing_result(packet):
 if not packet['timing_fact_review_resolved'] or packet['chronology_state']!='PUBLISHED_EVENT_AND_NATIVE_LABEL_TIMELINES_VERIFIED':raise ValueError('Timing chronology not verified')
 if packet['diagnostics']['acceptance_uses_price_ratio'] or packet['source_dates_shifted'] or packet['identifier_fields_backfilled']:raise ValueError('Unsupported timing inference')
 rows=packet['native_timeline'];assert all(r['native_quote_verified'] for r in rows)
 old=packet['original_case']['old_isin'];new=packet['original_case']['new_isin'];ex=packet['published_ex_date'];first=packet['first_new_native_date']
 after=[r for r in rows if ex<=r['session']<first];assert len(after)==2 and all(r['raw_isin']==old for r in after)
 assert next(r for r in rows if r['session']==first)['raw_isin']==new
 return dict(schema='unit-timing-followup-v1',case_id=packet['case_id'],symbol=packet['symbol'],state='PUBLISHED_EVENT_AND_NATIVE_LABEL_CHRONOLOGY_VERIFIED',published_ex_date=ex,last_old_native_date=packet['last_old_native_date'],first_new_native_date=first,old_label_observed_sessions_on_or_after_ex_date=2,source_packet=packet,economic_continuity_certified=False,source_dates_shifted=False,price_factors_applied=False,backtesting_admitted=False)


def job(args):
 kind,packet,original,ch=args;key=digest(encoded(dict(kind=kind,packet=packet,original=original,code_hash=ch)));cache=R/'data/unit_followup_cache'/(key+'.json')
 if cache.exists():
  d=load(cache)
  if d['key']!=key or d['hash']!=digest(encoded(d['result'])):raise ValueError('Changed followup cache')
  return dict(case_id=packet['case_id'],kind=kind,cache_hit=True,result=d['result'])
 result=timing_result(packet) if kind=='timing' else compound_result(packet,original);immutable_write(cache,encoded(dict(key=key,hash=digest(encoded(result)),result=result)));return dict(case_id=packet['case_id'],kind=kind,cache_hit=False,result=result)


def main():
 replay='--replay' in sys.argv;old=load(PARENT/'combined/next_review_queue.json');originals={r['case_id']:r for r in old['compound_sequence_cases']};expected_timing={r['case_id'] for r in old['timing_cases']}
 roles={role:load(O/role/'per_case.json') for role in ['timing','compound_a','compound_b']};timing={p['case_id']:p for p in roles['timing'].values()};compound={p['case_id']:p for role in ['compound_a','compound_b'] for p in roles[role].values()}
 assert set(timing)==expected_timing and set(compound)==set(originals) and len(compound)==10
 manifest=load(BASE/'snapshot/manifest.json');assert file_hash(manifest['database_path'])==manifest['database_sha256']
 proof={};files={}
 for role in roles:
  for name in ['per_case.json','summary.json']:
   p=O/role/name;immutable_write(O/'coordinator/inputs'/role/name,p.read_bytes());files[str(p)]=file_hash(p)
  for src in load(O/role/'summary.json')['sources']:
   cap=src['capture'];sha=cap['sha256'];path=Path(src.get('native_path') or src['path']);target=O/'coordinator/native'/sha[:2]/sha
   assert cap['status']==200 and digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id'];copy_verified(path,target,sha,cap['bytes']);proof[sha]=dict(capture=cap,frozen_path=str(target),role=src.get('role'))
 for packet in compound.values():
  for evidence in packet['primary_evidence']:
   sha=evidence['source_sha256'];assert sha in proof and Path(proof[sha]['frozen_path']).read_bytes().startswith(b'%PDF-')
 immutable_write(O/'coordinator/native_proof.json',encoded(proof))
 # Parent event evidence is frozen too; do not depend on moving current labels.
 immutable_write(O/'coordinator/inputs/parent_review_queue.json',encoded(old));files[str(PARENT/'combined/next_review_queue.json')]=file_hash(PARENT/'combined/next_review_queue.json')
 code=[R/'src/backtests'/n for n in ['compound_unit_rules.py','timing_unit_evidence.py','data_store.py','readiness_runner.py']]+[Path(__file__)]
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 ch=digest(encoded({str(p.relative_to(R)):file_hash(p) for p in code}));frozen=dict(schema='timing-compound-followup-manifest-v1',base_snapshot_id=manifest['snapshot_id'],parent_case_reconciliation_id=load(PARENT/'manifest.json')['reconciliation_id'],input_hashes=files,native_proof_hash=file_hash(O/'coordinator/native_proof.json'),code_hash=ch,cases=14,workers=4,prices_changed=False,backtesting_admitted=False);frozen['followup_id']=digest(encoded(frozen));immutable_write(O/'coordinator/manifest.json',encoded(frozen))
 jobs=[('timing',p,None,ch) for p in timing.values()]+[('compound',p,originals[p['case_id']],ch) for p in compound.values()];results=[];started=time.monotonic()
 with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork')) as pool:
  for f in as_completed([pool.submit(job,j) for j in jobs]):results.append(f.result())
 results.sort(key=lambda x:x['case_id']);rs=[r['result'] for r in results];from collections import Counter
 summary=dict(schema='unit-followup-summary-v1',followup_id=frozen['followup_id'],cases=14,timing_cases=4,compound_cases=10,workers=4,elapsed_seconds=round(time.monotonic()-started,3),cache_hits=sum(r['cache_hit'] for r in results),states=dict(Counter(r['state'] for r in rs)),timing_chronologies_verified=sum(r['state']=='PUBLISHED_EVENT_AND_NATIVE_LABEL_CHRONOLOGY_VERIFIED' for r in rs),declared_entitlement_rules_verified=sum(r['state']=='DECLARED_ENTITLEMENT_RULE_VERIFIED' for r in rs),primary_ratio_conflicts=sum(r['state']=='REVIEW_PRIMARY_RATIO_CONFLICT' for r in rs),known_answer_quantity_checks=sum(len(r.get('whole_old_unit_fixtures',[])) for r in rs),price_factors_applied=0,backtesting_admitted=False)
 assert summary['timing_chronologies_verified']==4 and summary['declared_entitlement_rules_verified']==9 and summary['primary_ratio_conflicts']==1
 out=O/('cached_replay' if replay else 'combined');immutable_write(out/'results.json',encoded(results));immutable_write(out/'summary.json',encoded(summary))
 queue=dict(schema='post-timing-compound-review-queue-v1',timing_fact_cases_remaining=[],compound_source_conflicts=[r for r in rs if r['state']=='REVIEW_PRIMARY_RATIO_CONFLICT'],reconstruction_accounting_cases=old['reconstruction_accounting_cases'],previously_matched_37_boundary_terms_review_pending=True,settlement_credit_listing_constraints_remain=True,full_history_economic_continuity_certified=False,backtesting_admitted=False);immutable_write(out/'next_review_queue.json',encoded(queue))
 from io import StringIO
 f=StringIO();w=csv.DictWriter(f,fieldnames=['symbol','kind','state','declared_basis','total_new_units_per_eligible_old_unit','published_ex_date','first_new_native_date','price_factors_applied','backtesting_admitted']);w.writeheader()
 for item in results:
  r=item['result'];q=(r.get('canonical_rule') or {}).get('declared_total_units_per_old_unit');w.writerow(dict(symbol=r['symbol'],kind=item['kind'],state=r['state'],declared_basis=r.get('declared_basis'),total_new_units_per_eligible_old_unit=(str(q['numerator'])+'/'+str(q['denominator'])) if q else '',published_ex_date=r.get('published_ex_date',''),first_new_native_date=r.get('first_new_native_date',''),price_factors_applied=False,backtesting_admitted=False))
 immutable_write(out/'cases.csv',f.getvalue().encode());print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
