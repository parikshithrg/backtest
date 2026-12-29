"""Inspect raw sources underlying flagged stock-history gaps without changing quotes."""
import argparse
import csv
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.collection_reader import connect, read_report
from backtests.data_store import atomic_json, digest, utc_now
from backtests.gap_evidence import investigate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT / 'data/public_collection')
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/gap-evidence-v1')
    args = parser.parse_args()
    coverage_path = args.root / 'coverage_audit.json'
    plan_path = args.root / 'symbol_history.json'
    coverage = json.loads(coverage_path.read_text())
    plan = json.loads(plan_path.read_text())['plan']
    connection = connect(args.root)
    try:
        report = investigate(connection, coverage, read_report(args.root), plan,
            lambda n, total: print(json.dumps(dict(archives_done=n, archives_total=total)), flush=True))
    finally:
        connection.close()
    report.update(generated_at_utc=utc_now(), coverage_sha256=digest(coverage_path.read_bytes()),
                  symbol_plan_sha256=digest(plan_path.read_bytes()))
    atomic_json(args.output / 'gap_evidence.json', report)
    with (args.output / 'gap_summary.csv').open('w', newline='') as handle:
        writer = csv.writer(handle); writer.writerow(['symbol', 'gaps', *sorted(report['counts'])])
        for symbol, counts in sorted(report['per_symbol'].items(), key=lambda r: (-sum(r[1].values()), r[0])):
            writer.writerow([symbol, sum(counts.values()), *(counts.get(k, 0) for k in sorted(report['counts']))])
    print(json.dumps({k: v for k, v in report.items() if k not in ('gaps', 'archives', 'per_symbol')}, indent=2))


if __name__ == '__main__':
    main()
