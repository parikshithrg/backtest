#!/usr/bin/env python3
"""Publish explicit hybrid daily research/raw execution inputs; no activation."""
import argparse,csv,gzip,hashlib,json,sys,multiprocessing
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.kite_quality import AnalyticalDataset
from backtests.daily_delivery import join_packet

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def job(args):
    symbol,entry,version,out=args
    source=ROOT/entry['path']
    if sha(source)!=entry['sha256']:raise ValueError('Raw packet checksum mismatch '+symbol)
    raw=json.loads(gzip.decompress(source.read_bytes()));reader=AnalyticalDataset(ROOT/version,'day');assessment=reader.assessment(symbol)
    tasks={str(t['id']):t for t in assessment['source_tasks']}
    packet=join_packet(raw,reader.rows(symbol),tasks)
    packet['flags']=sorted(set(packet['flags']+assessment['global_flags']+[f['code'] for f in assessment['known_collection_flags']]))
    packet['analytical_assessment']=dict(path=str((ROOT/version/reader.profile['symbols'][symbol]['assessment']).relative_to(ROOT)),sha256=reader.profile['symbols'][symbol]['assessment_sha256'],mixed_timeframe_blocked_sessions=assessment['intervals']['day'].get('mixed_timeframe_blocked_sessions'),execution_ready=False)
    path=Path(out)/'packets'/f'{symbol}.json.gz';path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(packet,sort_keys=True,separators=(',',':')).encode(),mtime=0))
    summary=dict(symbol=symbol,status=packet['status'],**packet['daily_research_join'])
    record=dict(entry,path=str(path.relative_to(ROOT)),sha256=sha(path),flags=packet['flags'],retained_rows=packet['retained_rows'],research_join=summary,
                source_usable_end=max((e['window'][1] for e in packet['episodes']),default=None))
    pinpaths=[ROOT/version/'READY.json',ROOT/version/'manifest.json',ROOT/version/'day_profile.json',ROOT/version/reader.profile['symbols'][symbol]['assessment'],ROOT/version/reader.profile['symbols'][symbol]['usable']]
    return symbol,record,summary,{str(p.relative_to(ROOT)):sha(p) for p in pinpaths}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=4);a=ap.parse_args()
    if not 1<=a.workers<=4:raise ValueError('Use one to four offline workers')
    active=ROOT/'data/backtest_refresh/active.json';before=sha(active);selection=json.loads(active.read_text());parent=ROOT/selection['profile_path']
    if sha(parent)!=selection['sha256']:raise ValueError('Active raw profile changed')
    raw=json.loads(parent.read_text());latest=json.loads((ROOT/'data/kite_datasets/latest.json').read_text());version=latest['path'];reader=AnalyticalDataset(ROOT/version,'day')
    if sha(ROOT/version/'READY.json')!=latest['ready_sha256']:raise ValueError('Published daily selection changed')
    if set(raw['symbols'])!=set(reader.profile['symbols']):raise ValueError('Universe mismatch')
    code={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'src/backtests/daily_delivery.py',ROOT/'src/backtests/backtest_runtime.py']}
    identity=dict(schema='DAILY_DELIVERY_JOIN_V1',raw_profile=str(parent.relative_to(ROOT)),raw_sha256=sha(parent),research_version=latest['version'],research_ready_sha256=latest['ready_sha256'],code_pins=code,minimum_window_filter=None)
    key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest();out=ROOT/'data/daily_delivery/versions'/key
    if (out/'READY.json').exists():print(json.dumps(dict(profile=str((out/'profile.json').relative_to(ROOT)),cached=True)));return
    out.mkdir(parents=True,exist_ok=True);dump(out/'inputs.json',identity);entries={};summaries=[];pins=dict(raw.get('publication_pins',{}));pins.update(code);pins[str(parent.relative_to(ROOT))]=sha(parent)
    with ProcessPoolExecutor(max_workers=a.workers,mp_context=multiprocessing.get_context('fork')) as pool:
        for symbol,entry,summary,extra in pool.map(job,[(s,e,version,str(out)) for s,e in sorted(raw['symbols'].items())],chunksize=1):
            entries[symbol]=entry;summaries.append(summary);pins.update(extra)
            dump(out/'progress.json',dict(completed=len(entries),total=len(raw['symbols']),status='BUILDING'))
    profile={k:v for k,v in raw.items() if k not in ('symbols','publication_pins','dataset_id','name','scope','price_basis')}
    profile.update(dataset_id='KITE_DAILY_NSE_EXECUTION_'+key,name='Kite daily research / NSE raw delivery execution',scope='EXPLORATORY_DUAL_SOURCE_INTERSECTION_NOT_CERTIFIED',price_basis='RAW_NSE_EXECUTION_KITE_ADJUSTED_FEATURES',feature_price_mode='KITE_ADJUSTED_CLOSE_RESEARCH_V1',strict_historical_certification=False,source_inputs=identity,symbols=entries,publication_pins=pins)
    dump(out/'profile.json',profile)
    with (out/'stock_coverage.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    totals={k:sum(s[k] for s in summaries) for k in ('raw_execution_rows','research_rows','matched_rows','raw_rows_without_research','research_rows_without_execution','windows','short_windows_under_52')}
    if sha(active)!=before:raise ValueError('Original active selection changed')
    dump(out/'READY.json',dict(schema='DAILY_DELIVERY_JOIN_READY_V1',profile_sha256=sha(out/'profile.json'),coverage_sha256=sha(out/'stock_coverage.csv'),states=dict(Counter(s['status'] for s in summaries)),totals=totals,active_raw_pointer_preserved_sha256=before))
    dump(out/'progress.json',dict(status='PUBLISHED',completed=500,total=500))
    dump(ROOT/'data/daily_delivery/latest.json',dict(profile_path=str((out/'profile.json').relative_to(ROOT)),sha256=sha(out/'profile.json'),dataset_id=profile['dataset_id'],scope='EXPLICIT_OPT_IN_RESEARCH_ADAPTER_NOT_DEFAULT_ACTIVATION'))
    print(json.dumps(dict(profile=str((out/'profile.json').relative_to(ROOT)),totals=totals),indent=2))
if __name__=='__main__':main()
