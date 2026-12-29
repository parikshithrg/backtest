"""Save synthetic event replay ledgers reconciled with predeclared answers."""
from dataclasses import asdict
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.corporate_actions import Action
from backtests.execution import Bar, Config, Order, run


def main():
    reference=ROOT/'data/fixtures/event_execution_known_answers.json'
    fixture=json.loads(reference.read_text())
    sessions=tuple(fixture['sessions'])
    generated=[]
    for case in fixture['cases']:
        bars=tuple(Bar(s,p,p,p,p,1000) for s,p in zip(sessions,case['closes']))
        orders=tuple(Order(str(i),sessions[index],side,quantity)
                     for i,(index,side,quantity) in enumerate(case['orders']))
        event=case['event']
        release=date.fromisoformat(sessions[event['release_index']]) if event['release_index'] is not None else None
        action=Action('event',event['kind'],fixture['instrument'],date.fromisoformat(sessions[event['ex_index']]),
                      date.fromisoformat(sessions[0]),'synthetic predeclared notice',
                      numerator=Decimal(event.get('numerator','1')),denominator=Decimal(event.get('denominator','1')),
                      cash_per_unit=Decimal(event.get('cash_per_unit','0')),
                      payable_on=release if event['kind']=='dividend' else None,
                      tradable_on=release if event['kind']=='bonus' else None)
        cfg=Config(fixture['capital'],fixture['fee_per_fill'],'0','.01',0)
        result=run(bars,sessions,orders,cfg,actions=(action,),instrument=fixture['instrument'],
                   event_policy=fixture['policy'])
        actual=dict(cash=[s.cash for s in result.equity], equity=[s.equity for s in result.equity],
                    units=[s.units for s in result.equity],pending=[s.pending_units for s in result.equity],
                    receivables=[s.cash_receivables for s in result.equity],
                    trade_net=[t.net for t in result.trades],trade_distributions=[t.distributions for t in result.trades],
                    fill_quantities=[f.quantity for f in result.fills])
        checks={key:values==[Decimal(str(v)) for v in case['expected'][key]] for key,values in actual.items()}
        if not all(checks.values()):
            raise RuntimeError(f"Manual event replay mismatch {case['id']}: {checks}")
        generated.append(dict(id=case['id'],checks=checks,result=asdict(result)))
    source_paths=[reference,Path(__file__).resolve(),ROOT/'src/backtests/execution.py',
                  ROOT/'src/backtests/execution_actions.py',ROOT/'src/backtests/corporate_actions.py',
                  ROOT/'docs/EVENT_REPLAY_CONTRACT.md',ROOT/'tests/test_event_execution.py',
                  ROOT/'data/processed/RELIANCE/daily_prices_nse.csv']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}
    if hashes['data/processed/RELIANCE/daily_prices_nse.csv']!='91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98':
        raise RuntimeError('original Reliance price snapshot changed')
    output=ROOT/'outputs/event-replay-v1/reference_reconciliation.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    payload=dict(schema='synthetic-event-replay-check-v1',historical_strategy_runs=0,
                 manual_cases_passed=len(generated),source_sha256=hashes,cases=generated)
    output.write_text(json.dumps(payload,default=str,indent=2)+'\n')
    print(json.dumps(dict(manual_cases_passed=len(generated),historical_strategy_runs=0,report=str(output)),indent=2))


if __name__=='__main__':main()
