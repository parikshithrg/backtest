#!/usr/bin/env python3
"""Real localhost cold restart and request-boundary checks; idle queue required."""
from pathlib import Path
from contextlib import closing
import hashlib,json,os,signal,sqlite3,subprocess,sys,time
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.job_service import JobQueue
from backtests.job_process import process_info
OUT=ROOT/'outputs/release-verification-20261228';OUT.mkdir(parents=True,exist_ok=True)
URL='http://127.0.0.1:8521';q=JobQueue()
def request(path,body=None,headers=None):
    r=Request(URL+path,data=json.dumps(body).encode() if body is not None else None,headers=headers or {})
    try:
        with urlopen(r,timeout=30) as f:return f.status,f.read(),dict(f.headers)
    except HTTPError as e:return e.code,e.read(),dict(e.headers)
def catalog():
    status,body,_=request('/api/results/catalog');assert status==200;return json.loads(body)
def state():
    with closing(sqlite3.connect((ROOT/'data/backtest_jobs/queue.sqlite3').as_uri()+'?mode=ro',uri=True)) as c:
        rows=c.execute('SELECT id,state,payload,result_path FROM jobs ORDER BY id').fetchall()
        assert all(r[1] in ('COMPLETE','COMPLETE_WITH_FLAGS') for r in rows),'Idle published queue required'
        return rows
def owned_sites():
    result=[]
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:
            args=(p/'cmdline').read_bytes().split(b'\0');cwd=(p/'cwd').resolve()
            if cwd==ROOT and b'--port' in args and b'8521' in args and any(a in (b'site/server.py',str(ROOT/'site/server.py').encode()) for a in args):result.append(int(p.name))
        except (OSError,ValueError):pass
    return result
def wait_until(fn,timeout=15):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        try:
            value=fn()
            if value:return value
        except (OSError,URLError):pass
        time.sleep(.1)
    raise RuntimeError('Timed out waiting for local component')
def start_site():
    with (OUT/'site.log').open('ab') as f:
        p=subprocess.Popen([sys.executable,str(ROOT/'site/server.py'),'--port','8521'],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=f,stderr=f,start_new_session=True)
    wait_until(lambda:catalog());return p.pid
before=state();initial=catalog();old_token=initial['csrf_token'];old_sites=owned_sites();assert len(old_sites)==1,old_sites
old_worker=q.worker_status();assert old_worker['running']
checks=[]
try:
    # Graceful site close is independent of the detached computation coordinator.
    os.kill(old_sites[0],signal.SIGINT)
    wait_until(lambda:not process_info(old_sites[0]) or process_info(old_sites[0])['state']=='Z')
    assert q.worker_status()['running'];checks.append('SITE_SHUTDOWN_LEAVES_COORDINATOR_RUNNING')
    new_pid=start_site();new=catalog();assert new['csrf_token']!=old_token
    assert [j['id'] for j in initial['jobs']]==[j['id'] for j in new['jobs']]
    checks.extend(['COLD_SITE_START_PRESERVES_JOBS','PROCESS_RESTART_ROTATES_REQUEST_TOKEN'])
    q.stop();wait_until(lambda:not q.worker_status()['running'])
    assert catalog()['worker']['running'] is False;checks.append('WORKER_OFFLINE_DISCLOSED')
    restarted=q.start();assert restarted['running'] and restarted['pid']!=old_worker['pid']
    assert q.start()['pid']==restarted['pid'];assert catalog()['worker']['running'];checks.extend(['COORDINATOR_RESTART_PRESERVES_JOBS','DUPLICATE_START_REUSES_OWNED_WORKER'])
    for path in ['/','/app.js','/styles.css','/results.js','/results.css','/collection.js','/favicon.svg']:
        code,body,h=request(path);assert code==200 and body;assert h.get('X-Content-Type-Options')=='nosniff';assert "frame-ancestors 'none'" in h['Content-Security-Policy']
    checks.append('STATIC_ASSETS_AND_RESPONSE_BOUNDARIES')
    assert request('/api/results/catalog',headers={'Host':'evil.example'})[0]==403
    assert request('/api/results/catalog',headers={'Origin':'https://evil.example'})[0]==403
    for token in ['invalid',old_token]:
        assert request('/api/backtest-jobs',{}, {'Content-Type':'application/json','X-Backtests-Token':token})[0]==403
    assert request('/api/backtest-jobs',{'engine':'invalid'}, {'Content-Type':'application/json','X-Backtests-Token':new['csrf_token']})[0]==400
    assert request('/api/results/'+('0'*64))[0]==400
    assert request('/missing')[0]==404
    assert request('/../MEMORY.md')[0]==404
    checks.extend(['FOREIGN_HOST_AND_ORIGIN_REFUSED','WRONG_OR_STALE_TOKEN_REFUSED','INVALID_REQUESTS_RETURN_BOUNDED_ERRORS'])
    for j in new['jobs']:
        code,raw,_=request('/api/results/'+j['id']+'?limit=2000');assert code==200;data=json.loads(raw)
        expected=json.loads((Path(next(r[3] for r in before if r[0]==j['id']))/'stock_results.json').read_text())
        expected=[r for r in expected if r['path'] in (data['path'],'')]
        assert data['total']==len(expected)
        assert data['summary']['stocks']==len({r['symbol'] for r in expected})
    assert state()==before;checks.append('PUBLISHED_RESULTS_AND_QUEUE_IDENTITIES_UNCHANGED')
    overview=json.loads(request('/api/overview')[1]);assert overview['summary']['published_backtests']==len(before)
    checks.append('LEGACY_OVERVIEW_PUBLISHED_COUNT_MATCHES_QUEUE')
    report=dict(status='PASS',checks=checks,site_pid_before=old_sites[0],site_pid_after=new_pid,worker_pid_before=old_worker['pid'],worker_pid_after=restarted['pid'],published_jobs=len(before),production_queue_unchanged=True,credentials_or_tokens_saved=False)
    (OUT/'lifecycle_verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
finally:
    if not owned_sites():start_site()
    if not q.worker_status()['running']:q.start()
