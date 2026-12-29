"""Small, isolated, read-only Kite market-data pilot; no orders or warehouse writes.

Run python3 scripts/kite_coverage_pilot.py and open http://127.0.0.1:8522.
Credentials are accepted locally and retained only in worker memory.
"""
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode, urlsplit, parse_qs
import csv
import hashlib
import io
import json
import secrets
import sqlite3
import threading
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SYMBOLS = ['RELIANCE', 'INFY', 'HDFCBANK', 'ITC', 'DMART']
# Candidate boundaries: verify against local source events; not asserted certificates.
EVENTS = {'RELIANCE': ['2017-09-07', '2024-10-28'], 'INFY': ['2018-09-04'],
          'HDFCBANK': ['2019-09-19'], 'ITC': ['2016-07-04'], 'DMART': []}
STATE = {'status': 'WAITING_FOR_LOGIN', 'completed_requests': 0}
LOCK = threading.Lock()
CSRF = secrets.token_urlsafe(32)


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True) + '\n')
    tmp.replace(path)


def minute_checks(rows):
    by_day = {}
    invalid = []
    stamps = []
    for r in rows:
        try:
            dt = datetime.fromisoformat(r[0])
            o, h, l, c, v = map(float, r[1:6])
            if dt.utcoffset() != timedelta(hours=5, minutes=30):
                raise ValueError('timezone')
            if min(o, h, l, c) <= 0 or l > min(o, c) or h < max(o, c) or l > h or v < 0:
                raise ValueError('OHLCV')
            stamps.append(r[0])
            by_day.setdefault(dt.date().isoformat(), []).append((dt, r))
        except (ValueError, TypeError, IndexError):
            invalid.append(r)
    days = []
    for day, bars in sorted(by_day.items()):
        regular = {dt.hour * 60 + dt.minute for dt, _ in bars if 555 <= dt.hour * 60 + dt.minute < 930}
        missing = sorted(set(range(555, 930)) - regular)
        days.append({'session': day, 'bars': len(bars), 'regular_minutes': len(regular),
                     'candidate_missing_regular_minutes': [f'{m//60:02}:{m%60:02}' for m in missing],
                     'first': min(dt for dt, _ in bars).isoformat(),
                     'last': max(dt for dt, _ in bars).isoformat(),
                     'outside_regular_bars': sum(not (555 <= dt.hour*60+dt.minute < 930) for dt, _ in bars)})
    return {'invalid_rows': invalid, 'duplicate_timestamps': len(stamps)-len(set(stamps)),
            'timestamps_sorted': stamps == sorted(stamps), 'sessions': days,
            'limitation': '375-minute template is diagnostic only; no-trade minutes, special sessions and suspensions require independent evidence.'}


class Pilot:
    def __init__(self, key, token):
        self.headers = {'Authorization': f'token {key}:{token}', 'X-Kite-Version': '3'}
        self.out = ROOT / 'outputs' / ('kite-coverage-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
        self.out.mkdir(parents=True)
        self.last = 0
        self.receipts = []

    def fetch(self, path, params=None, raw_csv=False):
        time.sleep(max(0, .40 - (time.monotonic() - self.last)))
        self.last = time.monotonic()
        url = 'https://api.kite.trade' + path + ('?' + urlencode(params) if params else '')
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=self.headers), timeout=60) as r:
                body, status = r.read(), r.status
        except urllib.error.HTTPError as exc:
            # Retain only status; never log authentication response bodies.
            self.receipts.append({'path': path, 'params': params, 'http_status': exc.code,
                                  'retrieved_at': datetime.now(timezone.utc).isoformat()})
            save(self.out/'receipts.json', self.receipts)
            raise RuntimeError(f'Kite HTTP {exc.code}; request stopped') from None
        sha = hashlib.sha256(body).hexdigest()
        raw = self.out/'raw'/sha
        raw.parent.mkdir(exist_ok=True)
        if not raw.exists(): raw.write_bytes(body)
        self.receipts.append({'path': path, 'params': params, 'http_status': status, 'sha256': sha,
                              'retrieved_at': datetime.now(timezone.utc).isoformat()})
        save(self.out/'receipts.json', self.receipts)
        with LOCK: STATE.update(completed_requests=len(self.receipts), output=str(self.out))
        if raw_csv: return list(csv.DictReader(io.StringIO(body.decode())))
        payload = json.loads(body)
        if payload.get('status') != 'success': raise RuntimeError('Kite response was not successful')
        return payload['data']

    def candles(self, token, interval, start, end):
        return self.fetch(f'/instruments/historical/{token}/{interval}',
                          {'from': str(start)+' 00:00:00', 'to': str(end)+' 23:59:59',
                           'continuous': 0, 'oi': 0})['candles']

    def run(self):
        config = {'symbols': SYMBOLS, 'earliest_search_from': '2000-01-01',
                  'earliest_search_to': str(min(date.today()-timedelta(days=1), date(2026,12,24))),
                  'interval': 'minute', 'window_calendar_days': 60,
                  'sample_windows': [['2024-06-03', '2024-06-14'], ['2026-12-14', '2026-12-24']],
                  'candidate_action_boundaries': EVENTS, 'strategy_runs': 0,
                  'warehouse_writes': False, 'credential_storage': False,
                  'no_market_orders': True, 'full_universe_collection': False}
        save(self.out/'config.json', config)
        directory = self.fetch('/instruments/NSE', raw_csv=True)
        instruments = {r['tradingsymbol']: r for r in directory if r['tradingsymbol'] in SYMBOLS and r['instrument_type']=='EQ'}
        missing = sorted(set(SYMBOLS)-set(instruments))
        if missing: raise RuntimeError('Instrument directory missing: '+','.join(missing))
        report = {'config': config, 'stocks': {}, 'state': 'RUNNING',
                  'limitations': ['Small stratified pilot, not universe certification.',
                     'Earliest observed since 2000; pre-2000 not queried.',
                     'Only sampled later windows checked for gaps; entire history not downloaded.',
                     'Provider prices may be retrospectively adjusted; no factors applied here.',
                     'Daily official close can differ from final minute due to closing auction/methodology.']}
        db = sqlite3.connect((ROOT/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro', uri=True)
        try:
            for symbol in SYMBOLS:
                with LOCK: STATE.update(symbol=symbol, stage='EARLIEST_MINUTE_SEARCH')
                token = instruments[symbol]['instrument_token']
                item = {'instrument': instruments[symbol], 'earliest_search': [], 'sample_checks': [], 'action_comparisons': []}
                report['stocks'][symbol] = item
                start, horizon = date(2000,1,1), date.fromisoformat(config['earliest_search_to'])
                while start <= horizon:
                    end = min(start+timedelta(days=59), horizon)
                    rows = self.candles(token, 'minute', start, end)
                    item['earliest_search'].append({'from': str(start), 'to': str(end), 'rows': len(rows)})
                    if rows:
                        item['earliest_observed_minute'] = min(r[0] for r in rows)
                        item['earliest_window_check'] = minute_checks(rows)
                        break
                    start = end+timedelta(days=1)
                save(self.out/'report.json', report)
                with LOCK: STATE.update(stage='SAMPLED_GAPS_AND_ACTIONS')
                for a,b in config['sample_windows']:
                    if date.fromisoformat(a)>horizon: continue
                    b=min(b,str(horizon))
                    rows=self.candles(token,'minute',a,b)
                    check=minute_checks(rows)
                    expected=[r[0] for r in db.execute('SELECT DISTINCT session FROM observations WHERE series_id=? AND session BETWEEN ? AND ? ORDER BY session',('NSE:'+symbol,a,b))]
                    observed={s['session'] for s in check['sessions']}
                    check.update(window=[a,b], raw_nse_observed_sessions=expected,
                                 raw_nse_sessions_without_kite_minutes=sorted(set(expected)-observed))
                    item['sample_checks'].append(check)
                for event in EVENTS[symbol]:
                    d=date.fromisoformat(event)
                    a,b=str(d-timedelta(days=7)),str(d+timedelta(days=7))
                    if d>horizon: continue
                    daily=self.candles(token,'day',a,b)
                    minute=self.candles(token,'minute',a,b)
                    grouped={}
                    for row in minute: grouped.setdefault(row[0][:10],[]).append(row)
                    comparison=[]
                    for bar in daily:
                        day=bar[0][:10]
                        refs=[{'sha256':r[0], 'payload':json.loads(r[1])} for r in db.execute('SELECT sha,payload FROM observations WHERE series_id=? AND session=?',('NSE:'+symbol,day))]
                        for ref in refs:
                            rawclose=float(ref['payload']['close'])
                            ref['kite_daily_to_raw_close_ratio']=float(bar[4])/rawclose if rawclose else None
                        mb=grouped.get(day,[])
                        comparison.append({'session':day,'kite_daily':bar,'raw_nse_versions':refs,
                            'minute_aggregate':None if not mb else {'open':mb[0][1],'high':max(r[2] for r in mb), 'low':min(r[3] for r in mb),'last_minute_close':mb[-1][4],'volume':sum(r[5] for r in mb)}})
                    item['action_comparisons'].append({'candidate_event_date':event,
                        'event_status':'CANDIDATE_BOUNDARY_NOT_ACTION_CERTIFICATION',
                        'comparisons':comparison,'minute_check':minute_checks(minute)})
                save(self.out/'report.json',report)
            report['state']='COMPLETE'
            save(self.out/'report.json',report)
            lines=['# Kite coverage pilot', '', 'No strategy runs. No warehouse publication.', '',
                   '| Stock | Earliest observed minute since 2000 | Sample NSE sessions absent from Kite | Invalid sampled bars |',
                   '|---|---|---:|---:|']
            for symbol,item in report['stocks'].items():
                checks=item['sample_checks']
                lines.append(f"| {symbol} | {item.get('earliest_observed_minute','Not found')} | {sum(len(c['raw_nse_sessions_without_kite_minutes']) for c in checks)} | {sum(len(c['invalid_rows']) for c in checks)} |")
            lines+=['','See report.json for individual minute candidates, corporate-action comparison ratios and raw source hashes.','']+['- '+s for s in report['limitations']]
            (self.out/'REPORT.md').write_text('\n'.join(lines)+'\n')
        finally:
            db.close()
            self.headers.clear()


def launch(key, secret, request_token):
    try:
        # Exchange the fresh request token; never retain or log the login response.
        body=urlencode({'api_key':key,'request_token':request_token,
                        'checksum':hashlib.sha256((key+request_token+secret).encode()).hexdigest()}).encode()
        req=urllib.request.Request('https://api.kite.trade/session/token',data=body,headers={'X-Kite-Version':'3'})
        with urllib.request.urlopen(req,timeout=30) as r: auth=json.load(r)
        token=auth.get('data',{}).get('access_token')
        if not token: raise RuntimeError('Kite session exchange unsuccessful')
        pilot=Pilot(key,token)
        with LOCK: STATE.update(status='RUNNING')
        pilot.run()
        with LOCK: STATE.update(status='COMPLETE',stage='DONE')
    except Exception as exc:
        # Exception messages can include provider details; publish types only.
        with LOCK: STATE.update(status='FAILED',error_type=type(exc).__name__)
    finally:
        key=secret=request_token=token=None


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        if self.path=='/status':
            with LOCK: payload=json.dumps(STATE).encode()
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(payload);return
        html='''<!doctype html><meta charset="utf-8"><title>Kite coverage pilot</title>
        <style>body{font:16px system-ui;max-width:780px;margin:40px auto;background:#f4f7fb;color:#18212c}input,button{padding:10px;margin:8px 0;width:95%}label{display:block}pre{white-space:pre-wrap}</style>
        <h1>Kite coverage pilot</h1><p>Five stocks only. Market-data requests only. Credentials stay in memory.</p>
        <p>1. Enter your API key and open Kite login. After authentication, copy the full redirect URL—even if the destination site does not open.</p>
        <label>API key<input id="key" autocomplete="off"></label>
        <button id="login">Open Kite login</button>
        <p>2. Enter the API secret and paste the redirect URL (or fresh request token), then start.</p>
        <label>API secret<input id="secret" type="password" autocomplete="off"></label>
        <label>Redirect URL / request token<input id="request" type="password" autocomplete="off"></label>
        <button id="start">Connect and run coverage test</button><pre id="status"></pre>
        <script>const csrf='CSRF_VALUE';
        document.querySelector('#login').onclick=()=>window.open('https://kite.zerodha.com/connect/login?v=3&api_key='+encodeURIComponent(document.querySelector('#key').value),'_blank');
        document.querySelector('#start').onclick=async()=>{let ids=['key','secret','request'];let p=Object.fromEntries(ids.map(id=>[id,document.getElementById(id).value]));let r=await fetch('/connect',{method:'POST',headers:{'Content-Type':'application/json','X-Pilot-CSRF':csrf},body:JSON.stringify(p)});if(r.ok)ids.forEach(id=>document.getElementById(id).value='');};
        setInterval(async()=>{document.querySelector('#status').textContent=JSON.stringify(await(await fetch('/status')).json(),null,2)},2000);</script>'''.replace('CSRF_VALUE',CSRF)
        self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(html.encode())
    def do_POST(self):
        if self.path!='/connect' or self.headers.get('X-Pilot-CSRF')!=CSRF:
            self.send_error(403);return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<16000: raise ValueError()
            p=json.loads(self.rfile.read(n))
            key,secret,token=[str(p.get(k,'')).strip() for k in ['key','secret','request']]
            if 'request_token=' in token: token=parse_qs(urlsplit(token).query).get('request_token',[''])[0]
            if not all([key,secret,token]): raise ValueError()
            with LOCK:
                if STATE['status'] not in ['WAITING_FOR_LOGIN','FAILED']: raise ValueError()
                STATE.update(status='CONNECTING');STATE.pop('error_type',None)
            threading.Thread(target=launch,args=(key,secret,token),daemon=True).start()
            self.send_response(202);self.end_headers();self.wfile.write(b'Accepted')
        except (ValueError,TypeError): self.send_error(400)


if __name__=='__main__':
    print('Kite coverage pilot: http://127.0.0.1:8522 (credentials remain in memory)',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8522),Handler).serve_forever()
