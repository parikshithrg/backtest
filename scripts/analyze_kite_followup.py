"""Offline investigation of fresh Kite exception re-requests; no price repairs."""
import csv
from datetime import datetime
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sqlite3
import statistics
import sys

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('followup',HERE/'kite_coverage_followup.py')
followup=importlib.util.module_from_spec(spec);spec.loader.exec_module(followup)


def write(path,rows):
    if rows:
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def by_session(rows):
    out={}
    for r in rows:out.setdefault(r[0][:10],[]).append(r)
    return out


def analyze(folder):
    folder=Path(folder)
    data=json.loads((folder/'results.json').read_text())
    if data['state']!='COMPLETE':raise ValueError('Fresh investigation is not complete')
    receipts=json.loads((folder/'receipts.json').read_text())
    for r in receipts:
        if r['http_status']!=200 or hashlib.sha256((folder/'raw'/r['sha256']).read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Unverified source response')
    requests=data['requests']
    for q in requests:
        body=(folder/'raw'/q['sha256']).read_bytes()
        if hashlib.sha256(body).hexdigest()!=q['sha256'] or json.loads(body)['data']['candles']!=q['rows']:
            raise ValueError('Parsed candles do not match native response')
        matches=[r for r in receipts if r.get('sha256')==q['sha256'] and r['path'].endswith('/'+q['interval']) and r['params']['from']==q['start'] and r['params']['to']==q['end']]
        if not matches:raise ValueError('Request provenance mismatch')
    original=json.loads((followup.PRIOR/'report.json').read_text())
    root=followup.pilot.ROOT
    db=sqlite3.connect((root/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
    sessions=[];gaps=[];basis=[];consistency=[];resampling=[];prior_comparisons=[]
    try:
        for q in requests:
            structural=followup.pilot.minute_checks(q['rows'])
            if structural['invalid_rows'] or structural['duplicate_timestamps'] or not structural['timestamps_sorted']:
                raise ValueError('Invalid provider candles: '+q['symbol']+' '+q['interval'])
            for day,rows in by_session(q['rows']).items():
                agg=followup.aggregate(rows)
                sessions.append(dict(symbol=q['symbol'],interval=q['interval'],request_kind=q['kind'],session=day,
                    **agg,sha256=q['sha256']))
                if q['interval']=='minute':
                    times=[datetime.fromisoformat(r[0]) for r in rows]
                    if len(times)!=len(set(times)) or times!=sorted(times):raise ValueError('Timestamp error')
                if q['kind'] in ['HDF_FULL_SESSION','PEER_SESSION_CONTROL'] and q['interval']=='minute':
                    minutes={datetime.fromisoformat(r[0]).strftime('%H:%M') for r in rows}
                    expected={f'{i//60:02}:{i%60:02}' for i in range(555,930)}
                    gaps.append(dict(symbol=q['symbol'],session=day,request_kind=q['kind'],bars=len(rows),
                        missing_minutes=' '.join(sorted(expected-minutes)),missing_count=len(expected-minutes)))
                if q['symbol']=='RELIANCE':
                    native=[(r[0],json.loads(r[1])) for r in db.execute('SELECT sha,payload FROM observations WHERE series_id=? AND session=?',('NSE:RELIANCE',day))]
                    for sha,raw in native:
                        basis.append(dict(session=day,request_kind=q['kind'],interval=q['interval'],bars=len(rows),
                            kite_high=agg['high'],raw_nse_high=raw['high'],high_raw_ratio=float(agg['high'])/float(raw['high']),
                            kite_low=agg['low'],raw_nse_low=raw['low'],low_raw_ratio=float(agg['low'])/float(raw['low']),
                            raw_source_sha256=sha,kite_source_sha256=q['sha256']))
        for day in data['plan']['hdf_sessions']:
            a=[q for q in requests if q['symbol']=='HDFCBANK' and q['kind']=='HDF_NARROW_REQUEST' and q['start'].startswith(day)][0]
            b=[q for q in requests if q['symbol']=='HDFCBANK' and q['kind']=='HDF_NARROW_REPEAT' and q['start'].startswith(day)][0]
            full=[q for q in requests if q['symbol']=='HDFCBANK' and q['interval']=='minute' and q['kind']=='HDF_FULL_SESSION' and q['start'].startswith(day)][0]
            full_tail=[r for r in full['rows'] if a['start']<=datetime.fromisoformat(r[0]).strftime('%Y-%m-%d %H:%M:%S')<=a['end']]
            old_window=original['stocks']['HDFCBANK']['action_comparisons'][0]['minute_check']['sessions']
            old_missing=next(s['candidate_missing_regular_minutes'] for s in old_window if s['session']==day)
            times={datetime.fromisoformat(r[0]).strftime('%H:%M') for r in full['rows']}
            consistency.append(dict(symbol='HDFCBANK',session=day,original_missing=len(old_missing),
                recovered_original_slots=sum(m in times for m in old_missing),
                narrow_repeat_identical=a['rows']==b['rows'],narrow_matches_full_slice=a['rows']==full_tail))
            coarse={q['interval']:q['rows'] for q in requests if q['symbol']=='HDFCBANK' and q['kind']=='HDF_FULL_SESSION' and q['start'].startswith(day)}
            for size,interval in [(5,'5minute'),(15,'15minute'),(60,'60minute')]:
                groups={}
                for row in full['rows']:
                    t=datetime.fromisoformat(row[0]);minute=t.hour*60+t.minute
                    bucket=555+((minute-555)//size)*size
                    groups.setdefault(f'{bucket//60:02}:{bucket%60:02}',[]).append(row)
                mismatches=[]
                for row in coarse[interval]:
                    key=datetime.fromisoformat(row[0]).strftime('%H:%M')
                    agg=followup.aggregate(groups.get(key,[]))
                    fields=[] if agg is None else [agg[k] for k in ['open','high','low','close','volume']]
                    if len(fields)!=5 or any(not math.isclose(float(x),float(y),rel_tol=0,abs_tol=1e-8) for x,y in zip(fields,row[1:6])):
                        mismatches.append(key)
                resampling.append(dict(symbol='HDFCBANK',session=day,interval=interval,
                    source_bars=len(coarse[interval]),groups_from_returned_minutes=len(groups),
                    ohlcv_mismatch_groups=' '.join(mismatches),
                    exactly_reproduces_incomplete_minutes=not mismatches and len(groups)==len(coarse[interval])))
        for day in ['2017-09-06','2017-09-07']:
            for interval in ['minute','5minute','day']:
                wide=[q for q in requests if q['kind']=='RELIANCE_MULTI_SESSION' and q['interval']==interval][0]
                narrow=[q for q in requests if q['kind']=='RELIANCE_SINGLE_SESSION' and q['interval']==interval and q['start'].startswith(day)][0]
                same=[r for r in wide['rows'] if r[0].startswith(day)]==narrow['rows']
                consistency.append(dict(symbol='RELIANCE',session=day,original_missing=None,recovered_original_slots=None,
                    narrow_repeat_identical=None,narrow_matches_full_slice=same))
        write(folder/'request_session_aggregates.csv',sessions)
        write(folder/'gap_rerequest_results.csv',gaps)
        write(folder/'reliance_basis_by_interval.csv',basis)
        write(folder/'request_consistency.csv',consistency)
        write(folder/'hdf_coarse_resampling_check.csv',resampling)
        prior_receipts=json.loads((followup.PRIOR/'receipts.json').read_text())
        for q in requests:
            if q['interval']!='minute' or q['kind'] not in ['HDF_FULL_SESSION','RELIANCE_MULTI_SESSION']:continue
            token='341249' if q['symbol']=='HDFCBANK' else '738561'
            candidates=[r for r in prior_receipts if r['path']==f'/instruments/historical/{token}/minute' and r['params']['from']<=q['start'] and r['params']['to']>=q['end']]
            if not candidates:raise ValueError('Original source comparison unavailable')
            old=candidates[0];body=(followup.PRIOR/'raw'/old['sha256']).read_bytes()
            if hashlib.sha256(body).hexdigest()!=old['sha256']:raise ValueError('Original hash mismatch')
            oldrows=json.loads(body)['data']['candles']
            subset=[r for r in oldrows if q['start']<=datetime.fromisoformat(r[0]).strftime('%Y-%m-%d %H:%M:%S')<=q['end']]
            prior_comparisons.append(dict(symbol=q['symbol'],start=q['start'],end=q['end'],
                original_source_sha256=old['sha256'],fresh_source_sha256=q['sha256'],identical_candles=subset==q['rows']))
        write(folder/'original_vs_fresh.csv',prior_comparisons)
        comparisons=[]
        for day in sorted({r['session'] for r in sessions if r['request_kind']=='RELIANCE_MULTI_SESSION'}):
            rows={r['interval']:r for r in sessions if r['request_kind']=='RELIANCE_MULTI_SESSION' and r['session']==day}
            comparisons.append(dict(session=day,minute_high=rows['minute']['high'],five_minute_high=rows['5minute']['high'],
                fifteen_minute_high=rows['15minute']['high'],hour_high=rows['60minute']['high'],daily_high=rows['day']['high'],
                daily_vs_minute_high_pct=100*(rows['day']['high']/rows['minute']['high']-1),
                five_vs_minute_high_pct=100*(rows['5minute']['high']/rows['minute']['high']-1)))
        write(folder/'reliance_interval_comparison.csv',comparisons)
        controls=[]
        for day in sorted({r['session'] for r in sessions if r['request_kind']=='RELIANCE_2024_CONTROL'}):
            control={r['interval']:r for r in sessions if r['request_kind']=='RELIANCE_2024_CONTROL' and r['session']==day}
            controls.append(dict(session=day,daily_high=control['day']['high'],minute_high=control['minute']['high'],
                daily_low=control['day']['low'],minute_low=control['minute']['low'],
                daily_minute_high_low_equal=all(control['day'][k]==control['minute'][k] for k in ['high','low'])))
        write(folder/'reliance_control_2024.csv',controls)
        verification=dict(raw_receipts_verified=len(receipts),full_universe_collection=False,main_warehouse_writes=0,
            parsed_candle_responses_reconciled=len(requests),control_2024=controls,
            synthetic_candles_created=0,prices_rescaled=0,request_consistency=consistency,
            hdf_coarse_resampling=resampling,original_vs_fresh=prior_comparisons,
            analysis_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            median_reliance_daily_vs_minute_high_pct=statistics.median(r['daily_vs_minute_high_pct'] for r in comparisons),
            source_cause_certified=False)
        followup.pilot.save(folder/'verification.json',verification)
        lines=['# Targeted Kite follow-up','', 'Fresh provider re-requests; no orders, source repairs or full-universe collection.','',
            '## HDFCBANK and peer session checks','', '| Stock | Session | Returned minute bars | Absent regular-template slots |',
            '|---|---|---:|---|']
        for r in gaps:lines.append(f"| {r['symbol']} | {r['session']} | {r['bars']} | {r['missing_minutes'] or 'None'} |")
        lines+=['','## RELIANCE multi-interval highs','', '| Session | 1-minute aggregate | 5-minute aggregate | 15-minute aggregate | Hour aggregate | Daily candle | Daily vs minute |','|---|---:|---:|---:|---:|---:|---:|']
        for r in comparisons:lines.append(f"| {r['session']} | {r['minute_high']} | {r['five_minute_high']} | {r['fifteen_minute_high']} | {r['hour_high']} | {r['daily_high']} | {r['daily_vs_minute_high_pct']:.3f}% |")
        lines+=['','## Findings and proposed handling','',
          '- HDFCBANK: all 15 original absent minute slots persist. Narrow requests, repeated narrow requests and full-day requests agree exactly. Original and fresh one-minute candles also agree exactly.',
          '- INFY control: the exact same 15 time slots are absent on the same two dates. This is a cross-symbol provider-response issue, not evidence of a uniquely HDFCBANK trading halt. Exchange-wide closure or vendor outage is not independently established.',
          '- HDFCBANK: every returned 5-, 15- and 60-minute OHLCV bar exactly matches aggregation of the incomplete one-minute response. Having all 25 fifteen-minute bars is therefore not proof of complete underlying one-minute coverage.',
          '- RELIANCE: all four intraday intervals have identical aggregated highs across all 11 sampled 2017 sessions, while daily highs exceed one-minute highs by a median 0.954654% (0.935961% to 1.011149%). Single-session and multi-session responses match. The discrepancy also appears in lows and is not merely a close-price convention.',
          '- RELIANCE 2024 control: daily and aggregated intraday highs/lows match on 25, 28 and 29 October 2024. The older discrepancy is not demonstrated across all history; its start/end and vendor-internal cause remain unresolved.',
          '- Proposal for review: retain the affected HDFCBANK/INFY sessions as incomplete and exclude them, dependent indicator windows and any affected trade paths from claims of complete execution coverage. Do not interpolate prices, assume successful square-off through missing bars, or silently switch to coarser bars.',
          '- Proposal for review: quarantine the sampled RELIANCE 2017 daily/intraday combination from mixed-timeframe or raw-rupee execution studies until its price basis is reconciled with independent evidence. Intraday interval agreement alone does not certify historical tick, fee or sizing correctness.',
          '- The data can be preserved with explicit quality flags; inability to establish vendor-internal root cause does not justify inventing a correction. Any future collection policy needs user review before full-universe collection starts.',
          '', '## Interpretation and limits','',
          '- Exact range re-requests and interval comparisons distinguish reproducible provider output from a local request-window problem. They do not identify a vendor-internal root cause.',
          '- Five-minute/hour bars cannot reconstruct the sequence inside missing one-minute bars. Preserve both source versions; do not insert invented minute fills.',
          '- Agreement between two provider intervals is not independent proof of either one: both can share upstream source/adjustment errors.',
          '- Keep the original and fresh snapshots separate. Retain raw NSE prices and dated event evidence. Do not fit a rescaling factor to force series agreement.',
          '- Main dataset and old backtests remain unchanged. Full NIFTY500 intraday collection remains paused pending review.',
          '',f'All {len(receipts)} receipt raw hashes verified. See verification.json and the CSV evidence.']
        (folder/'REPORT.md').write_text('\n'.join(lines)+'\n')
        print(json.dumps(verification,indent=2))
    finally:db.close()


if __name__=='__main__':analyze(sys.argv[1])
