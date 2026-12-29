"""Reconcile synthetic integrated trade/rights paths; never loads historical bars."""
from dataclasses import asdict, replace
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.corporate_actions import Mark
from backtests.execution import Bar, Config, Order, run
from backtests.rights import RightsIssue, CallNotice, ConversionNotice
from backtests.rights_execution import RightsReplay

dt=date.fromisoformat


def main():
    reference=ROOT/'data/fixtures/rights_execution_known_answers.json'
    lifecycle=ROOT/'data/fixtures/rights_lifecycle_known_answers.json'
    fixture=json.loads(reference.read_text());terms=json.loads(lifecycle.read_text());f=terms['issue']
    sessions=tuple(fixture['sessions'])
    bars=tuple(Bar(s,p,p,p,p,1000) for s,p in zip(sessions,fixture['parent_prices']))
    issue=RightsIssue(f['event_id'],f['parent'],f['entitlement'],f['partly_paid'],dt(f['known_on']),dt(f['ex_on']),
        dt(f['rights_deliver_on']),dt(f['partly_paid_deliver_on']),dt(f['deadline']),f['numerator'],f['denominator'],
        Decimal(f['full_price']),Decimal(f['initial_payment']),'synthetic issue notice')
    cfg=Config(fixture['capital'],fixture['fee'],'0','.01',0)
    generated=[];first_inputs=None
    for case in fixture['cases']:
        orders=tuple(Order(str(i),sessions[index],side,qty) for i,(index,side,qty) in enumerate(case['orders']))
        calls=tuple(CallNotice(r['id'],dt(r['known_on']),dt(r['due_on']),Decimal(r['amount']),'synthetic call notice')
                    for r in terms['calls']) if case['subscribe'] else ()
        cn=terms['conversion']
        conversion=ConversionNotice(dt(cn['known_on']),dt(cn['deliver_on']),'synthetic conversion notice') if case['convert'] else None
        marks=tuple(Mark(symbol,Decimal(price),dt(sessions[index]),'scenario_only','synthetic dated observation')
                    for index,symbol,price in case['marks'])
        plan=RightsReplay(issue,dt('2020-01-09') if case['subscribe'] else None,
            dt('2020-01-08') if case['subscribe'] else None,calls,conversion,marks)
        result=run(bars,sessions,orders,cfg,rights_replay=plan,event_policy=fixture['policy'])
        actual=dict(cash=[s.cash for s in result.equity],spendable=[s.spendable for s in result.equity],
            reserved=[s.rights_reserved_cash for s in result.equity],equity=[s.equity for s in result.equity],
            units=[s.units for s in result.equity],gross=[t.gross for t in result.trades],
            net=[t.net for t in result.trades],subscription_cost=[t.subscription_cost for t in result.trades])
        checks={name:values==list(map(lambda v:Decimal(str(v)),case['expected'][name])) for name,values in actual.items()}
        checks['closed_trades']=len(result.trades)==case['expected']['closed_trades']
        if not all(checks.values()):
            raise RuntimeError(f"Integrated rights reference mismatch {case['id']}: {checks}")
        generated.append(dict(id=case['id'],checks=checks,result=asdict(result)))
        if first_inputs is None:first_inputs=(orders,plan)
    orders,plan=first_inputs
    try:
        run(bars,sessions,orders,replace(cfg,initial_cash=Decimal(fixture['failure']['capital'])),
            rights_replay=plan,event_policy=fixture['policy'])
    except ValueError as error:
        if 'insufficient full subscription funding' not in str(error):raise
        failure=dict(id=fixture['failure']['id'],outcome='rejected',reason=str(error))
    else:
        raise RuntimeError('insufficient funding accepted')
    sources=[reference,lifecycle,Path(__file__).resolve(),ROOT/'src/backtests/execution.py',
        ROOT/'src/backtests/rights_execution.py',ROOT/'src/backtests/rights.py',
        ROOT/'src/backtests/execution_actions.py',ROOT/'src/backtests/corporate_actions.py',
        ROOT/'tests/test_rights_execution.py',ROOT/'docs/RIGHTS_EXECUTION_CONTRACT.md',
        ROOT/'data/processed/RELIANCE/daily_prices_nse.csv']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    if hashes['data/processed/RELIANCE/daily_prices_nse.csv']!='91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98':
        raise RuntimeError('original Reliance price snapshot changed')
    payload=dict(schema='synthetic-rights-execution-check-v1',execution_engine_integrated=True,
        positive_paths_passed=len(generated),expected_failure_passed=True,historical_strategy_runs=0,
        rights_step_cash_scope='spendable plus reserved funding view; never added to portfolio equity',
        source_sha256=hashes,cases=generated,expected_failure=failure)
    output=ROOT/'outputs/rights-execution-v1/reference_reconciliation.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(payload,default=str,indent=2)+'\n')
    print(json.dumps(dict(positive_paths_passed=len(generated),expected_failure_passed=True,
                         execution_engine_integrated=True,historical_strategy_runs=0,report=str(output)),indent=2))


if __name__=='__main__':main()
