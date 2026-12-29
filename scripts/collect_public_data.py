"""Collect/store public NIFTY 500, commodity and FX histories. No strategies."""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import csv
from datetime import date, datetime, timedelta, timezone
import fcntl
import io
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import quote,urlencode
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.stock_history_scope import STOCK_START
from backtests.data_store import atomic_json,digest,utc_now
from backtests.market_provider import PublicHTTP,SourceError,source_date,windows
from backtests.public_collection import Warehouse,members,archive_rows,yahoo_rows,ecb_rows,fred_rows,worldbank_rows,fed_cross_rows

MEMBERS='https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv'
MASTER='https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv'
ECB='https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip'
FRED='https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXINUS&cosd=1900-01-01'
WB='https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx'
DAILY=[('GOLD','GC=F','Gold futures','USD per troy ounce'),('SILVER','SI=F','Silver futures','USD per troy ounce'),
       ('WTI','CL=F','WTI crude oil futures','USD per barrel'),('BRENT','BZ=F','Brent crude oil futures','USD per barrel'),
       ('COPPER','HG=F','Copper futures','USD per pound'),('NIFTY500','^CRSLDX','NIFTY 500 price index','index points')]


class Collector:
    def __init__(self,root,end,refresh=False):
        self.w=Warehouse(root);self.end=end;self.refresh=refresh
        self.http=PublicHTTP(self.w.sources)
        self.state=dict(status='RUNNING',scope='public_data_collection_only',started_at_utc=utc_now(),requested_through=end)
        self.state_path=self.w.root/'collection_status.json'
    def update(self,phase,**kwargs):
        self.state.update(phase=phase,**kwargs,updated_at_utc=utc_now());atomic_json(self.state_path,self.state)
        print(json.dumps(self.state),flush=True)
    def fetch(self,url):
        cap=self.http.get(url,refresh=self.refresh)
        body=self.w.sources.read_capture(cap);self.w.source(cap,body=body)
        return body,cap
    def save(self):
        self.w.db.commit();atomic_json(self.w.root/'coverage.json',self.w.summary())
    def macros(self):
        self.usgs_copper()
        self.usmint_copper()
        self.perth_chart()
        self.perth_metals()
        self.ecb_indicative()
        self.oil_spot()
        feeds=[('ecb',ECB),('fred',FRED),('worldbank',WB)]
        for kind,url in feeds:
            self.update(kind)
            try:
                body,cap=self.fetch(url);sha=cap['sha256'];parser=kind+'-v1-'+self.end
                if self.w.done(sha,parser):continue
                if kind=='ecb':
                    for sid,name,basis in [('FX:EURINR:ECB','EUR/INR','central_bank_reference'),('FX:USDINR:ECB_CROSS','USD/INR — ECB cross','same_date_reference_cross')]:
                        self.w.register(sid,name=name,asset_class='forex',frequency='daily',currency='INR',unit='INR per base currency',provider='ECB',price_basis=basis)
                    rows=ecb_rows(body,self.end)
                elif kind=='fred':
                    self.w.register('FX:USDINR:FRED',name='USD/INR — Fed H.10',asset_class='forex',frequency='daily',currency='INR',unit='INR per USD',provider='Federal Reserve / FRED',price_basis='NY_noon_reference')
                    rows=(('FX:USDINR:FRED',session,value,payload) for session,value,payload in fred_rows(body,self.end))
                else:
                    for key in ('GOLD','SILVER','COPPER','BRENT','WTI','OIL_AVERAGE'):
                        self.w.register('WB:'+key,name=key.replace('_',' ')+' — World Bank benchmark',asset_class='commodity',frequency='monthly',currency='USD',unit='Source workbook units retained per observation',provider='World Bank Pink Sheet',price_basis='monthly_average_nominal_USD')
                    rows=worldbank_rows(body,self.end)
                count=0
                with self.w.db:
                    for sid,session,value,payload in rows:count+=self.w.add(sid,session,sha,value,**payload)
                    self.w.receipt(sha,parser,count)
            except Exception as error:
                self.w.db.rollback();self.w.issue(url,'FEED_FAILED',dict(error=str(error)))
            self.save()
        self.fed_cross()
        period2=int(datetime.combine(date.fromisoformat(self.end)+timedelta(days=1),datetime.min.time(),tzinfo=timezone.utc).timestamp())
        for key,symbol,name,unit in DAILY:
            self.update('daily_series',series=symbol)
            url=f'https://query1.finance.yahoo.com/v8/finance/chart/{quote(symbol,safe="")}?period1=0&period2={period2}&interval=1d'
            try:
                body,cap=self.fetch(url);sha=cap['sha256'];parser='yahoo-daily-v1-'+self.end
                sid='INDEX:NIFTY500:YAHOO' if key=='NIFTY500' else 'FUTURES:'+key+':YAHOO'
                self.w.register(sid,name=name,asset_class='index' if key=='NIFTY500' else 'commodity',frequency='daily',currency='INR' if key=='NIFTY500' else 'USD',unit=unit,
                                provider='Yahoo Finance public chart',source_symbol=symbol,price_basis='provider_unadjusted_continuous_futures' if key!='NIFTY500' else 'price_index')
                if self.w.done(sha,parser):continue
                count=0
                with self.w.db:
                    for session,value,payload in yahoo_rows(body,symbol,self.end):
                        try:count+=self.w.add(sid,session,sha,value,**payload)
                        except ValueError as error:self.w.issue(sha,'ROW_QUARANTINED',dict(series=sid,session=session,error=str(error),raw_values=payload))
                    self.w.receipt(sha,parser,count)
            except Exception as error:
                self.w.db.rollback();self.w.issue(url,'FEED_FAILED',dict(error=str(error)))
            self.save()
        self.official_index()
    def usgs_copper(self):
        from backtests.usgs_copper import collect
        self.update('usgs_annual_copper')
        result=collect(self.w,self.end,self.refresh)
        self.save()
        return result

    def perth_chart(self):
        from backtests.perth_chart import collect
        self.update('perth_chart')
        results=collect(self.w,self.end,self.refresh)
        self.save()
        return results

    def usmint_copper(self):
        from backtests.usmint_copper import collect
        from backtests.usmint_copper_ranges import collect as collect_ranges
        from backtests.usmint_cathode import collect as collect_cathode
        self.update('historical_producer_copper')
        results=[]
        for importer in (collect,collect_ranges,collect_cathode):
            try:
                result=importer(self.w,self.end,self.refresh)
            except Exception as error:
                self.w.db.rollback()
                self.w.issue('US_MINT_COPPER','HISTORICAL_COPPER_SOURCE_REVIEW',dict(importer=importer.__module__,error=str(error)))
                result=dict(status='SOURCE_REVIEW',error=str(error))
            results.append(result)
        self.save()
        return results

    def ecb_indicative(self):
        from backtests.ecb_indicative import collect
        self.update('ecb_indicative_history')
        try:
            result=collect(self.w,self.end,self.refresh)
        except Exception as error:
            self.w.db.rollback()
            self.w.issue('ECB_SDMX','ECB_INDICATIVE_SOURCE_REVIEW',dict(error=str(error)))
            result=dict(status='SOURCE_REVIEW',error=str(error))
        self.save()
        return result

    def perth_metals(self):
        from backtests.perth_metals import collect
        self.update('perth_metals')
        results=collect(self.w,self.end,self.refresh)
        self.save()
        return results

    def oil_spot(self):
        """Import EIA spot assessments only when FRED and EIA dates/values agree."""
        from decimal import Decimal
        from backtests.oil_spot import SERIES, fred_spot_rows, eia_spot_rows
        results=[]
        for key,(code,name,eia_code) in SERIES.items():
            self.update('oil_spot',series=code)
            sid='SPOT:'+key+':EIA_FRED'
            try:
                body,cap=self.fetch('https://fred.stlouisfed.org/graph/fredgraph.csv?id='+code+'&cosd=1900-01-01')
                html,ecap=self.fetch('https://www.eia.gov/dnav/pet/hist/'+eia_code+'D.htm')
                rows=list(fred_spot_rows(body,code,self.end));eia=eia_spot_rows(html,self.end)
                values={d:Decimal(v) for d,v,_ in rows if v is not None}
                eia_values={d:Decimal(v) for d,v in eia.items() if v is not None}
                if not values or values!=eia_values:
                    raise ValueError('FRED/EIA daily values or available dates differ; no spot import')
                parser='eia-spot-v1-'+self.end;count=0
                self.w.register(sid,name=name,asset_class='commodity',frequency='daily',currency='USD',unit='USD per barrel',
                    provider='EIA via FRED',source_series=code,price_basis='EIA_daily_spot_assessment',instrument_type='spot_assessment',
                    publication_verification_source=ecap['url'])
                if not self.w.done(cap['sha256'],parser):
                    for day,value,payload in rows:count+=self.w.add(sid,day,cap['sha256'],value,**payload)
                    self.w.receipt(cap['sha256'],parser,count)
                self.w.db.commit()
                results.append(dict(series_id=sid,status='PASSED',inserted=count,priced_rows=len(values),missing_source_values=sum(v is None for _,v,_ in rows),
                    first=min(values),last=max(values),csv_capture=cap,eia_capture=ecap))
            except Exception as error:
                self.w.db.rollback();self.w.issue(sid,'OIL_SPOT_FEED_FAILED',dict(error=str(error)));self.w.db.commit()
                results.append(dict(series_id=sid,status='FAILED',error=str(error)))
            self.save()
        return results

    def official_index(self):
        sid='INDEX:NIFTY500:NSE'
        self.w.register(sid,name='NIFTY 500 price index — NSE',asset_class='index',frequency='daily',currency='INR',
                        unit='index points',provider='NSE public index history',price_basis='official_price_index')
        self.w.db.commit()
        for left,right in windows(date(1994,1,1),date.fromisoformat(self.end),75):
            end=right.isoformat()
            url='https://www.nseindia.com/api/historicalOR/indicesHistory?'+urlencode(dict(indexType='NIFTY 500',
                  **{'from':left.strftime('%d-%m-%Y'),'to':right.strftime('%d-%m-%Y')}))
            self.update('official_nifty500_index',window_start=left.isoformat(),window_end=end)
            try:
                body,cap=self.fetch(url);sha=cap['sha256'];parser='nse-index-window-v2-'+left.isoformat()+'-'+end
                if self.w.done(sha,parser):continue
                data=json.loads(body)
                if not isinstance(data.get('data'),list):raise SourceError('Index history schema changed')
                rows=data['data'];count=0
                for key in ('totalRecords','totalrecords'):
                    if key in data and int(data[key])>len(rows):raise SourceError('Truncated index response')
                with self.w.db:
                    for row in rows:
                        session=source_date(row['EOD_TIMESTAMP'])
                        if not left.isoformat()<=session<=end:raise SourceError('Index row outside requested window')
                        payload=dict(price_basis='official_price_index')
                        for dest,key in [('open','EOD_OPEN_INDEX_VAL'),('high','EOD_HIGH_INDEX_VAL'),('low','EOD_LOW_INDEX_VAL'),('close','EOD_CLOSE_INDEX_VAL')]:
                            if key in row:payload[dest]=row[key]
                        count+=self.w.add(sid,session,sha,row['EOD_CLOSE_INDEX_VAL'],**payload)
                    if not rows:self.w.issue(url,'INDEX_WINDOW_NO_OBSERVATIONS',dict(start=left.isoformat(),end=end))
                    self.w.receipt(sha,parser,count)
            except Exception as error:
                self.w.db.rollback();self.w.issue(url,'INDEX_WINDOW_FAILED',dict(start=left.isoformat(),end=end,error=str(error)));self.w.db.commit()
                if 'HTTP 403:' in str(error) or 'HTTP 429:' in str(error):break
        self.save()
    def fed_cross(self):
        self.update('fed_eurinr_cross')
        try:
            inr,icap=self.fetch(FRED)
            eur,ecap=self.fetch('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXUSEU&cosd=1900-01-01')
            lineage=dict(formula='DEXINUS * DEXUSEU',input_source_sha256=[icap['sha256'],ecap['sha256']])
            body=(json.dumps(lineage,sort_keys=True)+'\n').encode()
            cap=self.w.sources.capture('derived://fed-eurinr/'+digest(body),body)
            self.w.source(cap,body=body);sha=cap['sha256']
            sid='FX:EURINR:FED_CROSS'
            self.w.register(sid,name='EUR/INR — Fed same-date cross',asset_class='forex',frequency='daily',currency='INR',
                            unit='INR per EUR',provider='Federal Reserve / FRED inputs',price_basis='same_date_Fed_reference_cross',input_sources=lineage)
            if not self.w.done(sha,'fed-cross-v1-'+self.end):
                with self.w.db:
                    count=0
                    for session,value,payload in fed_cross_rows(inr,eur,self.end):count+=self.w.add(sid,session,sha,value,**payload)
                    self.w.receipt(sha,'fed-cross-v1-'+self.end,count)
        except Exception as error:
            self.w.db.rollback();self.w.issue('fed-eurinr-cross','FEED_FAILED',dict(error=str(error)))
        self.save()

    def universe(self):
        self.update('nifty500_membership')
        body,cap=self.fetch(MEMBERS);master,mcap=self.fetch(MASTER)
        universe=members(body,master);snapshot=cap['sha256']
        info=dict(snapshot_id=snapshot,observed_at_utc=cap['retrieved_at_utc'],source_url=MEMBERS,count=len(universe),
                  membership_basis='current_constituents_not_historical_membership',members=universe)
        self.w.db.execute('INSERT OR IGNORE INTO snapshots VALUES(?,?,?)',(snapshot,'nifty500',json.dumps(info,sort_keys=True)))
        for row in universe:
            self.w.register('NSE:'+row['symbol'],**row,asset_class='equity',frequency='daily',currency='INR',unit='INR per listed unit',
                            provider='NSE market-wide bhavcopy',price_basis='exchange_reported_unadjusted',membership_snapshot=snapshot)
        self.save();return universe,snapshot
    def ingest_archive(self,body,cap,universe,snapshot,path=None):
        sha=cap['sha256'];parser='nse-bhavcopy-v2-rr-identity-'+snapshot+'-from-'+STOCK_START
        if self.w.done(sha,parser):return 0
        self.w.source(cap,body=body if path is None else None,path=path)
        count=0
        for sid,session,value,payload in archive_rows(body,universe,self.end):
            if session<STOCK_START:continue
            try:count+=self.w.add(sid,session,sha,value,**payload)
            except ValueError as error:
                self.w.issue(sha,'ROW_QUARANTINED',dict(series=sid,session=session,error=str(error),raw_values=payload))
        self.w.receipt(sha,parser,count);return count
    def local_archives(self,universe,snapshot):
        paths=sorted((ROOT/'data/raw/RELIANCE').rglob('*bhavcopy*.zip'))
        dates=set();done=0
        self.update('reuse_nse_archives',files_total=len(paths),files_done=0)
        for i,path in enumerate(paths):
            found=re.search(r'(\d{8})',path.stem)
            if found and not STOCK_START<=datetime.strptime(found.group(1),'%Y%m%d').date().isoformat()<=self.end:continue
            meta=Path(str(path)+'.metadata.json')
            try:
                if not meta.exists():raise ValueError('Missing source provenance sidecar')
                cap=json.loads(meta.read_text());body=path.read_bytes()
                if not cap.get('sha256') or digest(body)!=cap['sha256']:raise ValueError('Archive checksum mismatch')
                if not ('nseindia' in cap.get('url','')):raise ValueError('Unexpected source identity')
                cap=dict(cap,sha256=cap['sha256'],bytes=len(body),imported_at_utc=utc_now())
                with self.w.db:count=self.ingest_archive(body,cap,universe,snapshot,path=path)
                found=re.search(r'(\d{8})',path.stem)
                if found:
                    session=datetime.strptime(found.group(1),'%Y%m%d').date().isoformat();dates.add(session)
                    self.w.db.execute("UPDATE archive_requests SET status='IMPORTED_LOCAL',detail=? WHERE session=? AND status='FAILED'",
                                      (json.dumps(dict(sha256=cap['sha256'],recovered_from_verified_local_source=str(path))),session))
                done+=1
            except Exception as error:
                self.w.db.rollback();self.w.issue(str(path),'ARCHIVE_IMPORT_FAILED',dict(error=str(error)));self.w.db.commit()
            if i%100==0:self.update('reuse_nse_archives',files_done=i+1,files_processed=done)
        self.save();return dates
    def backfill_unpriced_members(self,universe,snapshot):
        priced={r[0] for r in self.w.db.execute("SELECT DISTINCT series_id FROM observations WHERE series_id LIKE 'NSE:%'")}
        targets=[r for r in universe if 'NSE:'+r['symbol'] not in priced or r.get('series','EQ')!='EQ']
        if not targets:return
        self.update('backfill_unpriced_constituents',symbols=[r['symbol'] for r in targets])
        sources=list(self.w.db.execute('SELECT path,metadata FROM sources'))
        for i,(path,metadata) in enumerate(sources):
            cap=json.loads(metadata)
            if 'nseindia' not in cap.get('url','') or not cap.get('url','').endswith('.zip'):continue
            parser='nse-unpriced-members-v2-from-'+STOCK_START+'-'+snapshot+'-'+digest(json.dumps(sorted(r['symbol'] for r in targets)).encode())
            if self.w.done(cap['sha256'],parser):continue
            try:
                body=Path(path).read_bytes()
                if digest(body)!=cap['sha256']:raise ValueError('Archive checksum mismatch')
                with self.w.db:
                    count=0
                    for sid,session,value,payload in archive_rows(body,targets,self.end):
                        if session<STOCK_START:continue
                        count+=self.w.add(sid,session,cap['sha256'],value,**payload)
                    self.w.receipt(cap['sha256'],parser,count)
            except Exception as error:
                self.w.db.rollback();self.w.issue(cap['sha256'],'TARGETED_ARCHIVE_REVIEW',dict(error=str(error)));self.w.db.commit()
            if i%500==0:self.update('backfill_unpriced_constituents',sources_checked=i)
        self.save()
    def missing_archives(self,universe,snapshot,available,workers=4,retry=False):
        # Previously observed sessions are anchors, not a certified exchange calendar.
        price_path=ROOT/'data/processed/RELIANCE/daily_prices_nse.csv'
        expected={r['session_date'] for r in csv.DictReader(price_path.open()) if STOCK_START<=r['session_date']<=self.end}
        first=min(expected,default=STOCK_START)
        day=date.fromisoformat(STOCK_START)
        while day<date.fromisoformat(first):
            expected.add(day.isoformat());day+=timedelta(days=1)
        day=date.fromisoformat(max(expected,default=STOCK_START)) + timedelta(days=1)
        while day<=date.fromisoformat(self.end):
            if day.weekday()<5:expected.add(day.isoformat())
            day+=timedelta(days=1)
        from backtests.collection_calendar import request_candidates
        expected,calendar_review=request_candidates(expected,date.fromisoformat(STOCK_START),date.fromisoformat(self.end),
            self.w.root/'calendar_evidence',observed=available)
        atomic_json(self.w.root/'calendar_request_review.json',calendar_review)
        self.w.db.execute('CREATE TABLE IF NOT EXISTS archive_requests(session TEXT PRIMARY KEY,status TEXT,detail TEXT)')
        prior={r[0]:r[1] for r in self.w.db.execute('SELECT session,status FROM archive_requests')}
        recent=(date.fromisoformat(self.end)-timedelta(days=7)).isoformat()
        todo=[d for d in sorted(expected-available) if retry or prior.get(d) not in ('IMPORTED','IMPORTED_LOCAL','UNAVAILABLE')
              or (d>=recent and (prior.get(d)=='UNAVAILABLE' or self.refresh))]
        self.update('fetch_missing_nse_archives',requests_total=len(todo),requests_done=0)
        def fetch(day):
            d=date.fromisoformat(day)
            if d>=date(2024,7,8):url=f'https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip'
            else:
                month=d.strftime('%b').upper();url=f'https://nsearchives.nseindia.com/content/historical/EQUITIES/{d.year}/{month}/cm{d.day:02d}{month}{d.year}bhav.csv.zip'
            try:
                cap=PublicHTTP(self.w.sources).get(url,refresh=self.refresh)
                return day,cap,None
            except Exception as error:return day,None,str(error)
        done=0;halt=False;transient=0;iterator=iter(todo)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            pending={pool.submit(fetch,d) for d in [next(iterator,None) for _ in range(workers)] if d}
            while pending:
                finished,pending=wait(pending,return_when=FIRST_COMPLETED)
                for future in finished:
                    day,cap,error=future.result();done+=1
                    if cap:
                        try:
                            with self.w.db:
                                self.ingest_archive(self.w.sources.read_capture(cap),cap,universe,snapshot)
                                self.w.db.execute('INSERT OR REPLACE INTO archive_requests VALUES(?,?,?)',(day,'IMPORTED',json.dumps(cap)))
                            transient=0
                        except Exception as e:error='Parse failure: '+str(e)
                    if error:
                        status='UNAVAILABLE' if 'HTTP 404:' in error else 'FAILED'
                        self.w.db.execute('INSERT OR REPLACE INTO archive_requests VALUES(?,?,?)',(day,status,json.dumps(dict(error=error,attempted_at_utc=utc_now()))))
                        self.w.issue(day,'ARCHIVE_'+status,dict(error=error));self.w.db.commit()
                        if status=='FAILED':transient+=1
                        if 'HTTP 403:' in error or 'HTTP 429:' in error or transient>=3:halt=True
                    if not halt:
                        following=next(iterator,None)
                        if following:pending.add(pool.submit(fetch,following))
                    if done%10==0:self.update('fetch_missing_nse_archives',requests_done=done,source_refusal=halt)
        self.update('fetch_missing_nse_archives',requests_done=done,source_refusal=halt)
        self.save()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT/'data/public_collection')
    p.add_argument('--scope',choices=('all','macro','nifty500','index'),default='all')
    p.add_argument('--end',default=(datetime.now(ZoneInfo('Asia/Kolkata')).date()-timedelta(days=1)).isoformat())
    p.add_argument('--refresh',action='store_true');p.add_argument('--cached-archives-only',action='store_true')
    p.add_argument('--retry-unavailable',action='store_true');p.add_argument('--workers',type=int,choices=range(1,5),default=4)
    args=p.parse_args();date.fromisoformat(args.end)
    if args.end>=datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat():p.error('Only completed dates before today can be collected')
    args.root.mkdir(parents=True,exist_ok=True)
    lock=(args.root/'collector.lock').open('a')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:p.error('A collection is already running for this warehouse')
    c=Collector(args.root,args.end,args.refresh)
    try:
        if args.scope in ('all','macro'):c.macros()
        if args.scope=='index':c.official_index()
        if args.scope in ('all','nifty500'):
            universe,snapshot=c.universe();available=c.local_archives(universe,snapshot)
            if not args.cached_archives_only:c.missing_archives(universe,snapshot,available,args.workers,args.retry_unavailable)
            c.backfill_unpriced_members(universe,snapshot)
        c.save();c.update('complete',status='COMPLETED_WITH_COVERAGE_REVIEW',finished_at_utc=utc_now())
        print(json.dumps(c.w.summary(),indent=2))
    except Exception as error:
        c.w.db.rollback();c.update('failed',status='FAILED',error=str(error));raise
    finally:c.w.db.close();lock.close()


if __name__=='__main__':main()
