"""Resumable native Kite collection, isolated from released backtest datasets.

Only market-data GETs. A single coordinator owns SQLite writes; bounded workers
share one request-start limiter. Provider payloads are immutable gzip objects.
"""
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import csv
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[2]
HOME=ROOT/'data/kite_collection'
RATE=2.5
WORKERS=3


def now():return datetime.now(timezone.utc).isoformat()


def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write((json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode());temp=Path(f.name)
    os.replace(temp,path)


def connect(home=HOME):
    c=sqlite3.connect(Path(home)/'collection.sqlite3',timeout=45)
    c.row_factory=sqlite3.Row
    return c


def windows(start,end,days):
    """Nonoverlapping date-inclusive windows, latest first."""
    start=date.fromisoformat(start);end=date.fromisoformat(end);out=[]
    while end>=start:
        a=max(start,end-timedelta(days=days-1));out.append((str(a),str(end)));end=a-timedelta(days=1)
    return out


def bootstrap(home=HOME,through=None):
    home=Path(home);home.mkdir(parents=True,exist_ok=True)
    if (home/'plan.json').exists():return json.loads((home/'plan.json').read_text())
    capture=json.loads((home/'universe/latest_capture.json').read_text())
    body=Path(capture['source_file']).read_bytes()
    if hashlib.sha256(body).hexdigest()!=capture['sha256']:raise ValueError('Universe hash mismatch')
    roster=list(csv.DictReader(io.StringIO(body.decode('utf-8-sig'))))
    symbols=[r['Symbol'] for r in roster]
    if len(symbols)!=500 or len(set(symbols))!=500:raise ValueError('Expected exactly 500 unique frozen constituents')
    end=through or str(datetime.now(timezone(timedelta(hours=5,minutes=30))).date()-timedelta(days=1))
    plan=dict(schema='KITE_NATIVE_COLLECTION_V1',created_at=now(),through=end,
        universe_capture=capture,constituents=roster,universe_count=500,
        starts={'day':'2000-01-01','5minute':'2015-01-01'},
        max_calendar_days={'day':2000,'5minute':100},workers=WORKERS,requests_per_second=RATE,
        ordering='LATEST_WINDOW_FIRST_THEN_SYMBOL_THEN_INTERVAL',
        price_basis='KITE_PROVIDER_ADJUSTED_UNRECONCILED',
        request_completion_is_not_history_completeness=True,
        daily_intraday_range_flag_relative_threshold=.001,
        daily_intraday_range_flag_absolute_threshold=.05,
        expected_regular_five_minute_starts='09:15..15:25 IST; diagnostic template, not certified historical schedule',
        source_series_flags={'BE':'CURRENT_TRADE_TO_TRADE_INTRADAY_ELIGIBILITY_REVIEW','RR':'CURRENT_REIT_NOT_ORDINARY_EQUITY'},
        known_flags=[{'symbol':s,'session':d,'code':k} for s,d,k in [
            ('HDFCBANK','2019-09-18','PILOT_HIDDEN_MINUTE_ABSENCE_13_42'),
            ('HDFCBANK','2019-09-23','PILOT_MISSING_FIVE_MINUTE_15_15_15_20'),
            ('INFY','2019-09-18','PILOT_HIDDEN_MINUTE_ABSENCE_13_42'),
            ('INFY','2019-09-23','PILOT_MINUTE_ABSENCES_15_15_TO_15_28'),
            ('RELIANCE','2017-08-31..2017-09-14','PILOT_DAILY_INTRADAY_RANGE_BASIS_DIFFERENCE')]],
        raw_nse_database_unchanged=True,backtest_dataset_activation=False,
        data_is_personal_research_not_redistribution=True)
    c=connect(home)
    c.executescript('''PRAGMA journal_mode=WAL;
      CREATE TABLE tasks(id INTEGER PRIMARY KEY,symbol TEXT,interval TEXT,start TEXT,end TEXT,round INTEGER,
          status TEXT DEFAULT 'PENDING',attempts INTEGER DEFAULT 0,token TEXT,sha TEXT,rows INTEGER DEFAULT 0,
          updated TEXT,error TEXT,UNIQUE(symbol,interval,start,end));
      CREATE INDEX task_queue ON tasks(status,round,symbol,interval);
      CREATE INDEX task_symbol ON tasks(symbol,interval,status);
      CREATE TABLE sessions(symbol TEXT,interval TEXT,session TEXT,task_id INTEGER,open REAL,high REAL,low REAL,
          close REAL,volume REAL,bars INTEGER,missing INTEGER,outside INTEGER,invalid INTEGER,
          PRIMARY KEY(symbol,interval,session));
      CREATE INDEX session_compare ON sessions(symbol,session,interval);
      CREATE TABLE receipts(id INTEGER PRIMARY KEY,task_id INTEGER,url TEXT,status INTEGER,sha TEXT,retrieved TEXT,error TEXT);
      CREATE TABLE issues(id INTEGER PRIMARY KEY,task_id INTEGER,symbol TEXT,session TEXT,code TEXT,detail TEXT,
          UNIQUE(task_id,symbol,session,code));
      CREATE TABLE instrument_mapping(symbol TEXT PRIMARY KEY,token TEXT,payload TEXT,state TEXT);
    ''')
    for s in symbols:
        for interval,start in plan['starts'].items():
            for i,(a,b) in enumerate(windows(start,end,plan['max_calendar_days'][interval])):
                c.execute('INSERT INTO tasks(symbol,interval,start,end,round)VALUES(?,?,?,?,?)',(s,interval,a,b,i))
    for r in roster:
        if r['Series']!='EQ':
            c.execute('INSERT INTO issues(task_id,symbol,session,code,detail)VALUES(-1,?,?,?,?)',
                (r['Symbol'],'',plan['source_series_flags'].get(r['Series'],'CURRENT_NON_EQ_SERIES'),json.dumps(r)))
    for flag in plan['known_flags']:
        c.execute('INSERT INTO issues(task_id,symbol,session,code,detail)VALUES(-2,?,?,?,?)',
            (flag['symbol'],flag['session'],flag['code'],'Retained pilot evidence; no prices repaired.'))
    c.commit();plan['planned_chunks']=c.execute('SELECT COUNT(*) FROM tasks').fetchone()[0];c.close()
    atomic(home/'plan.json',plan)
    atomic(home/'runtime.json',dict(status='WAITING_FOR_LOGIN',updated=now(),auth_in_memory_only=True))
    return plan


class Limiter:
    def __init__(self,rate=RATE):self.spacing=1/rate;self.lock=threading.Lock();self.last=0.;self.after=0.
    def acquire(self):
        with self.lock:
            delay=max(self.last+self.spacing,self.after)-time.monotonic()
            if delay>0:time.sleep(delay)
            self.last=time.monotonic()
            return self.last
    def backoff(self,seconds):
        with self.lock:self.after=max(self.after,time.monotonic()+seconds)


class Client:
    def __init__(self,key,token):
        self.headers={'Authorization':f'token {key}:{token}','X-Kite-Version':'3','User-Agent':'Backtests-Native-Collector/1'}
        self.limiter=Limiter()
    def get(self,path,params=None):
        url='https://api.kite.trade'+path+('?' + urllib.parse.urlencode(params) if params else '')
        self.limiter.acquire();retrieved=now()
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=self.headers),timeout=70) as r:
                return dict(url=url,status=r.status,body=r.read(),retrieved=retrieved,error=None)
        except urllib.error.HTTPError as e:
            if e.code==429:self.limiter.backoff(10)
            return dict(url=url,status=e.code,body=None,retrieved=retrieved,error='HTTP_'+str(e.code))
        except (urllib.error.URLError,TimeoutError,OSError) as e:
            return dict(url=url,status=0,body=None,retrieved=retrieved,error=type(e).__name__)
    def close(self):self.headers.clear()


def select_instrument(directory,item):
    """Map declared current NSE series explicitly, never infer historical aliases."""
    symbol=item['Symbol'];series=item['Series']
    label=symbol if series=='EQ' else symbol+'-'+series
    matches=[x for x in directory if x['tradingsymbol']==label and x['exchange']=='NSE' and x['instrument_type']=='EQ']
    return matches


def object_write(home,body):
    sha=hashlib.sha256(body).hexdigest();path=Path(home)/'objects'/sha[:2]/(sha+'.json.gz')
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
            f.write(gzip.compress(body,compresslevel=5,mtime=0));temp=Path(f.name)
        try:
            try:os.link(temp,path)
            except FileExistsError:pass
        finally:temp.unlink(missing_ok=True)
    return sha


def inspect_rows(rows,interval,start,end):
    """Return descriptive session aggregates and flags; never repair source bars."""
    grouped={};issues=[];seen=set();previous=None
    for n,r in enumerate(rows):
        day=''
        try:
            t=datetime.fromisoformat(r[0]);day=t.date().isoformat()
            if not start<=day<=end:raise ValueError('OUTSIDE_REQUEST')
            if t.utcoffset()!=timedelta(hours=5,minutes=30):raise ValueError('TIMEZONE')
            key=t.isoformat()
            if key in seen:issues.append((day,'DUPLICATE_TIMESTAMP',key))
            if previous and t<previous:issues.append((day,'UNSORTED_TIMESTAMP',key))
            seen.add(key);previous=t
            o,h,l,c,v=map(float,r[1:6])
            if not all(math.isfinite(x) for x in [o,h,l,c,v]) or min(o,h,l,c)<=0 or v<0 or l>min(o,c) or h<max(o,c) or l>h:
                raise ValueError('INVALID_OHLCV')
            if interval=='5minute' and (t.second or (t.hour*60+t.minute-555)%5):issues.append((day,'MISALIGNED_FIVE_MINUTE',key))
            grouped.setdefault(day,[]).append((t,o,h,l,c,v))
        except (ValueError,TypeError,IndexError,OverflowError) as e:
            issues.append((day,'INVALID_BAR',f'row={n};reason={str(e)[:60]}'))
    sessions=[]
    for day,bars in grouped.items():
        ordered=sorted(bars);missing=outside=0
        if interval=='5minute':
            minutes={t.hour*60+t.minute for t,*_ in bars};expected=set(range(555,930,5))
            outside=len(minutes-expected);missing=len(expected-minutes)
            if outside:issues.append((day,'NONSTANDARD_SESSION_TEMPLATE',json.dumps({'outside_starts':sorted(minutes-expected),'regular_missing':missing})))
            elif missing:issues.append((day,'MISSING_REGULAR_FIVE_MINUTE_CANDIDATE',json.dumps({'starts':[f'{x//60:02}:{x%60:02}' for x in sorted(expected-minutes)],'calendar_or_no_trade_cause_unconfirmed':True})))
        elif len(bars)!=1:issues.append((day,'MULTIPLE_DAILY_BARS',str(len(bars))))
        sessions.append((day,ordered[0][1],max(x[2] for x in bars),min(x[3] for x in bars),ordered[-1][4],sum(x[5] for x in bars),len(bars),missing,outside,sum(x[0]==day and x[1]=='INVALID_BAR' for x in issues)))
    return sessions,issues


def status(home=HOME):
    home=Path(home);plan=json.loads((home/'plan.json').read_text());c=connect(home)
    counts=dict(c.execute('SELECT status,COUNT(*) FROM tasks GROUP BY status').fetchall())
    total=sum(counts.values());done=counts.get('COMPLETE',0)
    intervals={r['interval']:dict(r) for r in c.execute("SELECT interval,COUNT(*) planned,SUM(status='COMPLETE') complete,SUM(rows) candle_rows FROM tasks GROUP BY interval")}
    finished={r[0]:r[1] for r in c.execute("SELECT interval,COUNT(*) FROM(SELECT interval,symbol FROM tasks GROUP BY interval,symbol HAVING MIN(status='COMPLETE')=1)GROUP BY interval")}
    runtime=json.loads((home/'runtime.json').read_text())
    session_dates={r['interval']:dict(r) for r in c.execute('SELECT interval,MIN(session) first_observed,MAX(session) latest_observed,COUNT(*) stock_sessions FROM sessions GROUP BY interval')}
    for k,v in intervals.items():v['fully_requested_symbols']=finished.get(k,0)
    issue_rows=c.execute('SELECT code,COUNT(*) n FROM issues GROUP BY code').fetchall()
    flagged=c.execute('SELECT COUNT(DISTINCT symbol) FROM issues').fetchone()[0]
    recent=[dict(r) for r in c.execute("SELECT symbol,interval,start,end,status,rows,error,updated FROM tasks WHERE updated IS NOT NULL ORDER BY updated DESC,id DESC LIMIT 8")]
    c.close()
    return dict(runtime=runtime,universe=plan['universe_count'],planned_chunks=total,completed_chunks=done,
        request_completion_pct=round(100*done/total,3) if total else 0,
        request_remaining_pct=round(100*(total-done)/total,3) if total else 0,
        progress_denominator='Successfully captured and parsed request chunks / fixed planned chunks; NOT history completeness',
        counts=counts,intervals=intervals,observed=session_dates,
        issue_counts={r[0]:r[1] for r in issue_rows},flagged_symbols=flagged,recent=recent,
        dataset_activation=False,history_certified=False)


class Collector:
    def __init__(self,home=HOME):
        self.home=Path(home);self.plan=bootstrap(home);self.stop=threading.Event();self.client=None
    def runtime(self,state,**extra):atomic(self.home/'runtime.json',dict(status=state,updated=now(),**extra))
    def pause(self):self.stop.set()
    def map_instruments(self,c):
        r=self.client.get('/instruments/NSE')
        if r['status']!=200:raise RuntimeError('INSTRUMENT_DIRECTORY_HTTP_'+str(r['status']))
        sha=object_write(self.home,r['body']);c.execute('INSERT INTO receipts(task_id,url,status,sha,retrieved)VALUES(-1,?,?,?,?)',(r['url'],r['status'],sha,r['retrieved']))
        directory=list(csv.DictReader(io.StringIO(r['body'].decode('utf-8-sig'))))
        if not directory or not {'tradingsymbol','exchange','instrument_type','instrument_token'}<=set(directory[0]):
            raise ValueError('Unexpected instrument directory schema')
        for item in self.plan['constituents']:
            s=item['Symbol'];matches=select_instrument(directory,item)
            if len(matches)!=1:
                c.execute("UPDATE tasks SET status='UNMAPPED',updated=?,error='NO_UNIQUE_CURRENT_KITE_TOKEN' WHERE symbol=? AND status!='COMPLETE'",(now(),s))
                c.execute('INSERT OR REPLACE INTO issues(task_id,symbol,session,code,detail)VALUES(-3,?,?,?,?)',(s,'','UNMAPPED_CURRENT_KITE_SYMBOL',f'matches={len(matches)}'))
                c.execute('INSERT OR REPLACE INTO instrument_mapping VALUES(?,?,?,?)',(s,None,'{}','UNMAPPED'))
            else:
                x=matches[0]
                c.execute('INSERT OR REPLACE INTO instrument_mapping VALUES(?,?,?,?)',(s,x['instrument_token'],json.dumps(x),'CURRENT_SYMBOL_ONLY'))
                if item['Series']!='EQ':
                    c.execute('INSERT OR REPLACE INTO issues(task_id,symbol,session,code,detail)VALUES(-5,?,?,?,?)',(s,'','DECLARED_CURRENT_PROVIDER_SERIES_SUFFIX',json.dumps(dict(provider_symbol=x['tradingsymbol'],source_series=item['Series'],directory_sha256=sha,historical_continuity_certified=False))))
                c.execute("UPDATE tasks SET token=?,status='PENDING' WHERE symbol=? AND status='UNMAPPED'",(x['instrument_token'],s))
                c.execute("UPDATE tasks SET token=? WHERE symbol=? AND status!='COMPLETE'",(x['instrument_token'],s))
                c.execute("DELETE FROM issues WHERE task_id=-3 AND symbol=?",(s,))
        c.commit()
    def record(self,c,task,r):
        task_id=task['id'];sha=object_write(self.home,r['body']) if r['status']==200 else None
        c.execute('INSERT INTO receipts(task_id,url,status,sha,retrieved,error)VALUES(?,?,?,?,?,?)',(task_id,r['url'],r['status'],sha,r['retrieved'],r['error']))
        if r['status']!=200:
            attempts=task['attempts']+1
            new='PENDING' if r['status'] in [0,429,500,502,503,504] and attempts<4 else 'ERROR'
            if r['status'] in [401,403]:new='PENDING'
            c.execute('UPDATE tasks SET status=?,error=?,attempts=?,updated=? WHERE id=?',(new,r['error'],attempts,now(),task_id))
            c.commit();return 'AUTH_REQUIRED' if r['status'] in [401,403] else None
        try:
            payload=json.loads(r['body'])
            if payload.get('status')!='success' or not isinstance(payload['data']['candles'],list):raise ValueError()
            rows=payload['data']['candles'];sessions,issues=inspect_rows(rows,task['interval'],task['start'],task['end'])
        except (ValueError,KeyError,TypeError):
            c.execute("UPDATE tasks SET status='ERROR',sha=?,error='UNEXPECTED_CANDLE_RESPONSE',updated=?,attempts=attempts+1 WHERE id=?",(sha,now(),task_id));c.commit();return None
        for row in sessions:
            c.execute('INSERT INTO sessions VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(task['symbol'],task['interval'],row[0],task_id,*row[1:]))
        if not rows:issues.append(('', 'EMPTY_REQUEST_WINDOW','Provider returned zero candles; not a certified holiday or listing-date inference.'))
        for day,code,detail in issues:
            c.execute('INSERT OR REPLACE INTO issues(task_id,symbol,session,code,detail)VALUES(?,?,?,?,?)',(task_id,task['symbol'],day,code,detail))
        days=[x[0] for x in sessions]
        if days:
            comparisons=c.execute('''SELECT a.session,a.high,a.low,b.high,b.low FROM sessions a
              JOIN sessions b ON a.symbol=b.symbol AND a.session=b.session
              WHERE a.symbol=? AND a.interval='day' AND b.interval='5minute' AND a.session BETWEEN ? AND ?''',(task['symbol'],min(days),max(days))).fetchall()
            for day,dh,dl,ih,il in comparisons:
                if abs(dh-ih)>max(.05,.001*abs(dh)) or abs(dl-il)>max(.05,.001*abs(dl)):
                    c.execute('INSERT OR REPLACE INTO issues(task_id,symbol,session,code,detail)VALUES(-4,?,?,?,?)',(task['symbol'],day,'DAILY_INTRADAY_RANGE_DIFFERENCE_REVIEW',json.dumps(dict(daily_high=dh,intraday_high=ih,daily_low=dl,intraday_low=il,cause_unconfirmed=True))))
        c.execute("UPDATE tasks SET status='COMPLETE',sha=?,rows=?,updated=?,attempts=attempts+1,error=NULL WHERE id=?",(sha,len(rows),now(),task_id));c.commit();return None
    def fetch_task(self,task):
        return self.client.get(f"/instruments/historical/{task['token']}/{task['interval']}",dict(
            **{'from':task['start']+' 00:00:00','to':task['end']+' 23:59:59'},continuous=0,oi=0))
    def run(self,client):
        self.client=client;self.stop.clear();c=connect(self.home);started=time.monotonic();finished_this_run=0;reason=None
        self.runtime('RUNNING',started_at=now(),workers=WORKERS,requests_per_second=RATE)
        try:
            c.execute("UPDATE tasks SET status='PENDING' WHERE status='RUNNING'");c.commit()
            self.map_instruments(c)
            with ThreadPoolExecutor(max_workers=WORKERS) as pool:
                active={}
                while True:
                    if not self.stop.is_set():
                        for _ in range(WORKERS-len(active)):
                            row=c.execute("SELECT * FROM tasks WHERE status='PENDING' ORDER BY round,symbol,interval LIMIT 1").fetchone()
                            if row is None:break
                            task=dict(row);c.execute("UPDATE tasks SET status='RUNNING',updated=? WHERE id=?",(now(),task['id']));c.commit()
                            active[pool.submit(self.fetch_task,task)]=task
                    if not active:break
                    done,_=wait(active,timeout=1,return_when=FIRST_COMPLETED)
                    for future in done:
                        task=active.pop(future)
                        try:r=future.result()
                        except Exception as exc:r=dict(url='https://api.kite.trade/instruments/historical',status=0,body=None,retrieved=now(),error=type(exc).__name__)
                        found=self.record(c,task,r);finished_this_run+=1
                        if found:reason=found;self.stop.set()
                    if done and (finished_this_run%10==0 or self.stop.is_set()):
                        self.runtime('DRAINING' if self.stop.is_set() else 'RUNNING',completed_attempts_this_session=finished_this_run,
                            elapsed_seconds=round(time.monotonic()-started,1),workers=WORKERS,requests_per_second=RATE,
                            current_symbols=sorted({x['symbol'] for x in active.values()}))
                        atomic(self.home/'progress.json',status(self.home))
                    if finished_this_run%50==0 and shutil.disk_usage(self.home).free<5*1024**3:
                        reason='PAUSED_LOW_DISK';self.stop.set()
            counts=dict(c.execute('SELECT status,COUNT(*) FROM tasks GROUP BY status').fetchall())
            final=reason or ('PAUSED' if self.stop.is_set() else ('COMPLETE_WITH_EXCEPTIONS' if counts.get('ERROR') or counts.get('UNMAPPED') else 'COLLECTION_COMPLETE'))
            self.runtime(final,elapsed_seconds=round(time.monotonic()-started,1),completed_attempts_this_session=finished_this_run)
            atomic(self.home/'progress.json',status(self.home))
        except Exception as exc:
            self.runtime('FAILED',error_type=type(exc).__name__)
        finally:
            c.close()
            if reason=='AUTH_REQUIRED':client.close();self.client=None
