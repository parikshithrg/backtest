"""Reproduce a frozen1998AE batch from reviewed notices and cached NSE archives."""
from pathlib import Path
import argparse,sys,json,hashlib,fcntl
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from backtests.public_collection import Warehouse
from backtests.historical_ae import rows,validate_definition
from backtests.data_store import atomic_json,encoded,digest,utc_now
from audit_cross_exchange_coverage import fingerprint

def collect(plan,out):
    if (out/'collection_result.json').exists():raise ValueError('Frozen result exists; use a new output folder for replay')
    definition=json.loads((ROOT/'data/public_collection/series_evidence/nse_ae_1998.json').read_text());native=validate_definition(definition)
    bindings=json.loads((plan/'bindings.json').read_text());archives=json.loads((plan/'staged_source_archives.json').read_text())
    if bindings.get('schema')!='historical-segment-bindings-v1' or len(bindings['parent_metadata'])!=500:raise ValueError('Unreviewed parent bindings')
    out.mkdir(parents=True,exist_ok=True)
    with (ROOT/'data/public_collection/collector.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);w=Warehouse(ROOT/'data/public_collection')
        try:
            baseline=json.loads((out/'baseline.json').read_text()) if (out/'baseline.json').exists() else fingerprint(w.db)
            if baseline['source_versions']!=w.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0]:raise ValueError('Stale frozen baseline')
            baseline['max_rowid']=w.db.execute('SELECT MAX(rowid) FROM observations').fetchone()[0];atomic_json(out/'baseline_details.json',baseline);atomic_json(out/'coverage_before.json',w.summary())
            w.source(definition['source_capture'],path=definition['source_path'])
            db=encoded(definition);bb=encoded(bindings);dc=w.sources.capture('derived://historical-ae-definition/'+digest(db),db);bc=w.sources.capture('derived://historical-ae-bindings/'+digest(bb),bb)
            w.source(dc,body=db);w.source(bc,body=bb);parser='historical-ae-v1-'+dc['sha256']+'-'+bc['sha256'];inserted=0;reports=[];reviews=[];registered=set()
            for a in archives:
                body=Path(a['path']).read_bytes()
                if hashlib.sha256(body).hexdigest()!=a['sha256'] or not w.db.execute('SELECT 1 FROM sources WHERE sha=?',(a['sha256'],)).fetchone():raise ValueError('Archive source checksum/registration mismatch')
                parsed=list(rows(body,bindings,definition,a['sessions'],reviews));count=0
                with w.db:
                    for sid,day,value,payload in parsed:
                        parent=payload['related_nse_series'][4:];meta=bindings['parent_metadata'][parent]
                        if sid not in registered:
                            w.register(sid,name=meta['name']+' — historical AE depository segment',symbol=parent,related_nse_series='NSE:'+parent,
                                asset_class='equity_alternate_market_segment',frequency='daily',currency='INR',unit=payload['unit'],exchange='NSE',trading_series='AE',provider='NSE official bhavcopy',
                                price_basis=payload['price_basis'],market_segment=definition['description'],settlement_basis='rolling_T_plus_5',identity_status='historical_symbol_link_economic_continuity_unverified',
                                definition_source_sha256=definition['source_sha256'],definition_policy_sha256=dc['sha256'],identity_bindings_sha256=bc['sha256'],scope_start='1998-01-15',scope_end='1998-12-31',
                                scope_limit='Separate segment only. No ordinary-equity splice, historical ISIN invention, economic continuity or exhaustive amendment certification.')
                            registered.add(sid)
                        payload.update(definition_policy_sha256=dc['sha256'],identity_bindings_sha256=bc['sha256'])
                        count+=w.add(sid,day,a['sha256'],value,**payload)
                    w.receipt(a['sha256'],parser,count)
                inserted+=count;reports.append(dict(archive_sha256=a['sha256'],sessions=a['sessions'],priced_rows=len(parsed),inserted=count));
            w.db.commit();summary=w.summary();atomic_json(w.root/'coverage.json',summary);atomic_json(out/'coverage_after.json',summary)
            result=dict(status='COMPLETED_SEPARATE_SEGMENT_COLLECTION',scope_start='1998-01-15',scope_end='1998-12-31',inserted_source_versions=inserted,series=len(registered),archives_verified=len(reports),parsed_rows=sum(r['priced_rows'] for r in reports),identity_review_rows=len(reviews),archive_results=reports,reviews=reviews,definition_capture=dc,identity_bindings_capture=bc,native_definition_capture=definition['source_capture'],finished_at_utc=utc_now())
            atomic_json(out/'collection_result.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ('archive_results','reviews','definition_capture','identity_bindings_capture','native_definition_capture')},indent=2))
        finally:w.db.close()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();collect(a.plan.resolve(),a.output.resolve())
