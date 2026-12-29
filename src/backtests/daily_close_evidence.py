"""Offline, field-specific native NSE CLOSE evidence; no price/return transforms.

Every frozen version is retained. Conflicting CLOSE versions block release;
non-CLOSE conflicts remain globally unresolved. Calendar completeness and
historical economic identity require separate contracts.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json
import sqlite3
import zipfile


def encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()


def digest(body):
    return hashlib.sha256(body).hexdigest()


def number(value, *, positive=False):
    if value is None or isinstance(value,bool):raise ValueError('Invalid numeric field')
    try:result=Decimal(str(value))
    except InvalidOperation as exc:raise ValueError('Invalid numeric field') from exc
    if not result.is_finite() or positive and result<=0:raise ValueError('Positive finite CLOSE required')
    return result


def native_rows(body, symbol):
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        members=[n for n in archive.namelist() if n.lower().endswith('.csv')]
        if len(members)!=1:raise ValueError('Exactly one native CSV member required')
        member=members[0];selected=[]
        reader=csv.DictReader(io.StringIO(archive.read(member).decode('utf-8-sig'),newline=''))
        for line,raw in enumerate(reader,2):
            r={k.strip():v.strip() for k,v in raw.items() if k is not None and v is not None}
            if r.get('SYMBOL',r.get('TckrSymb'))==symbol and r.get('SERIES',r.get('SctySrs'))=='EQ':
                selected.append((member,line,r))
        if len(selected)!=1:raise ValueError('Exactly one native ticker/EQ row required')
        return selected[0]


def verify_close_rows(records, source_proof, *, series_id, requested_from, requested_through, workers=4, conflicts=()):
    """Validate ALL selected frozen versions against native archives, deterministically.

    Records retain exact payload text and hash. Source proof is the frozen shared
    verification source map. A failed observation remains in output with failure
    details, never silently dropped. No latest-source tie-breaking is permitted.
    """
    exchange,symbol=series_id.split(':',1)
    if exchange!='NSE':raise ValueError('NSE only')
    if date.fromisoformat(requested_from)>date.fromisoformat(requested_through):raise ValueError('Unordered interval')
    if type(workers) is not int or not 1<=workers<=8:raise ValueError('Bounded 1..8 workers required')
    records=sorted((dict(r) for r in records),key=lambda r:(r['session'],r['sha']))
    if not records:raise ValueError('No selected observations')
    sources=sorted({r['sha'] for r in records})
    def check_source(sha):
        try:
            proof=source_proof[sha];body=Path(proof['frozen_path']).read_bytes()
            if proof.get('sha256')!=sha or digest(body)!=sha or len(body)!=proof['bytes']:raise ValueError('Native source integrity mismatch')
            capture=proof['capture_metadata']
            if capture.get('sha256')!=sha or capture.get('bytes')!=len(body) or capture.get('status_code')!=200 or capture.get('success') is not True:raise ValueError('Native capture metadata mismatch')
            return sha,(native_rows(body,symbol),dict(proof,native_path=proof['frozen_path'],original_capture_metadata=capture,capture=dict(sha256=sha,bytes=len(body),status=200))),None
        except (KeyError,ValueError,TypeError,OSError,UnicodeError,zipfile.BadZipFile,csv.Error) as exc:return sha,None,str(exc)
    with ThreadPoolExecutor(max_workers=workers) as pool:checks=list(pool.map(check_source,sources))
    parsed={sha:value for sha,value,error in checks if not error};failures=[dict(source_sha256=sha,error=error) for sha,value,error in checks if error]
    output=[];seen=set();duplicate_keys=[];versions={};blank=0
    for record in records:
        sha=record['sha'];session=record['session'];errors=[]
        row=dict(series_id=record['series_id'],session=session,source_sha256=sha,payload=record['payload'],payload_hash=record['payload_hash'],native_close_verified=False)
        try:
            if date.fromisoformat(session).isoformat()!=session or not requested_from<=session<=requested_through:raise ValueError('Observation outside requested scope')
            if record['series_id']!=series_id:raise ValueError('Wrong series')
            key=(session,sha)
            if key in seen:duplicate_keys.append(list(key))
            seen.add(key)
            if digest(record['payload'].encode())!=record['payload_hash']:raise ValueError('Stored payload hash mismatch')
            payload=json.loads(record['payload']);row.update({k:payload[k] for k in ('close','raw_symbol','trading_series','raw_isin','price_basis')})
            if row['raw_symbol']!=symbol or row['trading_series']!='EQ' or row['price_basis']!='exchange_reported_unadjusted':raise ValueError('Wrong native label or price basis')
            if number(record['value'],positive=True)!=number(row['close'],positive=True) or number(payload['value'],positive=True)!=number(row['close'],positive=True):raise ValueError('Stored CLOSE/value mismatch')
            versions.setdefault(session,[]).append((sha,str(number(row['close'],positive=True))))
            member,line,native=parsed[sha][0];row.update(source_member=member,source_csv_line=line)
            stamp=native.get('TIMESTAMP',native.get('TradDt'))
            observed=None
            for fmt in ('%d-%b-%Y','%d-%b-%y','%Y-%m-%d'):
                try:observed=datetime.strptime(stamp,fmt).date().isoformat();break
                except ValueError:pass
            if observed!=session:raise ValueError('Native date mismatch')
            if native.get('SYMBOL',native.get('TckrSymb'))!=row['raw_symbol'] or native.get('SERIES',native.get('SctySrs'))!=row['trading_series']:raise ValueError('Native symbol/series mismatch')
            if native.get('ISIN',native.get('ISINCODE',''))!=row['raw_isin']:raise ValueError('Native ISIN mismatch')
            fields=dict(open=('OPEN','OpnPric'),high=('HIGH','HghPric'),low=('LOW','LwPric'),close=('CLOSE','ClsPric'),volume=('TOTTRDQTY','TtlTradgVol'),previous_close=('PREVCLOSE','PrvsClsgPric'))
            for field,(legacy,modern) in fields.items():
                if number(payload[field],positive=field=='close')!=number(native.get(legacy,native.get(modern)),positive=field=='close'):raise ValueError('Native payload field mismatch: '+field)
            row['native_close_verified']=True
            if row['raw_isin']=='':blank+=1
        except (KeyError,ValueError,TypeError,InvalidOperation) as exc:errors.append(str(exc))
        if errors:row['errors']=errors;failures.append(dict(session=session,source_sha256=sha,errors=errors))
        output.append(row)
    conflicting=[dict(session=s,versions=[dict(source_sha256=h,close=c) for h,c in v]) for s,v in sorted(versions.items()) if len({Decimal(c) for h,c in v})>1]
    duplicate_sessions=[s for s,v in sorted(versions.items()) if len(v)>1]
    relevant=[];retained=[]
    for c in conflicts:
        if c.get('status','unresolved')!='unresolved' or c.get('exchange','NSE')!='NSE' or c.get('symbol',symbol)!=symbol:continue
        if c.get('session') is None or requested_from<=c['session']<=requested_through:
            if not c.get('fields') or {str(field).lower() for field in c['fields']} & {'close','economic_identity','unit_basis'}:relevant.append(c)
            else:retained.append(dict(c,scope_disposition='NON_CLOSE_CONFLICT_GLOBALLY_UNRESOLVED'))
        else:retained.append(dict(c,scope_disposition='OUTSIDE_REQUESTED_INTERVAL'))
    state='BLOCKED' if failures or conflicting or duplicate_keys or relevant else 'REVIEW' if duplicate_sessions else 'VERIFIED'
    summary=dict(schema='daily-close-native-evidence-summary-v1',state=state,series_id=series_id,requested_from=requested_from,requested_through=requested_through,actual_from=records[0]['session'],actual_through=records[-1]['session'],observation_count=len(output),distinct_session_count=len({r['session'] for r in records}),source_count=len(sources),native_verified_count=sum(r['native_close_verified'] for r in output),blank_native_isin_count=blank,duplicate_keys=duplicate_keys,multiple_version_sessions=duplicate_sessions,conflicting_close_versions=conflicting,blocking_conflicts=relevant,retained_nonblocking_conflicts=retained,failures=failures,required_fields=['close'],ohlc_conflicts_cleared=False,exhaustive_session_calendar_certified=False,economic_returns_computed=False,prices_modified=False)
    return output,summary,{sha:value[1] for sha,value,error in checks if not error}


def build(snapshot, output, *, workers=4):
    snapshot=Path(snapshot);output=Path(output);output.mkdir(parents=True,exist_ok=True)
    shared_path=snapshot/'shared_verification.json';shared=json.loads(shared_path.read_text());db=snapshot/'market.sqlite3'
    with sqlite3.connect('file:'+str(db.resolve())+'?mode=ro',uri=True) as connection:
        connection.row_factory=sqlite3.Row
        records=[dict(r) for r in connection.execute("SELECT * FROM observations WHERE series_id=? AND session BETWEEN ? AND ? ORDER BY session,sha",('NSE:RELIANCE','2007-01-01','2019-12-31'))]
        metadata={r['sha']:dict(path=r['path'],metadata=json.loads(r['metadata'])) for r in connection.execute('SELECT * FROM sources') if r['sha'] in {x['sha'] for x in records}}
    candidate=Path('outputs/continuity-claims-20261216/combined_v2/candidate_result.json')
    conflicts=json.loads(candidate.read_text())['retained_nonblocking_conflicts']
    rows,summary,proof=verify_close_rows(records,shared['sources'],series_id='NSE:RELIANCE',requested_from='2007-01-01',requested_through='2019-12-31',workers=workers,conflicts=conflicts)
    for sha,p in proof.items():
        p['snapshot_source_record']=metadata[sha]
        if metadata[sha]['path']!=p['original_path'] or metadata[sha]['metadata']!=p['capture_metadata']:
            summary['failures'].append(dict(source_sha256=sha,error='Snapshot/shared source attribution mismatch'));summary['state']='BLOCKED'
    rows_artifact=dict(schema='daily-close-native-evidence-rows-v1',**{k:summary[k] for k in ('series_id','requested_from','requested_through','actual_from','actual_through')},rows=rows)
    inventory=dict(state=summary['state'],series_id=summary['series_id'],requested_from=summary['requested_from'],requested_through=summary['requested_through'],observation_count=len(rows),observation_digest_sha256=digest(encoded(rows)),frozen_observation_records_sha256=digest(encoded(records)))
    summary['observations_inventory']=inventory
    validation=dict(schema='daily-close-native-validation-v1',state=summary['state'],all_selected_versions_checked=True,sampling_used=False,all_payload_hashes_checked=True,native_payload_numeric_fields_checked=['open','high','low','close','volume','previous_close'],native_security_and_date_checked=True,blank_isins_preserved=True,no_conflict_resolution_or_adjustment=True,failures=summary['failures'],code_sha256=digest(Path(__file__).read_bytes()))
    artifacts={'rows.json':rows_artifact,'summary.json':summary,'source_proof.json':proof,'validation.json':validation}
    for name,value in artifacts.items():(output/name).write_bytes(encoded(value))
    inputs={str(p):dict(sha256=digest(p.read_bytes()),bytes=p.stat().st_size) for p in (db,shared_path,candidate,Path(__file__))}
    manifest=dict(schema='daily-close-native-evidence-manifest-v1',inputs=inputs,outputs={name:dict(sha256=digest((output/name).read_bytes()),bytes=(output/name).stat().st_size) for name in artifacts},native_source_hashes=sorted(proof),deterministic=True,worker_limit=workers)
    (output/'manifest.json').write_bytes(encoded(manifest))
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--snapshot',default='outputs/universe-readiness-20261215/snapshot');parser.add_argument('--output',default='outputs/daily-close-20261217/prices');parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args();print(json.dumps(build(args.snapshot,args.output,workers=args.workers),sort_keys=True))
