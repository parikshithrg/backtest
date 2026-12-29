"""Freeze reference rules and gaps, not historical execution rates or release dates."""
import sys,json,hashlib,sqlite3
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.historical_execution_terms import validate_reference_terms,delivery_cost_coverage,lookup_reference_term
O=R/'outputs/historical-execution-20261220';P=R/'outputs/execution-handoff-20261219';D=R/'outputs/daily-close-20261217';load=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def preserve():
 for path,h in load(P/'audit_seal.json')['artifact_hashes'].items():assert sha(R/path)==h,path
 pre=load(D/'coordinator/preservation_before.json')
 for path,h in pre['inputs'].items():assert sha(path)==h,path
 with sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
  for table,n in pre['warehouse_counts'].items():assert db.execute('select count(*) from '+table).fetchone()[0]==n
 return pre['warehouse_counts']
def sources():
 proof={}
 for folder in ['stt','settlement','brokerage']:
  group=load(O/folder/'source_proof.json')
  for h,p in group.items():
   assert sha(p['native_path'])==h and Path(p['native_path']).stat().st_size==p['bytes'] and p['bytes']>0
   cap=p['capture'];assert cap['sha256']==h and cap['bytes']==p['bytes'] and cap['status']==200 and cap['url']
   cid=cap.get('capture_id',p.get('capture_id'))
   if cid:assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cid
   if h in proof:assert proof[h]['bytes']==p['bytes']
   proof[h]=p
 return proof
def main():
 with ThreadPoolExecutor(max_workers=2) as workers:
  a=workers.submit(preserve);b=workers.submit(sources);counts=a.result();proof=b.result()
 assert len(proof)==18
 stt=load(O/'stt/report.json');settlement=load(O/'settlement/report.json');broker=load(O/'brokerage/report.json')
 assert all(x['state']=='PASS' for x in [stt,settlement,broker])
 terms=[]
 for i,t in enumerate(stt['intervals']):
  q=t['rate_fraction'];rate=['0.00125','0.001'][i];assert Fraction(rate)==Fraction(q['numerator'],q['denominator'])
  terms.append(dict(id='DELIVERY_COMPANY_STT_'+str(i+1),kind='COST_COMPONENT',component='STT',scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY',state='SOURCE_SUPPORTED_REFERENCE',valid_from=t['valid_from'],valid_through=t['valid_through'],basis='TURNOVER',rate_fraction=rate,sides=t['sides'],references=t['references']))
 terms.append(broker['reference_term'])
 keys=['sebi_2003_cir19','nse_ismr2004','nse_2008_procedure','sebi_t1_2021']
 refs=[dict(source_sha256=settlement['sources'][k]['sha256'],locator={'sebi_2003_cir19':'Circular19of2003 introduction/effective1Apr2003','nse_ismr2004':'PDF136/printed122 Table5-1 workingdaydefinition','nse_2008_procedure':'NormalEQsettlementtypeN; periodicclearingcalendars','sebi_t1_2021':'PDF2 paragraph8: lateroptionalT1effective2022'}[k]) for k in keys]
 terms.append(dict(id='NSE_EQ_BASE_T2_REFERENCE',kind='SETTLEMENT_REGIME',scope='NSE_EQ_NORMAL_ROLLING',state='SOURCE_SUPPORTED_REFERENCE',valid_from='2007-01-01',valid_through='2019-12-31',cycle='T_PLUS_2_CLEARING_WORKING_DAYS',client_cash_release_certified=False,references=refs))
 validate_reference_terms(terms)
 assert all(ref['source_sha256'] in proof for t in terms for ref in t['references'])
 immutable_write(O/'combined/reference_terms.json',encoded(terms));immutable_write(O/'combined/source_proof.json',encoded(proof))
 coverage={d:delivery_cost_coverage(terms,on=d,brokerage_scope='ZERODHA_RETAIL_INDIVIDUAL_EQUITY_ACTUAL_DELIVERY') for d in ['2007-01-02','2012-06-30','2012-07-01','2015-11-30','2015-12-01','2019-12-31']}
 assert all(not v['all_in_cost_certified'] for v in coverage.values())
 assert 'BROKERAGE' in coverage['2015-11-30']['missing_components'] and 'BROKERAGE' not in coverage['2015-12-01']['missing_components']
 immutable_write(O/'combined/cost_coverage.json',encoded(coverage))
 plan=dict(schema='baseline-prerequisite-work-packages-v1',count_unit='bounded work packages, not turns/requests or percentages of effort',research_milestone1_already_active=True,before_baseline_package_total=3,completed_packages=1,remaining_packages=2,packages=[dict(id=1,name='Source-qualified historical rule evidence and unresolved-assumption inventory',state='COMPLETE_REFERENCE_PACK_ONLY'),dict(id=2,name='Integrate bounded execution terms and predeclared uncertainty scenarios',state='PENDING',includes=['remainingfee/tick/clearing-calendar/delivery/liquidityterms or explicitlylabelled modelscenarios','delivery/intradayclassification andaggregation/rounding','LOWsourceconflict/scenario andconditionalinformationhandling']),dict(id=3,name='Independent admission audit and frozen baseline input contract',state='PENDING',must_not_promote='Unverified assumptions into strict historical certification')],research_milestones_remaining=4,collection_milestones_remaining=0,collection_denominator=4,collection_percent_remaining_by_count=0,backtesting_admitted=False)
 immutable_write(O/'combined/prerequisite_plan.json',encoded(plan))
 summary=dict(schema='historical-execution-reference-pack-v1',state='SOURCE_QUALIFIED_REFERENCE_PACK_COMPLETE_EXECUTION_REVIEW',source_bodies=len(proof),reference_terms=len(terms),delivery_stt_intervals=2,brokerage_component_intervals=1,base_settlement_regimes=1,all_in_cost_certified=False,client_cash_release_certified=False,historical_tick_schedule_certified=False,historical_information_certified=False,actual_fills_computed=0,backtesting_admitted=False,prerequisite_packages_remaining=2,research_milestones_remaining=4,warehouse_counts_unchanged=counts)
 immutable_write(O/'combined/summary.json',encoded(summary))
 code=[Path(__file__),R/'scripts/build_historical_brokerage_reference.py',R/'scripts/capture_historical_brokerage.py',R/'src/backtests/historical_execution_terms.py',R/'tests/test_historical_execution_terms.py']
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 inputs=[P/'audit_seal.json',P/'input_registry.json']+[O/f/'report.json' for f in ['stt','settlement','brokerage']]
 manifest=dict(schema='historical-execution-reference-manifest-v1',input_hashes={str(p.relative_to(R)):sha(p) for p in inputs},code_hashes={str(p.relative_to(R)):sha(p) for p in code},output_hashes={str(p.relative_to(R)):sha(p) for p in (O/'combined').iterdir()},source_bodies=18,warehouse_counts_unchanged=counts,warehouse_writes=0,actual_fills_computed=0)
 immutable_write(O/'coordinator/manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
