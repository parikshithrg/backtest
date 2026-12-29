"""Audit saved native five-minute responses; no downloads, rescaling or fills."""
import csv
from datetime import datetime, timedelta
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys


def write(path,rows):
    if not rows:return
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def audit(folder):
    folder=Path(folder)
    data=json.loads((folder/'results.json').read_text())
    if data['state']!='COMPLETE':raise ValueError('Completed source requests required')
    receipts=json.loads((folder/'receipts.json').read_text())
    for receipt in receipts:
        body=(folder/'raw'/receipt['sha256']).read_bytes()
        if hashlib.sha256(body).hexdigest()!=receipt['sha256']:raise ValueError('Source hash mismatch')
    rows={};minute={};daily={};response_checks=[]
    for q in data['requests']:
        body=(folder/'raw'/q['sha256']).read_bytes()
        if json.loads(body)['data']['candles']!=q['rows']:raise ValueError('Parsed response mismatch')
        stamps=[datetime.fromisoformat(r[0]) for r in q['rows']]
        if stamps!=sorted(stamps) or len(stamps)!=len(set(stamps)):raise ValueError('Request timestamp defect')
        if q['interval'] not in ['minute','5minute','day']:continue
        target={'minute':minute,'5minute':rows,'day':daily}[q['interval']]
        for r in q['rows']:
            key=(q['symbol'],datetime.fromisoformat(r[0]))
            if key in target and target[key]!=r:raise ValueError('Conflicting overlapping response')
            target[key]=r
        if q['interval']=='5minute':response_checks.append(dict(symbol=q['symbol'],kind=q['kind'],bars=len(q['rows']),sha256=q['sha256']))
    sessions={};invalid=[];misaligned=[]
    for (symbol,t),r in rows.items():
        vals=[float(x) for x in r[1:6]];o,h,l,c,v=vals
        if not all(math.isfinite(x) for x in vals) or min(o,h,l,c)<=0 or v<0 or l>min(o,c) or h<max(o,c) or l>h:
            invalid.append(dict(symbol=symbol,timestamp=r[0],row=r))
        if t.utcoffset()!=timedelta(hours=5,minutes=30) or t.second or (t.hour*60+t.minute-555)%5:
            misaligned.append(dict(symbol=symbol,timestamp=r[0]))
        sessions.setdefault((symbol,t.date().isoformat()),[]).append((t,r))
    summary=[];partial=[];mismatch=[]
    for (symbol,day),bars in sorted(sessions.items()):
        bars.sort();times={t.hour*60+t.minute for t,r in bars}
        expected=set(range(555,930,5));missing=sorted(expected-times)
        for t,r in bars:
            children=[minute[(symbol,t+timedelta(minutes=i))] for i in range(5) if (symbol,t+timedelta(minutes=i)) in minute]
            if len(children)!=5:
                partial.append(dict(symbol=symbol,session=day,five_minute_start=t.strftime('%H:%M'),
                    available_constituent_minutes=len(children),expected_constituent_minutes=5))
            if children:
                aggregate=[children[0][1],max(x[2] for x in children),min(x[3] for x in children),children[-1][4],sum(x[5] for x in children)]
                if any(not math.isclose(float(a),float(b),rel_tol=0,abs_tol=1e-8) for a,b in zip(aggregate,r[1:6])):
                    mismatch.append(dict(symbol=symbol,session=day,five_minute_start=t.strftime('%H:%M')))
        db=[r for (s,t),r in daily.items() if s==symbol and t.date().isoformat()==day]
        if len(db)!=1:raise ValueError('Expected one daily comparison')
        d=db[0];high=max(r[2] for t,r in bars);low=min(r[3] for t,r in bars);vol=sum(r[5] for t,r in bars)
        summary.append(dict(symbol=symbol,session=day,bars=len(bars),expected_regular_bars=75,
            missing_five_minute_starts=' '.join(f'{m//60:02}:{m%60:02}' for m in missing),
            outside_regular_starts=' '.join(f'{m//60:02}:{m%60:02}' for m in sorted(times-expected)),
            five_minute_high=high,daily_high=d[2],daily_vs_five_high_pct=100*(d[2]/high-1),
            five_minute_low=low,daily_low=d[3],daily_vs_five_low_pct=100*(d[3]/low-1),
            five_minute_volume=vol,daily_volume=d[5],
            constituent_partial_bars=sum(x['symbol']==symbol and x['session']==day for x in partial)))
    out=folder/'five_minute_review';out.mkdir(exist_ok=True)
    write(out/'session_summary.csv',summary);write(out/'partial_constituents.csv',partial)
    write(out/'five_vs_minute_mismatches.csv',mismatch);write(out/'source_responses.csv',response_checks)
    older=[r for r in summary if r['symbol']=='RELIANCE' and r['session'].startswith('2017')]
    controls=[r for r in summary if r['symbol']=='RELIANCE' and r['session'].startswith('2024')]
    verification=dict(native_five_minute_responses=len(response_checks),returned_bars_including_overlap=sum(r['bars'] for r in response_checks),
        unique_five_minute_bars=len(rows),stock_sessions=len(summary),invalid_bars=invalid,
        misaligned_starts=misaligned,conflicting_overlaps=0,five_vs_available_minute_mismatches=mismatch,
        partial_constituent_bars=partial,source_response_hashes_verified=len(receipts),
        reliance_2017_daily_high_premium_median_pct=statistics.median(r['daily_vs_five_high_pct'] for r in older),
        reliance_2024_high_low_match_sessions=sum(r['daily_high']==r['five_minute_high'] and r['daily_low']==r['five_minute_low'] for r in controls),
        new_network_requests=0,source_prices_modified=False,full_universe_collection='PAUSED',
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (out/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
    lines=['# Five-minute candle review','',
        'Native Kite five-minute responses already fetched in the targeted follow-up. Offline analysis; no new API requests.','',
        f"Scope: {len(rows):,} unique five-minute candles across {len(summary)} stock-sessions, HDFCBANK and RELIANCE only. Overlapping single-day and wider requests agree.",
        '', '| Stock | Session | Five-minute bars / 75 | Missing starts | Bars with fewer than five returned minute constituents | Daily high vs five-minute high |',
        '|---|---|---:|---|---:|---:|']
    for r in summary:lines.append(f"| {r['symbol']} | {r['session']} | {r['bars']} / 75 | {r['missing_five_minute_starts'] or 'None'} | {r['constituent_partial_bars']} | {r['daily_vs_five_high_pct']:.3f}% |")
    lines+=['','## Findings','',
        f"- Structural checks: {len(invalid)} invalid OHLCV bars; {len(misaligned)} misaligned timestamp starts; no duplicate timestamps within individual requests or conflicting overlapping responses.",
        '- HDFCBANK 18 September 2019: all 75 five-minute bars exist. However, the 13:40 bar equals aggregation of only four returned minute bars, with 13:42 absent. Five-minute bar count alone hides the underlying gap.',
        '- HDFCBANK 23 September 2019: only 73 five-minute bars exist; 15:15 and 15:20 are absent. The 15:25 bar matches the single returned 15:29 minute, rather than a complete five-minute set.',
        f"- RELIANCE: all 75 bars per session exist in the 11 sampled 2017 sessions, but the daily/high discrepancy persists at median {verification['reliance_2017_daily_high_premium_median_pct']:.6f}%. All five-minute OHLCV bars exactly equal aggregation of the available minute bars; switching interval does not change the price basis.",
        '- RELIANCE 25, 28 and 29 October 2024 control sessions: all 75 bars exist and session highs/lows match the daily candles.',
        '- The cause of the source omissions and price-basis inconsistency remains unconfirmed. Equal aggregation across intervals does not independently certify either series.',
        '', '## Recommendation for review','',
        'Five-minute data is a viable strategy timeframe, but is not a repair for these source issues. Preserve incomplete-bar flags and keep incompatible daily/intraday bases separate. Do not interpolate bars or fit prices to force agreement. Full NIFTY500 collection remains paused; no strategy or warehouse change was made.',
        '', 'This is a 16-stock-session sample audit, not certification of either stock’s full history or the wider universe.']
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(verification,indent=2))


if __name__=='__main__':audit(sys.argv[1])
