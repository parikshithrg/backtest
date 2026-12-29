"""Evidence-based collection dispositions; no price filling or execution admission."""
from datetime import date

def classify_withdrawal(gaps,*,symbol,withdrawal_on,admission_on,evidence_hashes):
    left=date.fromisoformat(withdrawal_on);right=date.fromisoformat(admission_on)
    if left>=right or not evidence_hashes:raise ValueError('Invalid supported withdrawal interval')
    if any(len(h)!=64 or any(c not in '0123456789abcdef' for c in h) for h in evidence_hashes):raise ValueError('Invalid evidence hash')
    cases=[];active=[];explained=[];seen=set()
    for raw in gaps:
        key=raw['symbol'],raw['session']
        if key in seen:raise ValueError('Duplicate stock/date case')
        seen.add(key);day=date.fromisoformat(raw['session']);case=dict(raw)
        if raw['symbol']==symbol and left<=day<right:
            case.update(collection_disposition='DOCUMENTED_NSE_PERMITTED_DEALINGS_WITHDRAWAL_INTERVAL',unresolved_price_availability=False,ordinary_price_fill=False,recovered_price=False,backtest_admitted=False,evidence_sha256=list(evidence_hashes),qualification='Announced withdrawal until next documented admission; intervening supersession/all possible segments and identity continuity not exhaustively certified')
            explained.append(case)
        else:active.append(case)
        cases.append(case)
    return dict(schema='working-collection-availability-dispositions-v1',all_cases=cases,active_cases=active,explained_cases=explained,total_reference_cases=len(cases),unresolved_reference_cases=len(active),explained_availability_cases=len(explained),unresolved_stocks=len({x['symbol'] for x in active}),ordinary_prices_recovered=0)

def extend_ledger(prior,intervals):
    """Add supported dispositions while retaining earlier cases and explanations."""
    key=lambda r:(r['symbol'],r['session'])
    cases={key(r):r for r in prior['all_cases']};active=list(prior['active_cases']);explained=list(prior['explained_cases'])
    ak={key(r) for r in active};ek={key(r) for r in explained}
    if len(cases)!=len(prior['all_cases']) or ak&ek or ak|ek!=set(cases) or len(ak)!=len(active) or len(ek)!=len(explained):raise ValueError('Prior ledger partition inconsistent')
    windows=[]
    for interval in intervals:
        left=date.fromisoformat(interval['withdrawal_on']);right=date.fromisoformat(interval['admission_on'])
        if any(s==interval['symbol'] and left<b and a<right for s,a,b in windows):raise ValueError('Overlapping new intervals require review')
        windows.append((interval['symbol'],left,right))
        result=classify_withdrawal(active,**{k:interval[k] for k in ('symbol','withdrawal_on','admission_on','evidence_hashes')})
        cases.update({key(r):r for r in result['all_cases']});active=result['active_cases'];explained.extend(result['explained_cases'])
    return dict(schema='working-collection-availability-dispositions-v1',all_cases=list(cases.values()),active_cases=active,explained_cases=explained,total_reference_cases=len(cases),unresolved_reference_cases=len(active),explained_availability_cases=len(explained),unresolved_stocks=len({r['symbol'] for r in active}),ordinary_prices_recovered=0)
