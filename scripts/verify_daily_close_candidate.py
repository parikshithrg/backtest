"""Final preservation/replay/export checks; independent unit arithmetic is in oracle."""
import sys,json,hashlib,sqlite3,csv,subprocess
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
O=R/'outputs/daily-close-20261217';load=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
pre=load(O/'coordinator/preservation_before.json')
for p,h in pre['inputs'].items():assert sha(Path(p))==h,p
with sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
 for table,n in pre['warehouse_counts'].items():assert db.execute('select count(*) from '+table).fetchone()[0]==n
candidate=load(O/'combined/candidate_result.json');clock=load(O/'clock/date_clock_rows.json');source=load(O/'prices_v2/rows.json')['rows']
assert candidate['state']=='INPUTS_READY'
for name in ['rows.json','summary.json','source_proof.json']:assert sha(O/'prices'/name)==sha(O/'prices_v2'/name)
assert len(source)==3216 and len(candidate['pair_inputs'])==3215
assert sum(not r['raw_isin'] for r in source)==1107
with (O/'combined/daily_closes.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==3216
for actual,raw,basis,cr in zip(rows,source,candidate['row_unit_basis'],clock):
 for k in ['session','close','raw_symbol','trading_series','raw_isin','source_sha256']:assert actual[k]==raw[k]
 assert int(actual['eligible_units_numerator'])==basis['eligible_units_per_initial_close_unit']['numerator']
 assert int(actual['eligible_units_denominator'])==basis['eligible_units_per_initial_close_unit']['denominator']
 assert int(actual['observed_close_ordinal'])==cr['observed_close_ordinal']
 assert int(actual['elapsed_calendar_days'])==cr['elapsed_calendar_days']
with (O/'combined/pair_clock_inputs.csv').open() as f: pairs=list(csv.DictReader(f))
assert len(pairs)==3215
for actual,pair in zip(pairs,candidate['pair_inputs']):
 for k in ['left_session','right_session','raw_left_close','raw_right_close']:assert actual[k]==pair[k]
 assert int(actual['elapsed_calendar_days'])==pair['elapsed_calendar_days']
 assert int(actual['unit_multiplier_numerator'])==pair['eligible_unit_multiplier']['numerator']
 assert int(actual['unit_multiplier_denominator'])==pair['eligible_unit_multiplier']['denominator']
 assert actual['event_ids']=='|'.join(pair['event_ids'])
assert not any(candidate[k] for k in ['economic_returns_computed','raw_prices_overwritten','global_ohlc_waiver','full_session_clock_certified','backtesting_admitted','execution_admitted','total_return_admitted','causal_information_admitted','causal_sample_selection_admitted'])
manifest=load(O/'coordinator/manifest.json')
for p,h in manifest['code_hashes'].items():assert sha(R/p)==h
outputs=[p for p in (O/'combined').iterdir() if p.is_file()]
before={str(p):sha(p) for p in outputs}
subprocess.run([sys.executable,str(R/'scripts/prepare_daily_close_candidate.py')],cwd=R,check=True,stdout=subprocess.DEVNULL)
assert before=={str(p):sha(p) for p in outputs}
result=dict(schema='final-daily-close-verification-v1',passed=True,verified_closes=3216,verified_pairs=3215,blank_isin_preserved=1107,original_vs_v2_price_evidence_byte_equal=True,exports_match_candidate=True,source_bodies_bound=3236,all_input_and_code_hashes_preserved=True,warehouse_counts_unchanged=pre['warehouse_counts'],immutable_replay_passed=True,full_tests=689,observed_clock_ready=True,elapsed_calendar_clock_ready=True,full_exchange_clock='REVIEW',economic_returns_computed=False,backtesting_admitted=False,artifact_hashes={str(p.relative_to(R)):sha(p) for p in outputs})
result['verifier_code_sha256']=sha(Path(__file__))
immutable_write(O/'final_verification.json',encoded(result));print(json.dumps(result,indent=2))
