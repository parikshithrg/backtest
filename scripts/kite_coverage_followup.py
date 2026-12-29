"""Targeted, read-only re-requests for the five-stock pilot exceptions."""
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('coverage_pilot',HERE/'kite_coverage_pilot.py')
pilot=importlib.util.module_from_spec(spec);spec.loader.exec_module(pilot)
PRIOR=pilot.ROOT/'outputs/kite-coverage-20261227T034913Z'


def aggregate(rows):
    if not rows:return None
    return {'bars':len(rows),'open':rows[0][1],'high':max(x[2] for x in rows),
            'low':min(x[3] for x in rows),'close':rows[-1][4],'volume':sum(x[5] for x in rows)}


class Followup(pilot.Pilot):
    def __init__(self,key,token):
        super().__init__(key,token)
        # The inherited constructor makes an empty pilot folder; remove it before naming this investigation.
        self.out.rmdir()
        self.out=pilot.ROOT/'outputs'/('kite-followup-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
        self.out.mkdir(parents=True)

    def run(self):
        plan={'purpose':'Re-request HDFCBANK gaps and compare RELIANCE price bases',
              'prior_pilot':str(PRIOR),'strategy_runs':0,'warehouse_writes':False,
              'full_universe_collection':False,'credentials_persisted':False,
              'hdf_sessions':['2019-09-18','2019-09-23'],
              'hdf_narrow_ranges':[['2019-09-18 13:35:00','2019-09-18 13:50:00'],
                                   ['2019-09-23 15:10:00','2019-09-23 15:29:59']],
              'reliance_window':['2017-08-31','2017-09-14'],
              'intervals':['minute','5minute','15minute','60minute','day']}
        pilot.save(self.out/'plan.json',plan)
        results={'state':'RUNNING','plan':plan,'requests':[]}
        directory=self.fetch('/instruments/NSE',raw_csv=True)
        instruments={r['tradingsymbol']:r for r in directory if r['tradingsymbol'] in ['HDFCBANK','RELIANCE','INFY'] and r['instrument_type']=='EQ'}
        tasks=[]
        for day in plan['hdf_sessions']:
            for interval in plan['intervals']:tasks.append(('HDFCBANK',interval,day+' 00:00:00',day+' 23:59:59','HDF_FULL_SESSION'))
            tasks.append(('INFY','minute',day+' 00:00:00',day+' 23:59:59','PEER_SESSION_CONTROL'))
        for a,b in plan['hdf_narrow_ranges']:
            tasks.append(('HDFCBANK','minute',a,b,'HDF_NARROW_REQUEST'))
            tasks.append(('HDFCBANK','minute',a,b,'HDF_NARROW_REPEAT'))
        for interval in plan['intervals']:
            tasks.append(('RELIANCE',interval,'2017-08-31 00:00:00','2017-09-14 23:59:59','RELIANCE_MULTI_SESSION'))
        for day in ['2017-09-06','2017-09-07']:
            for interval in ['minute','5minute','day']:
                tasks.append(('RELIANCE',interval,day+' 00:00:00',day+' 23:59:59','RELIANCE_SINGLE_SESSION'))
        for interval in ['minute','5minute','day']:
            tasks.append(('RELIANCE',interval,'2024-10-25 00:00:00','2024-10-29 23:59:59','RELIANCE_2024_CONTROL'))
        try:
            for symbol,interval,a,b,kind in tasks:
                with pilot.LOCK:pilot.STATE.update(symbol=symbol,stage=kind,planned_data_requests=len(tasks))
                token=instruments[symbol]['instrument_token']
                rows=self.fetch(f'/instruments/historical/{token}/{interval}',{'from':a,'to':b,'continuous':0,'oi':0})['candles']
                results['requests'].append(dict(symbol=symbol,interval=interval,start=a,end=b,kind=kind,
                    rows=rows,sha256=self.receipts[-1]['sha256']))
                pilot.save(self.out/'results.json',results)
            results['state']='COMPLETE'
            pilot.save(self.out/'results.json',results)
            pilot.save(self.out/'code_hashes.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),HERE/'kite_coverage_pilot.py']})
        finally:self.headers.clear()


pilot.Pilot=Followup


class Handler(pilot.Handler):
    def do_GET(self):
        if self.path!='/':return super().do_GET()
        page='''<!doctype html><meta charset="utf-8"><title>Kite coverage follow-up</title>
        <style>body{font:16px system-ui;max-width:760px;margin:40px auto;background:#f4f7fb}label{display:block}input,button{padding:10px;margin:8px 0;width:95%}pre{white-space:pre-wrap}</style>
        <h1>Kite coverage follow-up</h1><p>HDFCBANK gaps and RELIANCE price-basis checks only. No orders or full-universe collection.</p>
        <label>API key<input id="key" autocomplete="off"></label><button id="login">Open Kite login</button>
        <p>After login, paste the full redirect URL below, even if its destination does not open.</p>
        <label>API secret<input id="secret" type="password" autocomplete="off"></label>
        <label>Redirect URL / fresh request token<input id="request" type="password" autocomplete="off"></label>
        <button id="start">Connect and run targeted checks</button><pre id="status"></pre>
        <script>const csrf='CSRF_VALUE';document.querySelector('#login').onclick=()=>window.open('https://kite.zerodha.com/connect/login?v=3&api_key='+encodeURIComponent(document.querySelector('#key').value),'_blank');
        document.querySelector('#start').onclick=async()=>{let ids=['key','secret','request'];let p=Object.fromEntries(ids.map(id=>[id,document.getElementById(id).value]));let r=await fetch('/connect',{method:'POST',headers:{'Content-Type':'application/json','X-Pilot-CSRF':csrf},body:JSON.stringify(p)});if(r.ok)ids.forEach(id=>document.getElementById(id).value='');};setInterval(async()=>{document.querySelector('#status').textContent=JSON.stringify(await(await fetch('/status')).json(),null,2)},2000)</script>'''.replace('CSRF_VALUE',pilot.CSRF)
        self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(page.encode())


if __name__=='__main__':
    print('Kite follow-up login: http://127.0.0.1:8523',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8523),Handler).serve_forever()
