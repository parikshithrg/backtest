"""Gated work planning only. Never audits prices or admits a stock to a backtest."""
from collections import Counter
import csv,io,json
from .data_store import digest,encoded

CHECKS=('source_versions_and_conflicts','dated_security_identity','calendar_gaps_and_coverage','ohlcv_and_units','corporate_actions_and_adjustment_basis','verified_usable_windows')

def validate_policy(policy):
    if policy.get('schema')!='universe-readiness-policy-v1' or tuple(policy.get('stock_checks',[]))!=CHECKS:raise ValueError('Unrecognised readiness policy')
    workers=policy.get('workers')
    if isinstance(workers,bool) or not isinstance(workers,int) or not 1<=workers<=4:raise ValueError('Audit planning supports 1–4 bounded workers')
    for k in ('unknown_is_pass','automatic_price_repairs','cross_exchange_splicing','legacy_security_splicing','strategy_or_profitability_checks'):
        if policy.get(k) is not False:raise ValueError('Unsupported readiness assumption: '+k)
    if policy.get('network_requests')!=0:raise ValueError('Audit must use frozen local inputs')

def collection_gate(progress):
    milestones=progress.get('milestones',[])
    if len(milestones)!=4 or {m.get('id') for m in milestones}!={1,2,3,4}:return 'WAITING_FOR_COLLECTION'
    if any(m.get('status')!='complete' for m in milestones):return 'WAITING_FOR_COLLECTION'
    if progress.get('remaining_collection_milestones')!=0 or progress.get('completed_collection_milestones')!=4:return 'WAITING_FOR_COLLECTION'
    return 'READY_TO_FREEZE_SNAPSHOT'

def build_plan(progress,stocks,policy):
    validate_policy(policy)
    if not stocks or len({s['series_id'] for s in stocks})!=len(stocks):raise ValueError('Empty or duplicate stock universe')
    if any(not s['series_id'].startswith('NSE:') or s.get('asset_class')!='equity' or not s.get('has_prices') for s in stocks):raise ValueError('Only populated ordinary NSE stock series are allowed')
    ordered=sorted(stocks,key=lambda s:s['series_id']);ph=digest(encoded(policy));pgh=digest(encoded(progress))
    jobs=[dict(series_id=s['series_id'],symbol=s['series_id'][4:],worker_shard=i%policy['workers'],working_start=policy.get('stock_start'),audit_state='NOT_RUN',checks={k:'NOT_RUN' for k in CHECKS},backtesting_admitted=False) for i,s in enumerate(ordered)]
    manifest=dict(schema='universe-readiness-work-plan-v1',kind='planning_only_not_a_readiness_audit',collection_gate=collection_gate(progress),next_phase='freeze_snapshot_after_collection_signoff',audit_implementation_state='CHECK_IMPLEMENTATION_AND_INTEGRATION_PENDING',snapshot_frozen=False,backtesting_admitted=False,stock_count=len(jobs),workers=policy['workers'],worker_loads=dict(Counter(j['worker_shard'] for j in jobs)),policy_hash=ph,collection_progress_hash=pgh,universe_hash=digest(encoded(ordered)),shared_checks={k:'NOT_RUN' for k in policy['shared_checks']},jobs=jobs)
    manifest['plan_id']=digest(encoded(manifest))
    return manifest

def queue_csv(plan):
    out=io.StringIO();fields=['symbol','series_id','working_start','worker_shard','audit_state','backtesting_admitted',*CHECKS];w=csv.DictWriter(out,fieldnames=fields);w.writeheader()
    for job in plan['jobs']:
        w.writerow({k:job[k] for k in fields if k not in CHECKS}|job['checks'])
    return out.getvalue().encode('utf-8-sig')
