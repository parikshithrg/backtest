"""Write synthetic demerger ledgers and compare predeclared manual paths."""
from dataclasses import asdict
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.corporate_actions import Action, Mark
from backtests.execution import Bar, Config, Order, run


def main():
    reference=ROOT/'data/fixtures/demerger_execution_known_answers.json'
    fixture=json.loads(reference.read_text())
    sessions=tuple(fixture['sessions'])
    generated=[]
    for case in fixture['cases']:
        bars=tuple(Bar(s,p,p,p,p,1000) for s,p in zip(sessions,case['parent_prices']))
        orders=tuple(Order(str(i),sessions[index],side,quantity)
                     for i,(index,side,quantity) in enumerate(case['orders']))
        release=date.fromisoformat(sessions[case['release_index']]) if case['release_index'] is not None else None
        action=Action('demerger','demerger',fixture['parent'],date.fromisoformat(sessions[2]),
                      date.fromisoformat(sessions[0]),'synthetic predeclared demerger',
                      resulting_symbol=fixture['child'],tradable_on=release)
        marks=tuple(Mark(fixture['child'],Decimal(price),date.fromisoformat(sessions[index]),basis,
                         'synthetic dated child observation') for index,price,basis in case['marks'])
        cfg=Config(fixture['capital'],fixture['fee'],'0','.01',0)
        result=run(bars,sessions,orders,cfg,actions=(action,),instrument=fixture['parent'],
                   event_policy=fixture['policy'],child_marks=marks,max_child_mark_stale_days=case['stale_days'])
        actual=dict(cash=[s.cash for s in result.equity],equity=[s.equity for s in result.equity],
                    parent_units=[s.units for s in result.equity],
                    child_units=[sum(c.units for c in s.child_positions) for s in result.equity],
                    child_pending=[sum(c.pending_units for c in s.child_positions) for s in result.equity])
        checks={key:values==[Decimal(str(v)) for v in case['expected'][key]] for key,values in actual.items()}
        checks.update(closed_trades=len(result.trades)==case['expected']['closed_trades'],
                      parent_disposals=len(result.parent_disposals)==case['expected']['parent_disposals'])
        if not all(checks.values()):
            raise RuntimeError(f"Demerger reference mismatch {case['id']}: {checks}")
        generated.append(dict(id=case['id'],checks=checks,result=asdict(result)))
    sources=[reference,Path(__file__).resolve(),ROOT/'src/backtests/execution.py',
             ROOT/'src/backtests/execution_actions.py',ROOT/'src/backtests/corporate_actions.py',
             ROOT/'docs/DEMERGER_REPLAY_CONTRACT.md',ROOT/'tests/test_demerger_execution.py',
             ROOT/'data/processed/RELIANCE/daily_prices_nse.csv']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    if hashes['data/processed/RELIANCE/daily_prices_nse.csv']!='91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98':
        raise RuntimeError('original price snapshot changed')
    path=ROOT/'outputs/demerger-replay-v1/reference_reconciliation.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    payload=dict(schema='synthetic-demerger-check-v1',manual_cases_passed=len(generated),
                 historical_strategy_runs=0,source_sha256=hashes,cases=generated)
    path.write_text(json.dumps(payload,default=str,indent=2)+'\n')
    print(json.dumps(dict(manual_cases_passed=len(generated),historical_strategy_runs=0,report=str(path)),indent=2))


if __name__=='__main__':main()
