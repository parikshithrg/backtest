"""Authenticated source inventory plus synthetic execution-adapter demonstration."""
import sys,json,csv,io,hashlib,sqlite3
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from decimal import Decimal
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.execution_handoff import prepare_execution_handoff
from backtests.execution import Bar,Order,Config,run
from backtests.execution_terms import Charge,CostPeriod,DatedFeeSchedule,ExplicitSaleRelease
O=R/'outputs/execution-handoff-20261219';P=R/'outputs/causal-inputs-20261219';D=R/'outputs/daily-close-20261217';load=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def serial(v):
 if isinstance(v,Decimal):return str(v)
 if isinstance(v,dict):return {k:serial(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [serial(x) for x in v]
 return v
def seal_check():
 for path,h in load(P/'audit_seal.json')['artifact_hashes'].items():assert sha(R/path)==h,path
 return True
def preserved():
 pre=load(D/'coordinator/preservation_before.json')
 for path,h in pre['inputs'].items():assert sha(path)==h,path
 with sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
  for table,n in pre['warehouse_counts'].items():assert db.execute('select count(*) from '+table).fetchone()[0]==n
 return pre['warehouse_counts']
def main():
 with ThreadPoolExecutor(max_workers=2) as pool:
  previous=pool.submit(seal_check);unchanged=pool.submit(preserved)
  assert previous.result();counts=unchanged.result()
 report=load(O/'source_audit/report.json');assert report['state']=='PASS'
 for path,h in report['input_hashes'].items():assert sha(R/path)==h,path
 nativepath=O/'source_audit/native_execution_rows.json';assert sha(nativepath)==report['native_execution_rows_sha256']
 assert '\nOK\n' in (O/'coordinator/full_tests.log').read_text()
 raw=load(nativepath)['rows'];causal=load(P/'combined/inputs.json')
 result=prepare_execution_handoff(causal,raw,report['requirement_inventory'])
 immutable_write(O/'combined/handoff.json',encoded(result));summary={k:v for k,v in result.items() if k!='rows'}
 summary.update(native_rows=len(raw),native_numeric_cells=report['counts']['native_numeric_cells'],causal_conditional_decisions=causal['conditional_ready'],strict_information_ready=causal['strict_ready'])
 immutable_write(O/'combined/summary.json',encoded(summary))
 f=io.StringIO();fields=['session','open','high','low','close','volume','raw_isin','source_sha256','source_member','source_csv_line','known_conflict_fields'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for row in raw:w.writerow({**row['native_values'],**{k:row[k] for k in fields if k in row},'known_conflict_fields':'|'.join(sorted({str(field) for c in row['retained_source_conflicts'] for field in c.get('fields',[])}))})
 immutable_write(O/'combined/native_execution_fields.csv',f.getvalue().encode())
 # Completely artificial fixed-order fixture: no historical observations enter run().
 dates=['2020-01-02','2020-01-03','2020-01-06','2020-01-07','2020-01-08']
 bars=tuple(Bar(d,100,100,100,100,1000) for d in dates)
 orders=(Order('buy','2020-01-02','buy',5),Order('sell','2020-01-03','exit',5),Order('locked','2020-01-06','buy',5),Order('released','2020-01-07','buy',5))
 fees=DatedFeeSchedule((CostPeriod('SYNTHETIC_OLD','2020-01-01','2020-01-03',(Charge('broker','TURNOVER','.001',cap='2'),Charge('venue','TURNOVER','.0001'),Charge('tax','PRIOR_COMPONENTS','.1',dependencies=('broker','venue')))),CostPeriod('SYNTHETIC_NEW','2020-01-04','2020-12-31',(Charge('flat','PER_FILL','3'),))))
 release=ExplicitSaleRelease((('2020-01-06','2020-01-08'),))
 config=Config('1001','0','0','.05',0)
 sim=run(bars,dates,orders,config,fee_model=fees,release_model=release)
 assert len(sim.fills)==3 and sim.trades[0].net==Decimal('-3.61') and sim.equity[-1].equity==Decimal('994.39')
 assert 'insufficient_spendable_cash' in [d.reason for d in sim.decisions]
 demo=dict(schema='synthetic-execution-handoff-demo-v1',kind='SYNTHETIC_ONLY_NOT_BROKER_CHARGES',dates=dates,config=serial(asdict(config)),orders=serial([asdict(o) for o in orders]),fees=serial(asdict(fees)),release=serial(asdict(release)),result=serial(asdict(sim)),manual_expected=dict(fills=3,closed_trade_net='-3.61',final_equity='994.39',blocked_reentry_before_release=True),actual_stock_data_used=False)
 immutable_write(O/'combined/synthetic_demo.json',encoded(demo))
 inputs=[P/'audit_seal.json',P/'combined/inputs.json',P/'input_registry.json',nativepath,O/'source_audit/report.json',R/'docs/EXECUTION_HANDOFF_POLICY_20261219.md']
 code=[Path(__file__),R/'src/backtests/execution.py',R/'src/backtests/execution_terms.py',R/'src/backtests/execution_handoff.py',R/'tests/test_execution_terms.py',R/'tests/test_execution_handoff.py']
 for p in code:immutable_write(O/'coordinator/code'/p.relative_to(R),p.read_bytes())
 manifest=dict(schema='execution-handoff-manifest-v1',input_hashes={str(p.relative_to(R)):sha(p) for p in inputs},code_hashes={str(p.relative_to(R)):sha(p) for p in code},output_hashes={str(p.relative_to(R)):sha(p) for p in (O/'combined').iterdir()},prior_source_pins_preserved=True,warehouse_counts_unchanged=counts,warehouse_writes=0,actual_fills_computed=0,historical_execution_admitted=False)
 immutable_write(O/'coordinator/manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
