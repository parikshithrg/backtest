"""Freeze event review evidence and annotate already-partitioned raw windows."""
import sys,json,csv,io
from pathlib import Path
from collections import defaultdict,Counter
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.window_event_gates import annotate_window
from backtests.special_event_gates import reconstruction_inventory
O=R/'outputs/event-window-20261216';load=lambda p:json.loads(p.read_text())

def main():
 paths={
 'original_136':R/'outputs/bulk-evidence-20261215/combined_v2/isin_change_reconciliation.json',
 'prior_99':R/'outputs/unit-boundaries-20261216/combined/results.json',
 'prior_14':R/'outputs/unit-followup-20261216/combined/results.json',
 'matched_37':O/'matched_terms/per_case.json',
 'windows':O/'windows/combined/results.json',
 'window_manifest':O/'windows/manifest.json',
 'release_source':O/'special_accounting/new_sources.json'}
 data={};hashes={}
 for role,p in paths.items():
  body=p.read_bytes();data[role]=json.loads(body);hashes[role]=digest(body);immutable_write(O/'coordinator/inputs'/role/p.name,body)
 prior={x['case_id']:x['result'] for x in data['prior_99']};follow={x['case_id']:x['result'] for x in data['prior_14']};matched=data['matched_37'];keys=lambda c:'|'.join(c[k] for k in ('symbol','old_isin','new_isin','new_native_date'))
 assert len(prior)==99 and len(matched)==37 and not set(prior)&set(matched)
 assert {keys(c) for c in data['original_136']}==set(prior)|set(matched)
 sources=[]
 for s in data['release_source']:
  cap=s['capture'];h=cap['sha256'];p=Path(s['native_path']);body=p.read_bytes();assert digest(body)==h and len(body)==cap['bytes'] and body.startswith(b'%PDF-') and cap['status']==200
  assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
  target=O/'coordinator/native'/h[:2]/h;immutable_write(target,body);sources.append(dict(s,frozen_path=str(target)))
 special=dict(schema='special-accounting-evidence-v1',YESBANK=dict(scheme_effective='2020-03-13',new_native_isin_dealing='2020-03-16',actual_release='2023-03-13',release_stage='START_OF_DAY',release_source_sha256=sources[0]['capture']['sha256'],release_source_pdf_page=1,lockin_fraction={'numerator':3,'denominator':4},holder_cohort_check='REVIEW',threshold_boundary_not_automatically_applied=True,threshold_notation_conflict={'notice_page1':'less than 100 exempt','notice_page2':'more than 100 covered','exactly_100':'REVIEW until authoritative cohort resolution'},holder_aggregation_and_rounding_check='REVIEW',contemporaneous_knowledge_check='REVIEW',ordinary_split_factor=None,backtesting_admitted=False),GPIL=dict(state='REVIEW_PRIMARY_RATIO_CONFLICT',canonical_entitlement=None,prior_evidence_unchanged=True,backtesting_admitted=False),sources=sources)
 immutable_write(O/'special_accounting/results.json',encoded(special))
 fixtures=[reconstruction_inventory(q,d,covered_cohort_verified=covered) for q,d,covered in [(200,'2020-03-12',False),(200,'2020-03-16',True),(101,'2020-03-16',True),(100,'2020-03-16',False),(200,'2023-03-12',False),(200,'2023-03-13',False)]];immutable_write(O/'special_accounting/fixtures.json',encoded(fixtures))
 catalog=[]
 generic=['PRIMARY_IMPLEMENTATION_OR_COVERED_HOLDER_EVIDENCE','ALLOTMENT_CREDIT_LISTING_TRADABILITY','HISTORICAL_KNOWLEDGE_TIME','FRACTIONAL_SETTLEMENT_IF_APPLICABLE']
 for c in data['original_136']:
  caseid=keys(c);base=matched.get(caseid) or prior[caseid];f=follow.get(caseid);dates=[]
  if caseid in matched:exdates=sorted({e['ex_date'] for e in base['event_records']})
  else:exdates=base.get('source_event_dates',[])
  dates.extend(dict(date=d,role='PUBLISHED_EX_DATE') for d in exdates)
  dates += [dict(date=c['previous_native_date'],role='LAST_OLD_NATIVE_LABEL'),dict(date=c['new_native_date'],role='FIRST_NEW_NATIVE_LABEL')]
  state=base['state'];canonical=None;gates=list(generic);restrictions=[]
  if f:
   state=f['state'];rule=f.get('canonical_rule');canonical=rule['declared_total_units_per_old_unit'] if rule else None
   if f.get('published_ex_date') and f['published_ex_date'] not in exdates:dates.append(dict(date=f['published_ex_date'],role='PUBLISHED_EX_DATE'))
   if state=='REVIEW_PRIMARY_RATIO_CONFLICT':gates.insert(0,'CONFLICTING_PRIMARY_BONUS_RATIO')
  if base.get('compound_sequence_requires_primary_basis'):gates.insert(0,'COMPOUND_BONUS_DENOMINATION_UNVERIFIED')
  if base.get('whole_old_unit_fraction_possible'):gates.insert(0,'FRACTIONAL_SPLIT_ENTITLEMENT_NO_SETTLEMENT_RULE')
  if c['symbol']=='YESBANK':
   gates=['HOLDER_COHORT_AND_THRESHOLD','HOLDER_AGGREGATION_AND_ROUNDING','HISTORICAL_KNOWLEDGE_TIME'];restrictions=[{'from':'2020-03-13','to':'2023-03-12','gate':'COVERED_HOLDER_LOCKIN_COHORT_REVIEW'}]
   dates.extend([dict(date='2020-03-13',role='RECONSTRUCTION_EFFECTIVE'),dict(date='2023-03-13',role='ACTUAL_DEPOSITORY_RELEASE_SOD')]);state='IDENTIFIER_AND_ACTUAL_RELEASE_TIMELINE_VERIFIED_HOLDER_ACCOUNTING_REVIEW'
  catalog.append(dict(case_id=caseid,symbol=c['symbol'],original_case=c,declared_terms_state=state,canonical_entitlement=canonical,native_boundary_span={'from':c['previous_native_date'],'to':c['new_native_date']},dated_facts=sorted(dates,key=lambda x:(x['date'],x['role'])),restriction_spans=restrictions,accounting_gates=gates,price_factors_applied=False,backtesting_admitted=False))
 catalog.sort(key=lambda c:c['case_id']);immutable_write(O/'combined/event_catalog.json',encoded(catalog));by_symbol=defaultdict(list)
 for e in catalog:by_symbol[e['symbol']].append(e)
 results=[];all_windows=[]
 for item in data['windows']:
  b=item['result'];windows=[annotate_window(w,by_symbol[b['symbol']]) for w in b['windows']]
  r=dict(symbol=b['symbol'],windows=windows,raw_description_rows=b['structurally_selected_rows'],economic_study_windows=[],backtesting_admitted=False);results.append(r);all_windows.extend(windows)
 immutable_write(O/'combined/results.json',encoded(results))
 summary=dict(schema='event-window-consolidation-v1',stocks=len(results),original_boundary_cases=len(catalog),previously_matched_terms_checked=37,additional_compound_basis_reviews=[e['symbol'] for e in catalog if 'COMPOUND_BONUS_DENOMINATION_UNVERIFIED' in e['accounting_gates']],prior_verified_compound_rules=sum(e['canonical_entitlement'] is not None for e in catalog),primary_ratio_conflicts=['GPIL'],raw_descriptive_windows=len(all_windows),windows_intersecting_reviewed_boundaries=sum(bool(w['reviewed_boundary_case_count']) for w in all_windows),raw_description_rows=sum(r['raw_description_rows'] for r in results),verified_economic_study_windows=0,backtesting_admitted=False,price_factors_applied=0,parallel_workstreams_completed_before_agent_limit=['37-boundary evidence'],root_completed_remaining=True)
 immutable_write(O/'combined/summary.json',encoded(summary))
 code=[Path(__file__),R/'src/backtests/window_event_gates.py',R/'src/backtests/special_event_gates.py'];ch={str(p.relative_to(R)):digest(p.read_bytes()) for p in code}
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 frozen=dict(input_hashes=hashes,code_hashes=ch,prior_boundary_cases=136,new_warehouse_writes=0,backtesting_admitted=False);frozen['consolidation_id']=digest(encoded(frozen));immutable_write(O/'coordinator/manifest.json',encoded(frozen))
 f=io.StringIO();fields=['symbol','window_id','observed_from','observed_to','observations','raw_isin','reviewed_boundary_case_count','raw_description','economic_return_study','backtesting_admitted'];writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
 for w in all_windows:writer.writerow({**{k:w[k] for k in fields if k in w},'raw_description':w['capabilities']['raw_observation_description'],'economic_return_study':'REVIEW'})
 immutable_write(O/'combined/windows.csv',f.getvalue().encode());print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
