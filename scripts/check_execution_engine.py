"""Generate synthetic execution ledgers and reconcile immutable manual references."""
import argparse
from dataclasses import asdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.execution import Bar, Config, Order, run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/execution-engine-v1')
    args = parser.parse_args()
    fixture_path = ROOT / 'data/fixtures/execution_known_answers.json'
    fixture = json.loads(fixture_path.read_text())
    generated = []
    for case in fixture['cases']:
        bars = tuple(Bar(*values) for values in case['bars'])
        bracket = case.get('bracket', {})
        orders = tuple(Order(str(i), session, side, quantity,
                             bracket.get('stop') if side == 'buy' else None,
                             bracket.get('target') if side == 'buy' else None)
                       for i, (session, side, quantity) in enumerate(case['orders']))
        cfg = Config(initial_cash=case['initial_cash'],
                     fee_per_fill=fixture['assumptions']['fee_per_fill'],
                     slippage=case.get('slippage_per_share', fixture['assumptions']['default_slippage']),
                     tick=fixture['assumptions']['tick'], sale_release_delay=0,
                     branch=case.get('branch', 'stop_first'))
        result = run(bars, tuple(b.session for b in bars), orders, cfg)
        expected = case['expected']
        actual_fills = [[f.session, f.side, f.quantity, f.price, f.fee] for f in result.fills]
        expected_fills = [[f[0], f[1], f[2], Decimal(f[3]), Decimal(f[4])] for f in expected['fills']]
        actual_trades = [[t.entry.quantity, t.entry.price, t.exit.price, t.gross, t.net]
                         for t in result.trades]
        expected_trades = [[t[0]] + list(map(Decimal, t[1:])) for t in expected['closed_trades']]
        reasons = {d.reason for d in result.decisions} | {f.reason for f in result.fills}
        if result.ambiguous_sessions:
            reasons.add('ambiguous_bar')
        checks = dict(fills=actual_fills == expected_fills,
                      trades=actual_trades == expected_trades,
                      cash=[m.cash for m in result.cash_ledger] == list(map(Decimal, expected['cash_ledger'])),
                      end_units=result.equity[-1].units == expected['end_units'],
                      end_equity=result.equity[-1].equity == Decimal(expected['end_equity']),
                      reasons=set(expected['reasons']) <= reasons)
        if not all(checks.values()):
            raise RuntimeError(f"Reference mismatch {case['id']}: {checks}")
        generated.append(dict(id=case['id'], checks=checks, result=asdict(result)))
    args.output.mkdir(parents=True, exist_ok=True)
    sources = [fixture_path, ROOT / 'src/backtests/execution.py',
               ROOT / 'tests/test_execution_engine.py', ROOT / 'docs/SIMULATION_CONTRACT.md',
               Path(__file__).resolve(), ROOT / 'data/processed/RELIANCE/daily_prices_nse.csv']
    payload = dict(schema='synthetic-execution-check-v1', study_type='implementation verification',
                   historical_strategy_runs=0, manual_cases_passed=len(generated),
                   source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in sources}, cases=generated)
    path = args.output / 'reference_reconciliation.json'
    path.write_text(json.dumps(payload, default=str, indent=2) + '\n')
    print(json.dumps(dict(manual_cases_passed=len(generated), historical_strategy_runs=0,
                          report=str(path)), indent=2))


if __name__ == '__main__':
    main()
