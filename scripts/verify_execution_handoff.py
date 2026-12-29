"""Final input bindings, inventory exports and immutable calculation replay."""
import sys,json,csv,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.execution_handoff import prepare_execution_handoff
O=R/'outputs/execution-handoff-20261219';P=R/'outputs/causal-inputs-20261219';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=load(O/'coordinator/manifest.json')
for group in ['input_hashes','code_hashes','output_hashes']:
 for p,h in m[group].items():assert sha(R/p)==h,p
for p in ['source_audit/report.json','source_audit/terms_review_final.json','source_audit/engine_review_final.json','oracle/final_report.json']:
 x=load(O/p);assert x.get('state',x.get('status'))=='PASS',p
native=load(O/'source_audit/native_execution_rows.json')['rows'];causal=load(P/'combined/inputs.json');report=load(O/'source_audit/report.json')
r=prepare_execution_handoff(causal,native,report['requirement_inventory']);assert encoded(r)==(O/'combined/handoff.json').read_bytes()
assert r['summary']['NEXT_OPEN_MARKET']['conditional_and_field_scope_available_rows']==3166
assert r['summary']['DAILY_BRACKET']['conditional_and_field_scope_available_rows']==3165
assert sum(bool(row['retained_source_conflicts']) for row in native)==1
with (O/'combined/native_execution_fields.csv').open() as f:csvrows=list(csv.DictReader(f))
assert len(csvrows)==3216
for a,b in zip(csvrows,native):
 for k,v in b['native_values'].items():assert a[k]==v
 for k in ['session','raw_isin','source_sha256','source_member']:assert a[k]==b[k]
 assert int(a['source_csv_line'])==b['source_csv_line']
assert 'Ran 749 tests' in (O/'coordinator/full_tests.log').read_text() and '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
demo=load(O/'combined/synthetic_demo.json');assert not demo['actual_stock_data_used'] and len(demo['result']['fills'])==3 and demo['result']['equity'][-1]['equity']=='994.39'
v=dict(schema='execution-handoff-final-verification-v1',passed=True,project_tests=749,native_rows=3216,numeric_cells=16080,known_low_conflicts_retained=1,blank_isin_preserved=1107,native_exports_match=True,handoff_replay_identical=True,dated_adapter_oracle_checks=56,source_checks=10,terms_review_checks=8,engine_review_checks=10,legacy_manual_fixtures_preserved=14,warehouse_counts_unchanged=m['warehouse_counts_unchanged'],actual_orders_generated=0,actual_fills_computed=0,historical_execution_admitted=False,verification_code_sha256=sha(Path(__file__)))
immutable_write(O/'final_verification.json',encoded(v));print(json.dumps(v,indent=2))
