#!/usr/bin/env python3
"""Fresh deterministic calculation of preselected operational cases; no tuning."""
from pathlib import Path
from contextlib import closing
import gzip,json,sqlite3,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.job_service import JobQueue
from backtests.backtest_service import sha
OUT=ROOT/'outputs/release-verification-20261228';OUT.mkdir(parents=True,exist_ok=True)
queue_root=OUT/'replay_queue'
if queue_root.exists():raise SystemExit('Replay queue already exists; retain it and choose a fresh release folder before repeating')
q=JobQueue(queue_root,project_root=ROOT)
with closing(sqlite3.connect((ROOT/'data/backtest_jobs/queue.sqlite3').as_uri()+'?mode=ro',uri=True)) as c:
    originals=[dict(zip(['id','payload','result_path'],r)) for r in c.execute("SELECT id,payload,result_path FROM jobs WHERE state='COMPLETE_WITH_FLAGS' ORDER BY created")]
cases=[];selected=['RELIANCE','HDFCBANK','INFY','ADANIENSOL','ATGL','BOSCHLTD','OLAELEC','BAGMANE']
for old in originals:
    payload=json.loads(old['payload'])
    if not payload['shared'] and len(payload['backend_manifest']['symbols'])!=500:continue
    spec=dict(payload['backend_manifest']['spec'])
    if not payload['shared']:
        spec['symbols']=selected
        spec.pop('universe',None)
    original_root=Path(payload['context']['root'])
    def local(p):return ROOT/Path(p).relative_to(original_root)
    kw=dict(engine=payload['engine'],workers=4,dataset_profile=local(payload['context']['dataset_profile']))
    if payload['engine']=='intraday':kw['execution_profile']=local(payload['context']['execution_profile'])
    job=q.submit(spec,**kw)
    source=local(old['result_path'])
    cases.append(dict(job_id=job['id'],source_job_id=old['id'],source=source,engine=payload['engine'],shared=payload['shared']))
assert len(cases)==3
while any(j['state']=='QUEUED' for j in q.list()):q.work(once=True)
reports=[]
def read_gz(p):return json.loads(gzip.decompress(p.read_bytes()))
for case in cases:
    r=q.get(case['job_id']);assert r['publication_complete'],r.get('error');dest=Path(r['result_path']);source=case['source']
    rows=json.loads((dest/'stock_results.json').read_text());old=json.loads((source/'stock_results.json').read_text())
    expected=[row for row in old if case['shared'] or row['symbol'] in selected]
    assert rows==expected,(case['engine'],'stock metrics mismatch')
    compared=0
    if case['shared']:
        assert read_gz(dest/'shared.json.gz')==read_gz(source/'shared.json.gz');compared+=1
    elif case['engine']=='delivery':
        for symbol in selected:
            assert read_gz(dest/'stocks'/f'{symbol}.json.gz')==read_gz(source/'stocks'/f'{symbol}.json.gz'),symbol;compared+=1
    else:
        for symbol in selected:
            for name in ['summary.json','trades.jsonl.gz','sessions.jsonl.gz']:
                a=dest/'stocks'/symbol/name;b=source/'stocks'/symbol/name
                assert (gzip.decompress(a.read_bytes())==gzip.decompress(b.read_bytes()) if name.endswith('.gz') else json.loads(a.read_text())==json.loads(b.read_text())),(symbol,name);compared+=1
    reports.append(dict(engine=case['engine'],shared=case['shared'],source_job_id=case['source_job_id'],fresh_job_id=r['id'],backend_run_id=r['run_id'],tasks=r['total_tasks'],state=r['state'],rows=len(rows),detail_files_compared=compared,metric_and_full_detail_parity=True,quality_summary=r['quality_summary']))
    print(case['engine']+(' shared' if case['shared'] else ' independent')+' fresh replay PASS',flush=True)
report=dict(status='PASS',selection='Preselected operational coverage cases, not PF selection',symbols=selected,cases=reports,original_universe_recomputed=False,original_sources_or_jobs_modified=False)
(OUT/'replay_verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
