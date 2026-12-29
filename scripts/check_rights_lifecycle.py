"""Reconcile synthetic rights paths; never runs the historical execution engine."""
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
from backtests.rights import (RightsIssue, CallNotice, ConversionNotice, accrue_issue, subscribe_all,
    deliver_partly_paid, announce_call, pay_call, convert_fully_paid, expire_rights, value_rights)

dt=date.fromisoformat


def main():
    reference=ROOT/'data/fixtures/rights_lifecycle_known_answers.json'
    fixture=json.loads(reference.read_text());f=fixture['issue']
    terms=RightsIssue(f['event_id'],f['parent'],f['entitlement'],f['partly_paid'],dt(f['known_on']),dt(f['ex_on']),
        dt(f['rights_deliver_on']),dt(f['partly_paid_deliver_on']),dt(f['deadline']),f['numerator'],f['denominator'],
        Decimal(f['full_price']),Decimal(f['initial_payment']),'synthetic issue notice')
    def initial(issue=terms,cash=fixture['initial_cash']):
        return accrue_issue(issue,cash=cash,parent_units=fixture['parent_units'],parent_basis=fixture['parent_basis'],
            eligible_units=fixture['eligible_units'],as_of=issue.ex_on)
    def subscribe(state):
        return subscribe_all(state,decision_known_on=dt('2020-01-08'),as_of=dt('2020-01-09'))
    def call(index):
        row=fixture['calls'][index]
        return CallNotice(row['id'],dt(row['known_on']),dt(row['due_on']),Decimal(row['amount']),'synthetic call notice')
    def quote(symbol,price,on):
        return Mark(symbol,Decimal(price),dt(on),'scenario_only','synthetic dated quote')
    def valuation(state,row):
        return value_rights(state,as_of=dt(row['on']),parent_mark=quote(terms.parent,row['parent_mark'],row['on']),
            rights_mark=quote(terms.entitlement,row['rights_mark'],row['on']) if 'rights_mark' in row else None,
            partly_paid_mark=quote(terms.partly_paid,row['partly_paid_mark'],row['on']) if 'partly_paid_mark' in row else None)
    start=initial()
    subscribed=deliver_partly_paid(subscribe(start),as_of=dt('2020-01-09'))
    subscribed=announce_call(subscribed,call(0),as_of=dt('2020-01-09'))
    first=pay_call(subscribed,'first',as_of=dt('2020-01-10'))
    first=announce_call(first,call(1),as_of=dt('2020-01-10'))
    final=pay_call(first,'final',as_of=dt('2020-01-13'))
    cn=fixture['conversion']
    converted=convert_fully_paid(final,ConversionNotice(dt(cn['known_on']),dt(cn['deliver_on']),
        'synthetic conversion notice'),as_of=dt(cn['deliver_on']))
    staged=[]
    for state,row in zip((start,subscribed,first,final,converted),fixture['staged_path']):
        value=valuation(state,row)
        checks={key:getattr(state,key)==Decimal(str(row[key])) for key in
                ('cash','reserved','spendable','parent_units','rights_units','partly_paid_units')}
        checks['equity']=value.total==Decimal(row['equity'])
        if 'parent_basis' in row:
            checks['parent_basis']=state.parent_basis==Decimal(row['parent_basis'])
        if not all(checks.values()):
            raise RuntimeError(f"Rights reference mismatch {row['stage']}: {checks}")
        staged.append(dict(stage=row['stage'],checks=checks,state=asdict(state),valuation=asdict(value)))
    lapsed=expire_rights(start,as_of=dt(fixture['lapse']['on']))
    lapse_value=valuation(lapsed,fixture['lapse'])
    if (lapse_value.total!=Decimal(fixture['lapse']['equity']) or lapsed.rights_units
            or lapsed.cash!=Decimal(fixture['lapse']['cash']) or lapsed.parent_units!=fixture['lapse']['parent_units']):
        raise RuntimeError('rights lapse reference mismatch')
    pending=subscribe(initial(replace(terms,partly_paid_deliver_on=None)))
    pending_value=valuation(pending,fixture['staged_path'][1])
    pending_expected=fixture['unknown_partly_paid_delivery']
    if (pending_value.pending_partly_paid_units!=pending_expected['pending_units']
            or pending_value.total!=Decimal(pending_expected['equity'])
            or pending.cash!=Decimal(pending_expected['cash']) or pending.reserved!=Decimal(pending_expected['reserved'])):
        raise RuntimeError('unknown allocation delivery reference mismatch')
    funding=initial(cash=fixture['insufficient_full_funding']['cash'])
    try:
        subscribe(funding)
    except ValueError as error:
        if 'insufficient full subscription funding' not in str(error):
            raise
    else:
        raise RuntimeError('insufficient full funding was accepted')
    if funding.cash!=Decimal(50) or funding.reserved or funding.rights_units!=2:
        raise RuntimeError('failed subscription mutated original state')
    sources=[reference,Path(__file__).resolve(),ROOT/'src/backtests/rights.py',
             ROOT/'src/backtests/corporate_actions.py',ROOT/'docs/RIGHTS_LIFECYCLE_CONTRACT.md',
             ROOT/'tests/test_rights_lifecycle.py',ROOT/'data/processed/RELIANCE/daily_prices_nse.csv']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    if hashes['data/processed/RELIANCE/daily_prices_nse.csv']!='91f1f6af9f353eeac2e27b068db20d695998df29ff85c834f0f1b6a27f17be98':
        raise RuntimeError('original Reliance price snapshot changed')
    payload=dict(schema='synthetic-rights-lifecycle-check-v1',historical_strategy_runs=0,execution_engine_integrated=False,
        reference_paths_passed=4,staged_snapshots_passed=len(staged),source_sha256=hashes,staged=staged,
        lapse=dict(state=asdict(lapsed),valuation=asdict(lapse_value)),
        pending_allocation=dict(state=asdict(pending),valuation=asdict(pending_value)),
        insufficient_funding=dict(outcome='rejected_without_mutation',state=asdict(funding)))
    output=ROOT/'outputs/rights-lifecycle-v1/reference_reconciliation.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(payload,default=str,indent=2)+'\n')
    print(json.dumps(dict(reference_paths_passed=4,staged_snapshots_passed=len(staged),
                         historical_strategy_runs=0,execution_engine_integrated=False,report=str(output)),indent=2))


if __name__=='__main__':main()
