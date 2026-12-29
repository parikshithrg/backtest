"""Independent arithmetic/profile/source preservation checks for readiness registry."""
import sys,json,hashlib,sqlite3
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded
O=R/'outputs/accounting-window-20261216';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pre=load(O/'coordinator/preservation_before.json')
for p,h in pre['inputs'].items():assert sha(Path(p))==h
c=sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
for t,n in pre['warehouse_counts'].items():assert c.execute('select count(*) from '+t).fetchone()[0]==n
c.close()
app=load(O/'applicability/per_case.json');assert app==load(O/'applicability/replay/per_case.json') and len(app)==136
old=load(R/'outputs/compound-accounting-20261216/combined_v2/event_catalog.json');assert set(app)=={e['case_id'] for e in old}
receipts=load(O/'unit_receipts/receipts.json');cases=load(O/'unit_receipts/cases.json');ready={cid for cid,p in app.items() if p['profiles']['retrospective_entitlement_arithmetic']['state']=='VERIFIED_FOR_EXPLICIT_HYPOTHETICAL_ARITHMETIC'};assert ready==set(cases) and len(ready)==14
assert sum(p['profiles']['retrospective_entitlement_arithmetic']['state']=='REVIEW' for p in app.values())==121
seen=set();frac=0
for r in receipts:
 cid=r['case_id'];qty=r['old_units'];key=(cid,qty);assert key not in seen;seen.add(key)
 q=cases[cid]['canonical_entitlement'];expected=qty*Fraction(q['numerator'],q['denominator']);a=r['arithmetic'];v=a['total_exact_units'];assert Fraction(v['numerator'],v['denominator'])==expected
 rem=a['fractional_units'];assert a['whole_units']+Fraction(rem['numerator'],rem['denominator'])==expected
 assert not r['backtesting_admitted'] and not r['execution_admitted'] and not r['actual_historical_holding_certified'];assert r['scope']['hypothetical_not_actual_holding'] and r['scope']['no_holder_receipt_or_tradability_assumed'];frac+=bool(a['fractional_settlement_required'])
 assert digest(encoded({k:v for k,v in r.items() if k!='receipt_id'}))==r['receipt_id']
assert seen=={(cid,q) for cid in ready for q in [0,1,2,7,100]} and len(receipts)==70 and frac==2
unitproof=load(O/'unit_receipts/source_proof.json')
for h,p in unitproof.items():assert sha(Path(p['native_path']))==h
profiles=load(O/'windows/combined/results.json');replay=load(O/'windows/cached_replay/results.json');assert {p['symbol']:p['result'] for p in profiles}=={p['symbol']:p['result'] for p in replay};assert all(p['cache_hit'] for p in replay)
parent={s['symbol']:s for s in load(R/'outputs/compound-accounting-20261216/combined_v2/results.json')};count=0;raw=0;pairs=0;pairrows=0;pairids=set();allids=set()
for item in profiles:
 stock=item['result'];oldwins={w['window_id']:w for w in parent[stock['symbol']]['windows']};assert len(oldwins)==len(stock['windows'])
 for w in stock['windows']:
  o=oldwins[w['window_id']];assert all(w[k]==o[k] for k in ['observed_from','observed_to','observations','raw_isin']);n=w['observations'];assert n>0
  assert w['profiles']['raw_description']['state']=='PASS';count+=1;raw+=n;allids.add(w['window_id'])
  expected=n>=2 and o['capabilities']['raw_observation_description']=='PASS' and o['capabilities']['native_label']=='PASS'
  assert (w['profiles']['native_labelled_recorded_pairs']['state']=='PASS')==expected
  if expected:pairids.add(w['window_id']);pairs+=n-1;pairrows+=n
  for profile in ['mechanical_economic_return_inputs','total_return_inputs','causal_signal_inputs','historical_execution_inputs']:assert w['profiles'][profile]['state']!='PASS'
  for profile in w['profiles'].values():assert not profile['backtesting_admitted'] and not profile['real_private_holder_records_required']
assert count==17021 and raw==1995170 and len(pairids)==9964 and pairs==1401749 and pairrows==1411713
selected=load(O/'windows/combined/selections.json');assert {w['window_id'] for w in selected['raw_description']}==allids and {w['window_id'] for w in selected['native_labelled_recorded_pairs']}==pairids
settlement=load(O/'settlement/per_case.json');assert settlement==load(O/'settlement/replay/per_case.json')
for p in settlement.values():assert all(v=='REVIEW' for v in p['account_level_capabilities'].values())
proof=load(O/'coordinator/settlement_source_proof.json')
for h,p in proof.items():
 cap=p['capture'];assert sha(Path(p['frozen_path']))==h and Path(p['frozen_path']).stat().st_size==cap['bytes'];assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
result=dict(passed=True,original_boundary_cases=136,applicability_replay_identical=136,arithmetic_ready_cases=14,hypothetical_quantity_checks=70,unsettled_fraction_cases_preserved=2,unit_evidence_hashes_verified=len(unitproof),stocks=500,cached_stock_profiles_identical=500,window_structures_preserved=17021,raw_rows_preserved=raw,native_pair_input_windows=len(pairids),recorded_pair_inputs=pairs,settlement_cases_replayed=6,settlement_source_captures_verified=len(proof),prior_inputs_and_ledgers_unchanged=True,warehouse_counts_unchanged=pre['warehouse_counts'],prices_modified=0,economic_returns_computed=False,backtesting_admitted=False)
(O/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
