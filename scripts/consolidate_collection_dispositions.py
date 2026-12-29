"""Build a reproducible evidence-linked collection ledger without changing prices."""
from pathlib import Path
import argparse,json,sys,csv,sqlite3,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from backtests.collection_dispositions import consolidate
from backtests.data_store import immutable_write,encoded
from audit_cross_exchange_coverage import fingerprint
INPUTS={
 'gaps':'outputs/pre2024-calendar-gap-batch-20261130/gap_worklist.json',
 'ae_definition':'data/public_collection/identity_evidence/vsnl_ae_1998_20261202.json',
 'series_review':'outputs/collection-dispositions-20261203/series_cases/review.json',
 'bse_conflicts':'outputs/collection-dispositions-20261203/bse_conflicts/review.json',
 'macro_scope':'outputs/collection-dispositions-20261203/macro_scope/review.json',
 'calendar':'outputs/calendar-final-followup-20261203/batch/remaining_calendar_questions.json',
 'labels':'outputs/final-ae-labels-20261202/batch/unclassified_symbol_queue.json',
 'historical_mappings':'outputs/final-ae-labels-20261202/batch/current_mapping_unresolved_queue.json',
 'retry':'outputs/collection-dispositions-20261203/failed_archive_retry/result.json',
 'progress':'data/public_collection/collection_progress.json'}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if a.output.exists():raise ValueError('Use a new output folder')
 data={};manifest={};input_bytes={}
 for name,rel in INPUTS.items():
  path=ROOT/rel;body=path.read_bytes();data[name]=json.loads(body);input_bytes[name]=body;manifest[name]=dict(path=str(path),sha256=hashlib.sha256(body).hexdigest())
 ledger=consolidate(data['gaps']['gaps'],data['ae_definition']['definition_questions_clarified'])
 c=sqlite3.connect((ROOT/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
 try:
  before=fingerprint(c);c.execute('CREATE TEMP TABLE absent(symbol TEXT,day TEXT)');c.executemany('INSERT INTO absent VALUES(?,?)',[(r['symbol'],r['session']) for r in ledger['cases']]);now_present=c.execute("SELECT COUNT(*) FROM absent r WHERE EXISTS(SELECT 1 FROM observations o WHERE o.series_id='NSE:'||r.symbol AND o.session=r.day)").fetchone()[0]
  if now_present:raise ValueError('Frozen absence worklist is stale; refresh it before consolidation')
  requests=[dict(session=d,status=s,detail=json.loads(detail)) for d,s,detail in c.execute('SELECT session,status,detail FROM archive_requests')];after=fingerprint(c)
  if before!=after:raise ValueError('Observation fingerprint changed')
 finally:c.close()
 ledger['input_manifest']=manifest;ledger['supporting_queues']=dict(calendar_questions=dict(count=len(data['calendar']),items=data['calendar']),unclassified_labels=dict(count=len(data['labels']),items=data['labels']),historical_current_links=dict(count=len(data['historical_mappings']),status='Unestablished; separately stored historical series are not ordinary-current-stock prices'),early_annual_calendars=dict(years=[1994,1995,1996],status='Primary annual notice coverage unverified'),macro_definitions=dict(review=manifest['macro_scope'],status='Instrument-specific source definitions retained; no cross-series splice'),archive_requests=dict(status_counts=dict(__import__('collections').Counter(r['status'] for r in requests)),failed=[r for r in requests if r['status']=='FAILED'],latest_targeted_retry=data['retry'],retry_note='Recommendations only; existing collector retry scheduling is unchanged'))
 summary={k:v for k,v in ledger.items() if k not in ('tickets','cases')};summary['validation']=dict(status='PASSED',all_original_cases_still_absent=True,observation_fingerprint_preserved=before,network_requests=0,main_database_writes=0)
 snapshots={}
 for name,body in input_bytes.items():
  path=a.output/'inputs'/(name+'.json');immutable_write(path,body);snapshots[name]=dict(original_path=manifest[name]['path'],snapshot_path=str(path.resolve()),sha256=manifest[name]['sha256'])
 immutable_write(a.output/'input_snapshots.json',encoded(snapshots))
 for name,value in [('ledger.json',ledger),('summary.json',summary),('validation.json',summary['validation'])]:immutable_write(a.output/name,encoded(value))
 import io
 buf=io.StringIO();fields=['ticket_id','symbol','task','reference_absences','first','last','dispositions','ordinary_gaps_closed','backtest_admitted','verified_archive_count','alternate_source_count','repeat_unchanged_archive_scan','next_evidence_triggers','case_manifest_sha256'];w=csv.DictWriter(buf,fieldnames=fields,extrasaction='ignore');w.writeheader()
 for t in ledger['tickets']:w.writerow(dict(t,dispositions=';'.join(t['dispositions']),next_evidence_triggers=';'.join(t['next_evidence_triggers'])))
 immutable_write(a.output/'stock_tickets.csv',buf.getvalue().encode('utf-8-sig'));print(json.dumps({k:summary[k] for k in ['stock_date_cases','stock_symbols','stock_tickets','task_case_counts','definition_status_counts','ordinary_gaps_closed','collection_scope_signed_off']},indent=2))
if __name__=='__main__':main()
