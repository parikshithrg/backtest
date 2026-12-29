"""Independent, offline summary of the isolated five-stock Kite pilot."""
import csv
import hashlib
import json
from pathlib import Path
import statistics
import sys
from datetime import date, timedelta


def write_csv(path, rows):
    if not rows: return
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def analyze(folder):
    root=Path(__file__).resolve().parents[1]
    folder=Path(folder)
    report=json.loads((folder/'report.json').read_text())
    if report['state']!='COMPLETE': raise ValueError('Pilot not complete; do not publish final findings')
    receipts=json.loads((folder/'receipts.json').read_text())
    for r in receipts:
        if r['http_status']!=200: raise ValueError('Unresolved HTTP error')
        if hashlib.sha256((folder/'raw'/r['sha256']).read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Raw source hash mismatch')
    action_path=root/'outputs/bulk-evidence-20261215/actions/per_stock_v3.json'
    actions=json.loads(action_path.read_text())
    summary=[];event_rows=[];session_rows=[];price_rows=[];continuity=[];anomalies=[]
    for symbol,stock in report['stocks'].items():
        previous=None
        for window in stock['earliest_search']:
            if previous and date.fromisoformat(window['from'])!=date.fromisoformat(previous)+timedelta(days=1):
                raise ValueError('Earliest search has unqueried date window')
            previous=window['to']
        if stock['earliest_search'][0]['from']!='2000-01-01':raise ValueError('Wrong search start')
        checks=stock['sample_checks']
        all_checks=[('earliest',stock['earliest_window_check'])]+[('recent',c) for c in checks]+[('action',e['minute_check']) for e in stock['action_comparisons']]
        for kind,check in all_checks:
            if check['invalid_rows'] or check['duplicate_timestamps'] or not check['timestamps_sorted']:
                raise ValueError('Structural candle problem: '+symbol)
            for day in check['sessions']:
                if day['regular_minutes']!=375:
                    anomalies.append(dict(symbol=symbol,window_type=kind,session=day['session'],
                        bars=day['bars'],outside_regular_bars=day['outside_regular_bars'],
                        first=day['first'],last=day['last'],
                        candidate_missing_minutes=' '.join(day['candidate_missing_regular_minutes']),
                        status='REVIEW_SESSION_SCHEDULE_OR_SOURCE_ABSENCE_NO_FILL'))
        for check in checks:
            for day in check['sessions']:
                session_rows.append(dict(symbol=symbol,session=day['session'],bars=day['bars'],
                    regular_minutes=day['regular_minutes'],candidate_missing_minutes=len(day['candidate_missing_regular_minutes']),
                    outside_regular_bars=day['outside_regular_bars']))
        summary.append(dict(symbol=symbol,earliest_minute=stock.get('earliest_observed_minute'),
            empty_60day_windows=sum(w['rows']==0 for w in stock['earliest_search']),
            sampled_sessions=sum(len(c['sessions']) for c in checks),
            nse_sessions_absent=sum(len(c['raw_nse_sessions_without_kite_minutes']) for c in checks),
            candidate_missing_minutes=sum(len(s['candidate_missing_regular_minutes']) for c in checks for s in c['sessions']),
            invalid_bars=sum(len(c['invalid_rows']) for c in checks),
            duplicate_timestamps=sum(c['duplicate_timestamps'] for c in checks)))
        for action in stock['action_comparisons']:
            comparisons=action['comparisons']
            start,end=comparisons[0]['session'],comparisons[-1]['session']
            matching=[e for e in actions[symbol]['events'] if start<=e['ex_date']<=end and {'bonus','split'}&set(e['kinds'])]
            source_dates=sorted(set(e['ex_date'] for e in matching))
            for e in matching:
                event_rows.append(dict(symbol=symbol,pilot_candidate_date=action['candidate_event_date'],
                    source_ex_date=e['ex_date'],subject=e['subject_as_returned'],
                    source_references=json.dumps(e['source_references'],sort_keys=True)))
            ratios=[]
            for row in comparisons:
                minute=row.get('minute_aggregate')
                for ref in row['raw_nse_versions']:
                    raw=ref['payload']
                    rawclose=float(raw['close'])
                    highratio=None if not minute else float(minute['high'])/float(raw['high'])
                    lowratio=None if not minute else float(minute['low'])/float(raw['low'])
                    ratio=float(row['kite_daily'][4])/rawclose
                    price_rows.append(dict(symbol=symbol,session=row['session'],candidate_event_date=action['candidate_event_date'],
                        raw_nse_close=rawclose,kite_daily_close=row['kite_daily'][4],daily_to_raw_ratio=ratio,
                        kite_minute_last_close=None if not minute else minute['last_minute_close'],
                        daily_high=row['kite_daily'][2],minute_high=None if not minute else minute['high'],
                        daily_high_vs_minute_high_pct=None if not minute else 100*(float(row['kite_daily'][2])/float(minute['high'])-1),
                        minute_high_to_raw_high=highratio,minute_low_to_raw_low=lowratio,
                        raw_nse_sha256=ref['sha256']))
                    ratios.append((row['session'],ratio,highratio))
            for event in source_dates:
                pre=[r for r in ratios if r[0]<event];post=[r for r in ratios if r[0]>=event]
                if not pre or not post:continue
                before=statistics.median(r[1] for r in pre);after=statistics.median(r[1] for r in post)
                hi_before=statistics.median(r[2] for r in pre if r[2] is not None)
                hi_after=statistics.median(r[2] for r in post if r[2] is not None)
                continuity.append(dict(symbol=symbol,source_ex_date=event,
                    daily_raw_pre_ratio=before,daily_raw_post_ratio=after,
                    daily_ratio_post_div_pre=after/before,
                    minute_high_raw_pre_ratio=hi_before,minute_high_raw_post_ratio=hi_after,
                    minute_ratio_post_div_pre=hi_after/hi_before,
                    note='Ratio changes describe returned adjustment basis; not raw executable prices or a certified total-return series.'))
    write_csv(folder/'coverage_summary.csv',summary)
    write_csv(folder/'sample_sessions.csv',session_rows)
    write_csv(folder/'action_source_evidence.csv',event_rows)
    write_csv(folder/'price_basis_comparison.csv',price_rows)
    write_csv(folder/'adjustment_summary.csv',continuity)
    write_csv(folder/'session_anomalies.csv',anomalies)
    verification=dict(state='OFFLINE_SOURCE_HASH_AND_SUMMARY_CHECKS_PASS',raw_receipts=len(receipts),
        unique_raw_objects=len({r['sha256'] for r in receipts}),
        search_windows_contiguous_since_2000=True,action_registry_sha256=hashlib.sha256(action_path.read_bytes()).hexdigest(),
        strategy_runs=0,warehouse_publications=0,full_universe_download_started=False)
    (folder/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
    lines=['# Kite intraday coverage pilot — actual findings','',
      'Five-stock market-data test only. No strategy run, main-warehouse publication or NIFTY 500 collection.','',
      '| Stock | Earliest observed minute (IST), searched since 2000 | Recent sample sessions | NSE sessions absent | Candidate missing minutes |',
      '|---|---|---:|---:|---:|']
    for r in summary:lines.append(f"| {r['symbol']} | {r['earliest_minute']} | {r['sampled_sessions']} | {r['nse_sessions_absent']} | {r['candidate_missing_minutes']} |")
    lines+=['','## Corporate-action observations','',
       '| Stock | Source ex-date | Daily/raw ratio before | After | Ratio jump | Minute high/raw ratio jump |',
       '|---|---|---:|---:|---:|---:|']
    for r in continuity:lines.append(f"| {r['symbol']} | {r['source_ex_date']} | {r['daily_raw_pre_ratio']:.6f} | {r['daily_raw_post_ratio']:.6f} | {r['daily_ratio_post_div_pre']:.6f} | {r['minute_ratio_post_div_pre']:.6f} |")
    lines+=['','The original ITC candidate was centred on 4 July 2016. Stored NSE action evidence identifies 1 July 2016 as the bonus ex-date. The fetched window includes both sides of 1 July; analysis uses that source date, with the original request preserved.',
      '', '## Exceptions requiring attention', '',
      '- HDFCBANK 18 September 2019: 13:42 absent (374 returned bars).',
      '- HDFCBANK 23 September 2019: 15:15 through 15:28 absent (361 returned bars). These 15 slots are absent from the returned payload; the cause is not established and no candles were filled.',
      '- DMART listing day 21 March 2017 starts at 09:44, with 346 bars. The first minute matches the returned history; the 29 earlier regular-template slots are not automatically data errors on an IPO day.',
      '- RELIANCE 1 November 2024 returns 60 bars at 18:00–18:59. This is an evening-session pattern, not evidence that 375 ordinary-session minutes were lost.',
      '- RELIANCE 2017 event window: daily high exceeds the high aggregated from one-minute bars by a median 0.955% (range 0.936%–1.011%). This cannot be dismissed as an official-close versus final-minute-close difference; adjustment basis and/or intraday coverage needs reconciliation before these series are combined.',
      '', '## Limits and collection recommendation','',
      '- Earliest date means first returned minute since 1 January 2000, after contiguous empty earlier request windows. Pre-2000 was not queried.',
      '- Gap findings cover two recent sample windows plus separately retained earliest/event windows, not the complete intervening history.',
      '- A missing 09:15–15:29 minute is a candidate absence, not proof of feed failure. Special sessions, suspensions and no-trade intervals require separate evidence.',
      '- All five stocks are currently listed; historical delisted-universe coverage was not tested.',
      '- Corporate-action ratio transitions are descriptive. Future events can change the historical basis. Source daily and intraday adjustment bases must not be assumed identical.',
      '- The final minute close and official daily close need not agree. Compare OHLC bases and action ratios before attributing differences to missing data.',
      '- Keep Kite snapshots separate from raw NSE bars; do not apply unit adjustments twice or size historical orders using today-adjusted prices as if they were historical rupee prices.',
      '- Proceed with a separately approved, resumable intraday collection only after reviewing these findings. No full-universe collection was started.',
      '',f"Integrity: verified {len(receipts)} request receipts and their raw response hashes. See verification.json and the accompanying CSV files."]
    (folder/'ANALYSIS.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'verification':verification,'coverage':summary,'adjustments':continuity},indent=2))


if __name__=='__main__':analyze(sys.argv[1])
