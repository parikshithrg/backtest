"""Final replay, lag, prefix and export checks for causal input preparation."""
import csv,hashlib,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.causal_inputs import POLICY,prepare_causal_inputs
O=R/'outputs/causal-inputs-20261219';P=R/'outputs/daily-close-20261217';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=load(O/'coordinator/manifest.json')
for group in ['input_hashes','code_hashes']:
 for p,h in m[group].items():assert sha(R/p)==h,p
assert sha(O/'combined/inputs.json')==m['result_sha256']
c=load(P/'combined/candidate_result.json');raw=c['raw_close_vector'];events=c['implemented_unit_events'];actual=load(O/'combined/inputs.json')
r=prepare_causal_inputs(raw,events,price_availability={},event_availability={},policy=POLICY)
assert r['rows']==actual['rows'] and r['conditional_ready']==3166 and r['strict_ready']==0
prefixes=[2,50,51,714,715,716,2646,2647,2648,3215]
for n in prefixes:
 rs=raw[:n];es=[e for e in events if e['effective_on']<=rs[-1]['session']]
 prefix=prepare_causal_inputs(rs,es,price_availability={},event_availability={},policy=POLICY)
 assert prefix['rows']==actual['rows'][:n],n
with (O/'combined/decision_inputs.csv').open() as f:csvrows=list(csv.DictReader(f))
assert len(csvrows)==len(raw)==3216
for i,(row,p) in enumerate(zip(csvrows,actual['rows'])):
 for k in ['decision_session','decision_phase','conditional_state','strict_state']:assert row[k]==p[k]
 assert row['last_source_session']==(p['last_source_session'] or '')
 assert row['source_window_start']==(p['source_window_start'] or '')
 assert int(row['usable_prior_observations'])==min(i,50)
 if i:assert p['last_source_session']==raw[i-1]['session']<p['decision_session']
 q=p['conditional_last_forward_close']
 assert row['forward_close_numerator']==(str(q['numerator']) if q else '')
 assert row['forward_close_denominator']==(str(q['denominator']) if q else '')
 assert row['applied_event_ids']=='|'.join(p['applied_event_ids'])
assert load(O/'availability_review/final_review.json')['state']=='PASS'
assert 'Ran 728 tests' in (O/'coordinator/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
result=dict(schema='causal-input-final-verification-v1',passed=True,observations=3216,decision_rows=3216,conditional_ready=3166,strict_ready=0,warmup_rows=50,project_tests=728,actual_prefix_replays=len(prefixes),all_rows_use_only_prior_sessions=True,exports_match=True,calculation_replay_identical=True,parent_hashes_and_code_verified=True,warehouse_counts_unchanged=m['warehouse_counts_unchanged'],historical_information_certified=False,strategy_signals_computed=False,backtesting_admitted=False,execution_admitted=False,result_sha256=sha(O/'combined/inputs.json'),verification_code_sha256=sha(Path(__file__)))
immutable_write(O/'final_verification.json',encoded(result));print(json.dumps(result,indent=2))
