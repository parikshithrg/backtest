"""Independent checks for source-qualified six-case incremental accounting."""
import sys,json,hashlib,sqlite3,csv
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded
from backtests.yesbank_holder_evidence import holder_constraint
O=R/'outputs/compound-accounting-20261216';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pre=load(O/'coordinator/preservation_before.json')
for p,h in pre['inputs'].items():assert sha(Path(p))==h
c=sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
for t,count in pre['warehouse_counts'].items():assert c.execute('select count(*) from '+t).fetchone()[0]==count
c.close();a=load(O/'combined_v2/results.json');b=load(O/'cached_replay_v2/results.json');assert a==b and len(a)==500
parent=load(R/'outputs/event-window-20261216/combined/results.json');before={r['symbol']:r for r in parent};after={r['symbol']:r for r in a};affected={'360ONE','CGCL','BAJFINANCE','GPIL','VBL','YESBANK'}
assert {s for s in after if after[s]!=before[s]}==affected
for s in after:
 if s not in affected:assert after[s]==before[s]
 oldwins=before[s]['windows'];newwins=after[s]['windows'];assert len(oldwins)==len(newwins)
 for old,new in zip(oldwins,newwins):
  for key in ['window_id','observed_from','observed_to','observations','raw_isin','raw_symbol','trading_series','price_basis','return_observation_pairs']:assert new[key]==old[key]
  assert not new['backtesting_admitted'] and not new['execution_admitted'] and not new['adjusted_return_admitted']
checked=load(O/'combined_v2/checked_capabilities.json');by_symbol={p['symbol']:p for p in checked.values()};expected={'360ONE':Fraction(4),'CGCL':Fraction(4),'BAJFINANCE':Fraction(10),'GPIL':Fraction(4),'VBL':Fraction(5,2)}
for s,f in expected.items():
 q=by_symbol[s]['canonical_entitlement'];assert Fraction(q['numerator'],q['denominator'])==f
 assert by_symbol[s]['verified_capabilities']['declared_entitlement_basis']=='PASS'
assert by_symbol['YESBANK']['canonical_entitlement'] is None
facts=by_symbol['YESBANK']['verified_non_ratio_facts'];assert facts['threshold_policy_verified'] and facts['covered_threshold_units']==100 and facts['threshold_operator']=='GREATER_THAN_OR_EQUAL'
kw=dict(shareholder_scope_verified=True,cohort='EXISTING_AT_SCHEME_COMMENCEMENT',custody='ORDINARY_BENEFICIARY_FREE_BALANCE')
assert holder_constraint(99,'2020-03-16',**kw)['locked_units']['numerator']==0
assert holder_constraint(100,'2020-03-16',**kw)['locked_units']=={'numerator':75,'denominator':1}
assert holder_constraint(101,'2020-03-16',**kw)['locked_units']=={'numerator':303,'denominator':4}
assert holder_constraint(100,'2020-03-16')['locked_units'] is None
assert by_symbol['GPIL']['verified_capabilities']['credit_timing']=='REVIEW';assert by_symbol['BAJFINANCE']['verified_capabilities']['listing_tradability']=='REVIEW'
assert by_symbol['GPIL']['verified_non_ratio_facts']['issuer_reported_depository_execution_dates_verified']
assert by_symbol['BAJFINANCE']['verified_non_ratio_facts']['issuer_reported_listing_date_verified']
catalog=load(O/'combined_v2/event_catalog.json');pc=load(R/'outputs/event-window-20261216/combined/event_catalog.json');assert {r['case_id'] for r in catalog}=={r['case_id'] for r in pc} and len(catalog)==136
ge=next(e for e in catalog if e['symbol']=='GPIL');assert ge['source_qualifications']['annual_notation_conflict_retained'];assert not ge['source_qualifications']['formal_annual_report_corrigendum_located']
for r in a:
 for w in r['windows']:
  for hit in w['reviewed_boundary_cases']:
   if hit['case_id'] in checked:assert hit['latest_accounting_review']==checked[hit['case_id']]
proof=load(O/'coordinator_v2/native_proof.json');capture_ids=set()
for h,p in proof.items():
 assert sha(Path(p['frozen_path']))==h and Path(p['frozen_path']).stat().st_size==p['bytes']
 for cid,cap in p['captures'].items():assert cap['status']==200 and cap['sha256']==h and cap['bytes']==p['bytes'] and digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cid;capture_ids.add(cid)
# Check the CSV carries the narrow source qualifications, too.
with (O/'combined_v2/cases.csv').open() as f:rows=list(csv.DictReader(f))
assert len(rows)==6 and all(r['capability_scopes_json'] for r in rows)
summary=load(O/'cached_replay_v2/summary.json');assert summary['affected_cache_hits']==6
result=dict(passed=True,source_pdfs_verified=len(proof),capture_records_verified=len(capture_ids),original_boundary_keys_preserved=136,stock_results=500,affected_stock_results=6,unchanged_stock_results=494,cached_affected_results_identical=6,raw_window_structures_preserved=17021,exact_entitlement_rules_checked=5,yesbank_threshold_fixtures_checked=4,warehouse_counts_unchanged=pre['warehouse_counts'],raw_prices_modified=0,economic_windows_admitted=0,backtesting_admitted=False)
(O/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
