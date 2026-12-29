"""Recover raw NSE quotes under official former symbols; no price adjustments."""
import argparse
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta
import fcntl
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import atomic_json,digest,encoded,utc_now
from backtests.market_provider import PublicHTTP
from backtests.public_collection import Warehouse,archive_rows
from backtests.symbol_history import URL,parse_changes,build_links,resolve_alias


def recover(warehouse,register_capture,register_body,end,progress=None):
    w=warehouse
    w.source(register_capture,body=register_body)
    changes,invalid=parse_changes(register_body)
    snapshots=[json.loads(r[0]) for r in w.db.execute("SELECT metadata FROM snapshots WHERE kind='nifty500'")]
    if not snapshots:raise ValueError('Collect the official NIFTY 500 membership first')
    membership=max(snapshots,key=lambda s:s['observed_at_utc']);universe=membership['members']
    asof=register_capture['retrieved_at_utc'][:10]
    links,reviews=build_links(changes,universe,asof)
    plan=dict(algorithm='dated-symbol-gap-collection-v1',register_sha256=register_capture['sha256'],
              membership_snapshot=membership['snapshot_id'],requested_end=end,links=links)
    plan_id=digest(encoded(plan));plan.update(plan_id=plan_id,as_of=asof,reviews=reviews,unparsed_register_rows=invalid)
    w.db.executescript('''CREATE TABLE IF NOT EXISTS symbol_changes(
      change_id TEXT,source_sha256 TEXT,metadata TEXT,PRIMARY KEY(change_id,source_sha256));''')
    for c in changes:
        w.db.execute('INSERT OR IGNORE INTO symbol_changes VALUES(?,?,?)',(c['change_id'],register_capture['sha256'],json.dumps(c,sort_keys=True)))
    w.db.execute('INSERT OR IGNORE INTO snapshots VALUES(?,?,?)',(plan_id,'symbol_alias_plan',json.dumps(plan,sort_keys=True)))
    for issue in invalid:w.issue(register_capture['sha256'],'SYMBOL_REGISTER_ROW_REVIEW',issue)
    for issue in reviews:w.issue(register_capture['sha256'],'SYMBOL_LINK_REVIEW',issue)
    w.db.commit()
    if progress:progress(dict(phase='symbol_history_plan',links=len(links),targets=len({l['current'] for l in links}),plan_id=plan_id))
    links_by_symbol=defaultdict(list)
    for link in links:links_by_symbol[link['old']].append(link)
    targets={l['current'] for l in links}
    # Baseline excludes earlier alias recoveries, making interrupted runs repeatable.
    baseline={}
    for current in targets:
        baseline[current]={r[0] for r in w.db.execute("SELECT DISTINCT session FROM observations WHERE series_id=? AND COALESCE(json_extract(payload,'$.identity_status'),'') != 'official_symbol_link_economic_continuity_unverified'",('NSE:'+current,))}
    known_isins={m['isin']:m['symbol'] for m in universe}
    proxies=[dict(symbol=s,isin=None,series=ls[0].get('series','EQ')) for s,ls in links_by_symbol.items()]
    sources=[]
    for sha,path,meta in w.db.execute('SELECT sha,path,metadata FROM sources'):
        cap=json.loads(meta);url=cap.get('url','')
        if 'bhav.csv.zip' in url or 'BhavCopy_NSE_CM' in url:sources.append((sha,path,cap))
    sources.sort(key=lambda s:s[2].get('url',''))
    before={sid:(n,first,last) for sid,n,first,last in w.db.execute('SELECT series_id,COUNT(DISTINCT session),MIN(session),MAX(session) FROM observations GROUP BY series_id')}
    inserted=0;skipped=0;counts=Counter();failures=0;receipt='symbol-gap-v1-'+plan_id
    for index,(sha,path,cap) in enumerate(sources):
        if w.done(sha,receipt):
            skipped+=1;continue
        try:
            body=Path(path).read_bytes()
            if digest(body)!=sha:raise ValueError('Raw source checksum mismatch')
            with w.db:
                added=0
                for _,session,value,payload in archive_rows(body,proxies,end):
                    raw_symbol=payload['raw_symbol']
                    link,problem=resolve_alias(links_by_symbol[raw_symbol],raw_symbol,session,payload.get('raw_isin'),known_isins)
                    if problem:
                        w.issue(sha,problem,dict(raw_symbol=raw_symbol,session=session,raw_isin=payload.get('raw_isin')));continue
                    if link is None or session in baseline[link['current']]:continue
                    payload.update(identity_status='official_symbol_link_economic_continuity_unverified',
                                   identity_change_ids=link['change_ids'])
                    try:
                        count=w.add('NSE:'+link['current'],session,sha,value,**payload)
                        added+=count;counts[link['current']]+=count
                    except ValueError as error:w.issue(sha,'SYMBOL_RECOVERY_ROW_REVIEW',dict(session=session,raw_symbol=raw_symbol,error=str(error)))
                w.receipt(sha,receipt,added)
            inserted+=added
        except Exception as error:
            w.db.rollback();w.issue(sha,'SYMBOL_ARCHIVE_REVIEW',dict(path=path,error=str(error)));w.db.commit();failures+=1
        if progress and index%100==0:progress(dict(phase='symbol_history_backfill',sources_done=index+1,sources_total=len(sources),inserted_source_versions=inserted))
    after={sid:(n,first,last) for sid,n,first,last in w.db.execute('SELECT series_id,COUNT(DISTINCT session),MIN(session),MAX(session) FROM observations GROUP BY series_id')}
    improvements=[]
    for current in sorted(targets):
        sid='NSE:'+current;b=before.get(sid,(0,None,None));a=after.get(sid,(0,None,None))
        if a[0]>b[0]:improvements.append(dict(symbol=current,added_sessions=a[0]-b[0],before_first=b[1],after_first=a[1],
                                              before_rows=b[0],after_rows=a[0],last=a[2]))
    result=dict(plan_id=plan_id,register_sha256=register_capture['sha256'],register_changes=len(changes),
                register_rows_requiring_review=len(invalid),dated_links=len(links),target_instruments=len(targets),
                inserted_source_versions=inserted,added_distinct_sessions=sum(r['added_sessions'] for r in improvements),
                instruments_improved=len(improvements),improvements=improvements,skipped_completed_sources=skipped,
                source_failures=failures,generated_at_utc=utc_now(),
                scope='Raw historical quote recovery only; symbol links do not certify economic continuity or adjust prices.')
    atomic_json(w.root/'symbol_history.json',dict(plan=plan,result=result))
    atomic_json(w.root/'coverage.json',w.summary())
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT/'data/public_collection')
    p.add_argument('--end',default=(datetime.now(ZoneInfo('Asia/Kolkata')).date()-timedelta(days=1)).isoformat())
    p.add_argument('--refresh',action='store_true');args=p.parse_args();date.fromisoformat(args.end)
    args.root.mkdir(parents=True,exist_ok=True);lock=(args.root/'collector.lock').open('a')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:p.error('Another collection is running')
    w=Warehouse(args.root);status=dict(status='RUNNING',scope='public_data_collection_only',started_at_utc=utc_now(),requested_through=args.end)
    def progress(event):
        status.update(event,updated_at_utc=utc_now());atomic_json(w.root/'collection_status.json',status);print(json.dumps(status),flush=True)
    try:
        progress(dict(phase='official_symbol_register'))
        cap=PublicHTTP(w.sources).get(URL,refresh=args.refresh)
        result=recover(w,cap,w.sources.read_capture(cap),args.end,progress)
        progress(dict(status='COMPLETED_WITH_COVERAGE_REVIEW',phase='complete',finished_at_utc=utc_now(),
                      added_sessions=result['added_distinct_sessions'],instruments_improved=result['instruments_improved']))
        print(json.dumps(result,indent=2))
    except Exception as error:
        w.db.rollback();progress(dict(status='FAILED',error=str(error)));raise
    finally:w.db.close();lock.close()


if __name__=='__main__':main()
