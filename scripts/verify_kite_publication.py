"""Independent metadata and selected native-row replay checks; no strategies."""
import csv
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.kite_quality import AnalyticalDataset,sha
from backtests.kite_collection import HOME,atomic

SAMPLES=['RELIANCE','HDFCBANK','INFY','ITC','DMART','COALINDIA','MAZDOCK','STLTECH','BAGMANE']


def verify(version_root,work):
    version_root=Path(version_root);work=Path(work)
    manifest=json.loads((version_root/'manifest.json').read_text())
    summaries={};sample_checks=[];source_rows_checked=0
    for interval in ['day','5minute']:
        reader=AnalyticalDataset(version_root,interval)
        if len(reader.profile['symbols'])!=500:raise ValueError('Universe size mismatch')
        total=dict(source_rows=0,observed_rows=0,usable_rows=0,invalid_source_rows=0,identical_duplicates_removed=0)
        for symbol in reader.profile['symbols']:
            assessment=reader.assessment(symbol);summary=assessment['intervals'][interval]
            if summary['source_rows']!=summary['observed_rows']+summary['invalid_source_rows']+summary['identical_duplicates_removed']:
                raise ValueError('Native row reconciliation failed: '+symbol+' '+interval)
            for k in total:total[k]+=summary[k]
            if summary['usable_rows']>summary['observed_rows']:raise ValueError('Usable rows exceed observed')
            wp=version_root/reader.profile['symbols'][symbol]['windows']
            if sha(wp)!=assessment['artifact_sha256'][wp.name]:raise ValueError('Window checksum mismatch')
            windows=json.loads(wp.read_text())
            if sum(w['bars'] for w in windows)!=summary['usable_rows']:raise ValueError('Window count mismatch')
            for w in windows:
                if any(w['start']<d<=w['end'] for d in assessment['event_boundaries']):raise ValueError('Window crosses excluded economic boundary')
        if any(total[k]!=reader.profile['totals'][k] for k in total):raise ValueError('Profile totals mismatch')
        summaries[interval]=total
        for symbol in SAMPLES:
            assessment=reader.assessment(symbol);summary=assessment['intervals'][interval]
            expected=summary['usable_rows'];targets={0,expected//2,max(expected-1,0)};chosen=[];count=0;previous=None;windows=set()
            for row in reader.rows(symbol):
                time=datetime.fromisoformat(row['timestamp'])
                if previous and time<=previous:raise ValueError('Non-increasing usable timestamps')
                previous=time;windows.add(row['window_id'])
                if count in targets:chosen.append(row)
                count+=1
            if count!=expected:raise ValueError('Actual usable CSV count mismatch')
            tasks={str(t['id']):t for t in assessment['source_tasks']}
            for row in chosen:
                task=tasks[row['source_task_id']];h=task['sha'];body=gzip.decompress((HOME/'objects'/h[:2]/(h+'.json.gz')).read_bytes())
                if hashlib.sha256(body).hexdigest()!=h:raise ValueError('Replay source mismatch')
                native=json.loads(body)['data']['candles'][int(row['source_row_number'])]
                if datetime.fromisoformat(native[0])!=datetime.fromisoformat(row['timestamp']):raise ValueError('Native timestamp replay mismatch')
                vals=[float(row[k]) for k in ['open','high','low','close','volume']]
                if vals!=native[1:6]:raise ValueError('Native numeric replay mismatch')
                source_rows_checked+=1
            sample_checks.append(dict(symbol=symbol,interval=interval,usable_rows_counted=count,native_rows_replayed=len(chosen),window_ids_observed=len(windows),status='PASS'))
    preservation=json.loads((work/'preservation_pins.json').read_text())
    for relative,h in preservation.items():
        if sha(ROOT/relative)!=h:raise ValueError('Original preserved file changed: '+relative)
    result=dict(status='PASS',assessments_verified=1000,source_requests_fully_assessed=manifest['source_requests_verified'],
        native_row_reconciliations=summaries,selected_native_rows_replayed=source_rows_checked,
        all_usable_output_rows_independently_reparsed=False,sample_csv_checks=sample_checks,
        preserved_original_files=preservation,execution_certified=False,strategies_run=False)
    atomic(work/'independent_verification.json',result)
    print(json.dumps(dict(status='PASS',assessments_verified=1000,selected_native_rows_replayed=source_rows_checked,summaries=summaries),indent=2))


if __name__=='__main__':verify(sys.argv[1],sys.argv[2])
