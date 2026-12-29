"""Preserve unresolved raw AE rows without inventing issuer/security mappings."""
import argparse, csv, hashlib, io, json, sqlite3, sys, zipfile
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import atomic_json, encoded, immutable_write
from backtests.market_provider import source_date

def stage(queue_path, archives_path, out):
    queue=json.loads(queue_path.read_text()); expected={x['raw_symbol']:x for x in queue}
    if len(expected)!=len(queue): raise ValueError('Duplicate queue symbol')
    archives=json.loads(archives_path.read_text()); rows=[]; verified=[]; seen=set()
    db=sqlite3.connect((ROOT/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
    before=db.execute('select count(*) from observations').fetchone()[0]
    changes=[(json.loads(m),sha) for m,sha in db.execute('select metadata,source_sha256 from symbol_changes')]
    current={i[4:] for (i,) in db.execute("select id from series where id like 'NSE:%'")}
    for a in archives:
        body=Path(a['path']).read_bytes()
        if hashlib.sha256(body).hexdigest()!=a['sha256']: raise ValueError('Archive hash mismatch')
        if not db.execute('select 1 from sources where sha=?',(a['sha256'],)).fetchone(): raise ValueError('Unregistered archive')
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            names=[n for n in z.namelist() if n.lower().endswith('.csv')]
            if len(names)!=1: raise ValueError('Ambiguous archive CSV')
            for line,r in enumerate(csv.DictReader(io.StringIO(z.read(names[0]).decode('utf-8-sig'))),2):
                s=r['SYMBOL'].strip()
                if r['SERIES'].strip()!='AE' or s not in expected: continue
                day=source_date(r['TIMESTAMP'].strip())
                if day not in a['sessions']: raise ValueError('Archive date mismatch')
                if not '1998-01-15'<=day<='1998-12-31': continue
                key=(a['sha256'],line)
                if key in seen: raise ValueError('Duplicate source row')
                seen.add(key)
                rows.append(dict(raw_symbol=s,session=day,source_sha256=a['sha256'],source_path=a['path'],source_url=a['url'],source_row=line,raw=r,status='QUARANTINED_IDENTITY_UNVERIFIED',admitted_to_prices=False))
        verified.append(a['sha256'])
    actual=Counter(x['raw_symbol'] for x in rows)
    if actual!=Counter({s:r['raw_ae_rows'] for s,r in expected.items()}): raise ValueError('Queue row counts differ')
    summaries=[];source_hashes={}
    for s,r in expected.items():
        matching=[x for x in rows if x['raw_symbol']==s]
        if min(x['session'] for x in matching)!=r['first'] or max(x['session'] for x in matching)!=r['last']: raise ValueError('Queue dates differ')
        node=s; chain=[];visited=set(); ambiguous=False
        while node not in visited:
            visited.add(node);opts=[(m,sha) for m,sha in changes if m['old']==node]
            unique={encoded(m) for m,sha in opts}
            if len(unique)>1: ambiguous=True;break
            if not opts:break
            m,sha=opts[0]
            for _,source in opts:
                path=db.execute('select path from sources where sha=?',(source,)).fetchone()
                if not path or hashlib.sha256(Path(path[0]).read_bytes()).hexdigest()!=source: raise ValueError('Symbol source hash mismatch')
                source_hashes[source]=path[0]
            chain.append(dict(**m,source_sha256=sha));node=m['new']
        if chain and node in {x['old'] for x in chain}: ambiguous=True
        summaries.append(dict(**r,registered_symbol_changes=chain,terminal_recorded_symbol=node,terminal_in_current_snapshot=node in current,scope_status='RECORDED_TICKER_CHAIN_OUTSIDE_CURRENT_SNAPSHOT' if chain and not ambiguous and node not in current else 'IDENTITY_REQUIRES_REVIEW',economic_continuity_verified=False,active_listing_verified=False))
    after=db.execute('select count(*) from observations').fetchone()[0]; db.close()
    if before!=after:raise ValueError('Warehouse changed during read-only staging')
    rows.sort(key=lambda r:(r['raw_symbol'],r['session'],r['source_sha256'],r['source_row']))
    out.mkdir(parents=True,exist_ok=True)
    raw=b''.join(encoded(r) for r in rows); immutable_write(out/'quarantined_raw_rows.jsonl',raw)
    immutable_write(out/'symbol_review.json',encoded(summaries))
    report=dict(status='VERIFIED_RAW_STAGING_ONLY',raw_rows=len(rows),symbols=len(expected),archives_verified=len(verified),source_hashes=source_hashes,rows_sha256=hashlib.sha256(raw).hexdigest(),queue_sha256=hashlib.sha256(queue_path.read_bytes()).hexdigest(),registered_ticker_chain_symbols=sum(bool(x['registered_symbol_changes']) for x in summaries),ticker_chain_rows=sum(x['raw_ae_rows'] for x in summaries if x['registered_symbol_changes']),warehouse_versions_before=before,warehouse_versions_after=after,new_price_observations=0,identity_cases_closed=0,network_requests=0)
    atomic_json(out/'verification.json',report)
    print(json.dumps(report,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--queue',type=Path,required=True);p.add_argument('--archives',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();stage(a.queue,a.archives,a.output)
