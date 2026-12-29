"""Bulk source-observed session references; never certify absence as a holiday."""
import hashlib,json,sqlite3
from pathlib import Path
from datetime import date
from collections import Counter,defaultdict
from .data_store import digest,encoded,immutable_write


def _days(values):
 out=set()
 for value in values:
  day=value.get('session',value.get('date')) if isinstance(value,dict) else value
  if date.fromisoformat(day).isoformat()!=day:raise ValueError('Noncanonical date')
  out.add(day)
 return out


def build_reference_calendar(stock_sessions,index_sessions,events,unresolved_dates):
 stock=_days(stock_sessions);index=_days(index_sessions);unresolved=_days(unresolved_dates)
 for day,event in events.items():
  _days([day])
  if event.get('status') not in ('CLOSED','SPECIAL_OPEN','OPEN'):raise ValueError('Unknown calendar status')
 observed=stock|index;closed={d for d,e in events.items() if e['status']=='CLOSED'}
 special={d for d,e in events.items() if e['status']=='SPECIAL_OPEN'}
 refs=observed|special
 return dict(schema='bulk-source-observed-calendar-v1',reference_dates=sorted(refs),source_observed_reference_dates=sorted(observed),stock_observed_dates=sorted(stock),official_index_observed_dates=sorted(index),scheduled_special_open_dates=sorted(special),scheduled_special_open_without_observation=sorted(special-observed),calendar_closed_observation_conflicts=sorted(closed&observed),unresolved_calendar_dates=sorted(unresolved),closure_dates=sorted(closed),events=events,calendar_complete_certified=False,absence_is_holiday=False,backtesting_admitted=False,qualification='Observed dates are primary source reference sessions, not an exhaustive trading calendar. Published special openings remain schedule evidence; closed-versus-observed contradictions are barriers, never silently resolved.')


def compare_stock_coverage(symbol,observed_dates,reference,active_cases=(),explained_cases=()):
 observed=_days(observed_dates);active=_days(active_cases);explained=_days(explained_cases)
 if active&explained:raise ValueError('Overlapping active/explained cases')
 if not observed:raise ValueError('No observed stock dates')
 first=min(observed);last=max(observed);inside=lambda ds:{d for d in ds if first<=d<=last}
 refs=inside(_days(reference['reference_dates']));missing=refs-observed
 am=missing&active;em=missing&explained;new=missing-active-explained
 conflicts=inside(_days(reference['calendar_closed_observation_conflicts']));unresolved=inside(_days(reference['unresolved_calendar_dates']))
 barriers=missing|conflicts|unresolved
 assert len(am)+len(em)+len(new)==len(missing)
 return dict(symbol=symbol,observed_from=first,observed_to=last,observed_sessions=len(observed),reference_sessions_in_observed_range=len(refs),observed_reference_coverage_fraction=len(refs&observed)/len(refs) if refs else None,missing_reference_dates=sorted(missing),missing_reference_count=len(missing),missing_known_active_dates=sorted(am),missing_known_active_count=len(am),missing_explained_dates=sorted(em),missing_explained_count=len(em),additional_reference_absence_dates=sorted(new),additional_reference_absence_count=len(new),active_cases_total=len(active),active_cases_outside_observed_range=sorted(active-inside(active)),active_cases_with_observation=sorted(active&observed),explained_cases_with_observation=sorted(explained&observed),calendar_conflict_dates=sorted(conflicts),unresolved_calendar_dates=sorted(unresolved),barrier_dates=sorted(barriers),capabilities=dict(source_observed_reference_coverage_checked=True,complete_exchange_calendar_certified=False,absence_reason_certified=False,backtesting_admitted=False),calendar_status='REVIEW',qualification='Additional reference absences are new audit findings, not automatically new collection defects or nontrading certificates. Retained ledgers are unchanged.')


def _file_hash(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()


def build_bulk_calendar(snapshot_folder,output_folder):
 snap=Path(snapshot_folder).resolve();out=Path(output_folder).resolve();load=lambda p:json.loads(p.read_text())
 manifest=load(snap/'manifest.json');inventory=load(snap/'evidence_inventory.json');proof=load(snap/'shared_verification.json');stocks=load(snap/'stocks.json')
 if _file_hash(manifest['database_path'])!=manifest['database_sha256']:raise ValueError('Frozen database changed')
 if digest(encoded(inventory))!=manifest['evidence_inventory_hash']:raise ValueError('Frozen inventory changed')
 if digest(encoded(stocks))!=manifest['stock_manifest_hash']:raise ValueError('Frozen stocks changed')
 c=sqlite3.connect(Path(manifest['database_path']).as_uri()+'?mode=ro&immutable=1',uri=True)
 observed={};anchors=defaultdict(set);index_anchors=defaultdict(set);index_source_proof={};rejected=[]
 try:
  for stock in stocks:
   sid=stock['series_id'];days=set()
   for day,sha in c.execute('select session,sha from observations where series_id=? and session>=? order by session,sha',(sid,manifest['working_start'])):
    days.add(day)
    if proof['sources'].get(sha,{}).get('passed'):anchors[day].add(sha)
    else:rejected.append(dict(symbol=stock['symbol'],session=day,sha256=sha,reason='native_quote_source_not_verified'))
   observed[stock['symbol']]=days
  # Verify and freeze only official NSE index source bytes once; never use Yahoo as authority.
  ids=[sid for sid,m in c.execute("select id,metadata from series where id like 'INDEX:%'") if json.loads(m).get('price_basis')=='official_price_index' and json.loads(m).get('provider')=='NSE public index history']
  for sid in sorted(ids):
   for day,sha in c.execute('select session,sha from observations where series_id=? and session>=? order by session,sha',(sid,manifest['working_start'])):
    if sha not in index_source_proof:
     row=c.execute('select path,metadata from sources where sha=?',(sha,)).fetchone()
     try:
      if row is None:raise ValueError('Source absent from frozen catalog')
      raw=Path(row[0]).read_bytes();cap=json.loads(row[1])
      if digest(raw)!=sha or len(raw)!=cap['bytes']:raise ValueError('Native index source differs')
      if cap.get('capture_id') and digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))!=cap['capture_id']:raise ValueError('Index capture metadata differs')
      p=out/'native_index_sources'/sha[:2]/sha;immutable_write(p,raw);index_source_proof[sha]=dict(passed=True,sha256=sha,path=str(p),original_path=row[0],bytes=len(raw),capture=cap)
     except Exception as error:index_source_proof[sha]=dict(passed=False,sha256=sha,error=str(error))
    if index_source_proof[sha]['passed']:index_anchors[day].add(sha)
    else:rejected.append(dict(series_id=sid,session=day,sha256=sha,reason='native_index_source_not_verified'))
 finally:c.close()
 events={day:value for day,value in inventory['shared']['calendar_events'].items() if manifest['working_start']<=day<=manifest['observed_cutoff']}
 reference=build_reference_calendar(anchors,index_anchors,events,inventory['shared']['unresolved_calendar_dates'])
 reference.update(snapshot_id=manifest['snapshot_id'],working_start=manifest['working_start'],observed_cutoff=manifest['observed_cutoff'],source_anchors={day:dict(stock_archive_sha256=sorted(anchors.get(day,[])),official_index_sha256=sorted(index_anchors.get(day,[]))) for day in reference['reference_dates']},index_series_ids=ids,calendar_evidence_hash=inventory['shared']['calendar_evidence_hash'])
 per_stock={symbol:compare_stock_coverage(symbol,days,reference,inventory['contexts'][symbol]['active_cases'],inventory['contexts'][symbol]['explained_cases']) for symbol,days in sorted(observed.items())}
 assert len(per_stock)==500
 summary=dict(schema='bulk-calendar-evidence-summary-v1',stocks=500,snapshot_id=manifest['snapshot_id'],reference_dates=len(reference['reference_dates']),stock_observed_reference_dates=len(anchors),official_index_observed_dates=len(index_anchors),calendar_closed_observation_conflicts=reference['calendar_closed_observation_conflicts'],scheduled_special_open_without_observation=reference['scheduled_special_open_without_observation'],unresolved_calendar_dates=reference['unresolved_calendar_dates'],missing_reference_cases=sum(r['missing_reference_count'] for r in per_stock.values()),missing_known_active_cases=sum(r['missing_known_active_count'] for r in per_stock.values()),missing_explained_cases=sum(r['missing_explained_count'] for r in per_stock.values()),additional_reference_absence_cases=sum(r['additional_reference_absence_count'] for r in per_stock.values()),stocks_with_reference_absences=sum(r['missing_reference_count']>0 for r in per_stock.values()),stocks_without_reference_absences=sum(r['missing_reference_count']==0 for r in per_stock.values()),retained_active_cases=sum(r['active_cases_total'] for r in per_stock.values()),active_cases_with_observation=sum(len(r['active_cases_with_observation']) for r in per_stock.values()),explained_cases_with_observation=sum(len(r['explained_cases_with_observation']) for r in per_stock.values()),verified_index_native_sources=sum(r['passed'] for r in index_source_proof.values()),failed_index_native_sources=sum(not r['passed'] for r in index_source_proof.values()),calendar_registry_files=sum(f['kind']=='calendar_registry' for f in inventory['files']),calendar_complete_certified=False,calendar_state_counts={'REVIEW':500},backtesting_admitted=False,network_requests=0,original_case_ledgers_mutated=False,source_hashes=sorted(set(index_source_proof)|{h for hs in anchors.values() for h in hs}),inputs=dict(database_sha256=manifest['database_sha256'],evidence_inventory_sha256=manifest['evidence_inventory_hash'],stock_manifest_sha256=manifest['stock_manifest_hash']),limitations=['Only source-observed sessions and explicitly scheduled special openings are references; no absence is inferred to be a holiday.','Annual calendar notices may lack amendments; contradictions and unknown dates remain barriers.','Reference absences may reflect nontrading, security identity limits or absent publication; they are not automatically defective prices.'])
 for name,obj in [('reference_calendar.json',reference),('per_stock.json',per_stock),('summary.json',summary),('index_native_source_proof.json',index_source_proof),('rejected_source_rows.json',rejected)]:immutable_write(out/name,encoded(obj))
 return summary

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(build_bulk_calendar(a.snapshot,a.output),indent=2))
