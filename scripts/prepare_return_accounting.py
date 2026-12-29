"""Apply declared retrospective accounting to sealed inputs after fixture checks."""
import csv,hashlib,io,json,sys,sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import encoded,immutable_write
from backtests.return_accounting import POLICY,account_prepared_candidate
P=R/'outputs/daily-close-20261217';O=R/'outputs/return-accounting-20261219';load=lambda p:json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def verify_source(item):
 h,p=item;body=Path(p['native_path']);assert sha(body)==h and body.stat().st_size==p['bytes'];return h

def main():
 # Validate released artifacts, its code dependencies and original preservation pins.
 for p in [P/'audit_seal.json',P/'final_verification.json']:
  for path,h in load(p)['artifact_hashes'].items():assert sha(R/path)==h,path
 for path,h in load(P/'coordinator/manifest.json')['code_hashes'].items():assert sha(R/path)==h,path
 pre=load(P/'coordinator/preservation_before.json')
 proof=load(P/'combined/source_proof.json')
 def preserved():
  for path,h in pre['inputs'].items():assert sha(path)==h,path
  with sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True) as db:
   for table,n in pre['warehouse_counts'].items():assert db.execute('select count(*) from '+table).fetchone()[0]==n
  return True
 with ThreadPoolExecutor(max_workers=4) as workers:
  preservation=workers.submit(preserved)
  checked=list(workers.map(verify_source,proof.items()))
  assert preservation.result()
 assert load(O/'oracle/report.json')['state']=='PASS'
 assert '\nOK\n' in (O/'coordinator_v2/full_tests.log').read_text()
 candidate_path=P/'combined/candidate_result.json';candidate=load(candidate_path)
 immutable_write(O/'coordinator_v2/policy.json',encoded(POLICY))
 result=account_prepared_candidate(candidate,policy=POLICY)
 result['prepared_candidate_file_sha256']=sha(candidate_path)
 result['parent_audit_seal_sha256']=sha(P/'audit_seal.json')
 immutable_write(O/'combined_v2/returns.json',encoded(result))
 summary={k:v for k,v in result.items() if k not in ['pairs','row_unit_basis']}
 summary['pair_count']=len(result['pairs']);summary['source_bodies_verified']=len(checked)
 immutable_write(O/'combined_v2/summary.json',encoded(summary))
 f=io.StringIO();fields=['left_session','right_session','elapsed_calendar_days','raw_left_close','raw_right_close','unit_multiplier_numerator','unit_multiplier_denominator','simple_return_numerator','simple_return_denominator','simple_return_decimal'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for p in result['pairs']:
  q=p['eligible_unit_multiplier'];s=p['simple_return'];w.writerow({**{k:p[k] for k in fields if k in p},'unit_multiplier_numerator':q['numerator'],'unit_multiplier_denominator':q['denominator'],'simple_return_numerator':s['numerator'],'simple_return_denominator':s['denominator']})
 immutable_write(O/'combined_v2/pair_returns.csv',f.getvalue().encode())
 inputs=[candidate_path,P/'audit_seal.json',P/'input_registry.json',O/'oracle/report.json',R/'docs/RETURN_ACCOUNTING_POLICY_20261219.md',R/'data/fixtures/return_accounting_known_answers.json']
 code=[Path(__file__),R/'src/backtests/return_accounting.py',R/'tests/test_return_accounting.py']
 manifest=dict(schema='return-accounting-manifest-v1',input_hashes={str(p.relative_to(R)):sha(p) for p in inputs},code_hashes={str(p.relative_to(R)):sha(p) for p in code},source_count=len(checked),source_proof_sha256=sha(P/'combined/source_proof.json'),old_input_pins_preserved=True,warehouse_counts_unchanged=pre['warehouse_counts'],warehouse_writes=0,policy_sha256=sha(O/'coordinator_v2/policy.json'),result_sha256=sha(O/'combined_v2/returns.json'),no_strategy_or_execution=True)
 for p in code:immutable_write(O/'coordinator_v2/code'/p.relative_to(R),p.read_bytes())
 immutable_write(O/'coordinator_v2/manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
