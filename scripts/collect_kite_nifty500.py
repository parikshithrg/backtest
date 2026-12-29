"""Local collection login/progress UI; native market data only, no orders.

Run python3 scripts/collect_kite_nifty500.py --serve, or --status for disk progress.
"""
import argparse
import fcntl
import hashlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
from pathlib import Path
import secrets
import sys
import threading
import urllib.parse
import urllib.request

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.kite_collection import HOME,Collector,Client,atomic,bootstrap,connect,now,status

CSRF=secrets.token_urlsafe(32)
GUARD=threading.Lock()
ACTIVE=None
ENGINE=None
LOGIN_STATE='WAITING_FOR_LOGIN'


def run_worker(client):
    global LOGIN_STATE
    ENGINE.run(client)
    LOGIN_STATE='IDLE'


def authenticate(key,secret,request):
    global LOGIN_STATE,ACTIVE
    try:
        body=urllib.parse.urlencode({'api_key':key,'request_token':request,
            'checksum':hashlib.sha256((key+request+secret).encode()).hexdigest()}).encode()
        req=urllib.request.Request('https://api.kite.trade/session/token',data=body,headers={'X-Kite-Version':'3'})
        with urllib.request.urlopen(req,timeout=40) as r:auth=json.load(r)
        token=auth.get('data',{}).get('access_token')
        if not token:raise ValueError('Authentication unsuccessful')
        LOGIN_STATE='CONNECTED'
        run_worker(Client(key,token))
    except Exception as exc:
        LOGIN_STATE='LOGIN_OR_WORKER_FAILED'
        ENGINE.runtime('AUTH_REQUIRED',error_type=type(exc).__name__)
    finally:
        key=secret=request=token=None


PAGE='''<!doctype html><html><head><meta charset="utf-8"><title>NIFTY 500 data collection</title>
<style>body{font:14px system-ui;max-width:1200px;margin:28px auto;background:#f4f7fb;color:#18212c}section{background:white;padding:20px;margin-bottom:15px;border:1px solid #d4dfeb;border-radius:5px}h1{font-size:22px}input{padding:9px;width:95%;margin:6px 0}button{padding:10px;margin:8px 10px 8px 0;background:#147dce;color:white;border:0;border-radius:4px}label{display:block}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:8px;border-bottom:1px solid #dde5ef}progress{width:100%;height:23px}pre{font-size:12px;white-space:pre-wrap}small{color:#667b94}.inputs{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}</style></head><body>
<h1>NIFTY 500 — native Kite collection</h1>
<section><b id="state">Loading progress</b><p id="totals"></p><progress id="progress" value="0" max="100"></progress><p id="remaining"></p>
<table><thead><tr><th>Dataset</th><th>Completed chunks</th><th>Captured candles</th><th>Symbols fully requested</th><th>Latest observed</th></tr></thead><tbody id="intervals"></tbody></table>
<p><small>Request completion measures successful retrieval, not clean or complete historical coverage. Source issues are retained; released backtest datasets are not changed.</small></p>
<button id="pause">Pause after active requests</button><button id="resume">Resume current session</button><span id="notice"></span></section>
<section><h2>Connect or renew Kite</h2><p>Credentials stay in process memory. Use the same API app as the pilot; paste the complete redirect URL even if its destination does not open.</p>
<div class="inputs"><label>API key<input id="key" autocomplete="off"></label><label>API secret<input id="secret" type="password" autocomplete="off"></label><label>Redirect URL / fresh request token<input id="request" type="password" autocomplete="off"></label></div>
<button id="login">Open Kite login</button><button id="start">Connect and start / resume collection</button></section>
<section><h2>Source-quality flags</h2><pre id="issues"></pre><h2>Recent requests</h2><pre id="recent"></pre></section>
<script>const csrf='CSRF_VALUE';const el=id=>document.getElementById(id);
async function post(path,p={}){let r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Collection-CSRF':csrf},body:JSON.stringify(p)});let d=await r.json();el('notice').textContent=d.message||d.status||'';return r.ok;}
el('login').onclick=()=>window.open('https://kite.zerodha.com/connect/login?v=3&api_key='+encodeURIComponent(el('key').value),'_blank');
el('start').onclick=async()=>{let ids=['key','secret','request'];let p=Object.fromEntries(ids.map(id=>[id,el(id).value]));if(await post('/connect',p))ids.forEach(id=>el(id).value='');};
el('pause').onclick=()=>post('/pause');el('resume').onclick=()=>post('/resume');
async function refresh(){try{let s=await(await fetch('/status')).json();el('state').textContent=s.runtime.status;el('totals').textContent=s.completed_chunks+' / '+s.planned_chunks+' request chunks ('+s.request_completion_pct+'%) · '+s.universe+' constituents';el('progress').value=s.request_completion_pct;el('remaining').textContent='Remaining: '+s.request_remaining_pct+'% of planned chunks · 3 workers · shared 2.5 requests/second';el('intervals').replaceChildren();for(let[k,v]of Object.entries(s.intervals)){let tr=document.createElement('tr');for(let val of[k==='day'?'Daily delivery':'5-minute intraday',v.complete+' / '+v.planned,v.candle_rows,v.fully_requested_symbols+' / '+s.universe,s.observed[k]?.latest_observed||'Not observed']){let td=document.createElement('td');td.textContent=val;tr.append(td)}el('intervals').append(tr)}el('issues').textContent=JSON.stringify(s.issue_counts,null,2);el('recent').textContent=JSON.stringify(s.recent,null,2)}catch(e){el('notice').textContent='Progress unavailable; retrying.'}}
refresh();setInterval(refresh,5000);</script></body></html>'''


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def respond(self,code,payload):
        self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(json.dumps(payload).encode())
    def do_GET(self):
        if self.path=='/status':
            try:self.respond(200,status())
            except Exception as exc:self.respond(500,{'error_type':type(exc).__name__})
        elif self.path=='/':
            self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(PAGE.replace('CSRF_VALUE',CSRF).encode())
        else:self.respond(404,{'message':'Not found'})
    def do_POST(self):
        global ACTIVE,LOGIN_STATE
        if self.headers.get('X-Collection-CSRF')!=CSRF:self.respond(403,{'message':'Reload the collection page.'});return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<16000:raise ValueError()
            p=json.loads(self.rfile.read(n))
            with GUARD:
                busy=ACTIVE is not None and ACTIVE.is_alive()
                if self.path=='/pause':
                    ENGINE.pause();self.respond(200,{'message':'Pause requested; active responses will be saved.'});return
                if busy:self.respond(409,{'message':'Collection is already running.'});return
                if self.path=='/resume':
                    if ENGINE.client is None or not ENGINE.client.headers:self.respond(409,{'message':'Reconnect Kite first.'});return
                    ACTIVE=threading.Thread(target=run_worker,args=(ENGINE.client,),daemon=True);ACTIVE.start()
                elif self.path=='/connect':
                    key,secret,token=[str(p.get(k,'')).strip() for k in ['key','secret','request']]
                    if 'request_token=' in token:token=urllib.parse.parse_qs(urllib.parse.urlsplit(token).query).get('request_token',[''])[0]
                    if not all([key,secret,token]):raise ValueError()
                    LOGIN_STATE='CONNECTING';ENGINE.runtime('CONNECTING')
                    ACTIVE=threading.Thread(target=authenticate,args=(key,secret,token),daemon=True);ACTIVE.start()
                else:self.respond(404,{'message':'Not found'});return
            self.respond(202,{'message':'Started. Progress updates automatically.'})
        except (ValueError,TypeError):self.respond(400,{'message':'Check the local form fields.'})


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--serve',action='store_true');parser.add_argument('--status',action='store_true');args=parser.parse_args()
    plan=bootstrap()
    if args.status:print(json.dumps(status(),indent=2))
    elif args.serve:
        lock=(HOME/'service.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        c=connect();c.execute("UPDATE tasks SET status='PENDING' WHERE status='RUNNING'");c.commit();c.close()
        ENGINE=Collector();ENGINE.runtime('WAITING_FOR_LOGIN',message='Reconnect to start or resume saved requests.')
        print('Collection progress and Kite login: http://127.0.0.1:8524',flush=True)
        ThreadingHTTPServer(('127.0.0.1',8524),Handler).serve_forever()
    else:parser.print_help()
