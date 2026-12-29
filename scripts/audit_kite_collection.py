"""Read-only snapshots of collection progress and source quality; no API calls."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.kite_collection import HOME,atomic,now,status


def csv_write(path,rows):
    if not rows:return
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def audit():
    plan=json.loads((HOME/'plan.json').read_text());progress=status()
    c=sqlite3.connect((HOME/'collection.sqlite3').as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row
    c.execute('BEGIN')
    per_symbol=[dict(r) for r in c.execute('''SELECT symbol,interval,COUNT(*) planned_chunks,
      SUM(status='COMPLETE') completed_chunks,SUM(status='UNMAPPED') unmapped_chunks,
      SUM(status='ERROR') error_chunks,SUM(rows) captured_rows FROM tasks GROUP BY symbol,interval ORDER BY symbol,interval''')]
    dates={(r['symbol'],r['interval']):dict(r) for r in c.execute('SELECT symbol,interval,MIN(session) first_observed,MAX(session) last_observed,COUNT(*) observed_sessions FROM sessions GROUP BY symbol,interval')}
    for row in per_symbol:
        observed=dates.get((row['symbol'],row['interval']),{})
        row.update(first_observed=observed.get('first_observed'),last_observed=observed.get('last_observed'),observed_sessions=observed.get('observed_sessions',0))
    # Only flag days whose intraday request window actually completed. Pending
    # history is not mislabeled as a missing source session.
    missing=[dict(r) for r in c.execute('''SELECT d.symbol,d.session,
      'DAILY_SESSION_WITHOUT_INTRADAY_CANDLES_IN_COMPLETED_WINDOW' code
      FROM sessions d LEFT JOIN sessions i ON i.symbol=d.symbol AND i.session=d.session AND i.interval='5minute'
      WHERE d.interval='day' AND d.session>=? AND i.symbol IS NULL AND EXISTS(
      SELECT 1 FROM tasks t WHERE t.symbol=d.symbol AND t.interval='5minute' AND t.status='COMPLETE'
        AND t.start<=d.session AND t.end>=d.session) ORDER BY d.symbol,d.session''',(plan['starts']['5minute'],))]
    tasks=c.execute("SELECT id,symbol,interval,sha,rows FROM tasks WHERE status='COMPLETE' ORDER BY id").fetchall()
    indices=sorted(set([0,len(tasks)-1]+[len(tasks)*i//8 for i in range(8)])) if tasks else []
    checked=[]
    for i in indices:
        row=tasks[i];path=HOME/'objects'/row['sha'][:2]/(row['sha']+'.json.gz');body=gzip.decompress(path.read_bytes())
        valid=hashlib.sha256(body).hexdigest()==row['sha'] and len(json.loads(body)['data']['candles'])==row['rows']
        checked.append(dict(task_id=row['id'],symbol=row['symbol'],interval=row['interval'],sha256=row['sha'],raw_hash_and_row_count_match=valid))
    # Preserve detailed native flags separately from the aggregate UI counts.
    issues=[dict(r) for r in c.execute('SELECT task_id,symbol,session,code,detail FROM issues ORDER BY symbol,session,code')]
    c.rollback();c.close()
    out=ROOT/'outputs/kite-collection-audits'/now().replace(':','').replace('+','_');out.mkdir(parents=True)
    csv_write(out/'stock_progress.csv',per_symbol);csv_write(out/'whole_session_absences.csv',missing);csv_write(out/'source_quality_flags.csv',issues)
    atomic(out/'progress.json',progress);atomic(out/'source_integrity_sample.json',checked)
    integrity_state='PASS' if checked and all(r['raw_hash_and_row_count_match'] for r in checked) else ('FAIL' if checked else 'NOT_RUN_NO_COMPLETED_SOURCES')
    lines=['# Native Kite collection progress audit','',f"Snapshot: {now()}",
      f"State: {progress['runtime']['status']}",
      f"Request completion: {progress['completed_chunks']:,} / {progress['planned_chunks']:,} ({progress['request_completion_pct']}%). Remaining: {progress['request_remaining_pct']}% of planned request chunks.",
      '', 'This percentage is NOT historical-data completeness or backtest readiness.',
      '',f"Source-integrity samples checked: {len(checked)}. State: {integrity_state}.",
      f"Daily-observed sessions without intraday candles inside already-completed intraday request windows: {len(missing)}. These include possible availability-floor/no-trade/schedule differences; causes are not certified.",
      '', 'See stock_progress.csv for dates, row counts and error/unmapped states; source_quality_flags.csv retains native flags. No prices were filled or rescaled, and no released backtest dataset was activated.']
    (out/'REPORT.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(dict(report=str(out/'REPORT.md'),completed_chunks=progress['completed_chunks'],planned_chunks=progress['planned_chunks'],completion_pct=progress['request_completion_pct'],source_samples=len(checked),sample_integrity_state=integrity_state,whole_session_candidates=len(missing)),indent=2))


if __name__=='__main__':audit()
