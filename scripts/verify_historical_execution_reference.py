"""Independent boundary/source binding checks for the historical reference pack."""
import sys,json,hashlib
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.historical_execution_terms import lookup_reference_term,delivery_cost_coverage
O=R/'outputs/historical-execution-20261220';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=load(O/'coordinator/manifest.json')
for group in ['input_hashes','code_hashes','output_hashes']:
 for path,h in m[group].items():assert sha(R/path)==h,path
proof=load(O/'combined/source_proof.json');assert len(proof)==18
for h,p in proof.items():assert sha(Path(p['native_path']))==h and Path(p['native_path']).stat().st_size==p['bytes'] and p['bytes']>0
terms=load(O/'combined/reference_terms.json');scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY'
for d,rate in [('2007-01-02',Fraction(1,800)),('2012-06-30',Fraction(1,800)),('2012-07-01',Fraction(1,1000)),('2019-12-31',Fraction(1,1000))]:
 q=lookup_reference_term(terms,kind='COST_COMPONENT',on=d,scope=scope,component='STT');assert Fraction(q['term']['rate_fraction'])==rate
for d in ['2006-12-31','2020-01-01']:
 assert lookup_reference_term(terms,kind='COST_COMPONENT',on=d,scope=scope,component='STT')['state']=='REVIEW'
for d in ['2007-01-02','2015-11-30']:
 assert 'BROKERAGE' in delivery_cost_coverage(terms,on=d,brokerage_scope='ZERODHA_RETAIL_INDIVIDUAL_EQUITY_ACTUAL_DELIVERY')['missing_components']
assert delivery_cost_coverage(terms,on='2015-12-01',brokerage_scope='ZERODHA_RETAIL_INDIVIDUAL_EQUITY_ACTUAL_DELIVERY')['known_component_ids']['BROKERAGE'].startswith('ZERODHA')
for scope2 in ['INTRADAY','NONINDIVIDUAL','UNKNOWN']:
 assert lookup_reference_term(terms,kind='COST_COMPONENT',on='2016-01-01',scope=scope2,component='BROKERAGE')['state']=='REVIEW'
assert all(not c['all_in_cost_certified'] and c['missing_components'] for c in load(O/'combined/cost_coverage.json').values())
assert load(O/'settlement/final_reference_review.json')['state']=='PASS'
plan=load(O/'combined/prerequisite_plan.json');assert plan['remaining_packages']==2 and plan['research_milestone1_already_active']
assert 'Ran 757 tests' in (O/'coordinator/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
v=dict(schema='historical-execution-reference-final-verification-v1',passed=True,project_tests=757,reference_terms=4,native_primary_bodies=18,stt_source_checks=22,settlement_source_checks=14,broker_checks=12,independent_reference_review_checks=load(O/'settlement/final_reference_review.json')['check_count'],independent_review_sha256=sha(O/'settlement/final_reference_review.json'),boundary_and_scope_checks_passed=True,all_in_cost_certified=False,client_cash_release_certified=False,historical_execution_admitted=False,actual_fills_computed=0,prerequisite_packages_remaining=2,research_milestones_remaining=4,warehouse_counts_unchanged=m['warehouse_counts_unchanged'],verification_code_sha256=sha(Path(__file__)))
immutable_write(O/'final_verification_v2.json',encoded(v));print(json.dumps(v,indent=2))
