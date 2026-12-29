"""Reusable NSE daily data CLI. No broker login, website or strategy modifications."""
import argparse
from dataclasses import asdict
from datetime import date,datetime,timedelta
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import DatasetStore, immutable_write
from backtests.data_pipeline import DataPipeline,PullRequest,inspect_dataset,compare_datasets
from backtests.market_provider import NSEProvider,PublicHTTP
from backtests.local_market_provider import LocalCSVProvider
from backtests.study_inputs import StudySpec,StudyRegistry,prepare_study


def packet(store,dataset_id,spec_path,output=None):
    spec=StudySpec(**json.loads(spec_path.read_text()));prepared=prepare_study(store,dataset_id,spec)
    result=dict(preparation_id=prepared.preparation_id,dataset_id=prepared.dataset_id,runner_id=prepared.runner_id,
        instrument=dict(prepared.instrument),price_basis=prepared.price_basis,data_origin=prepared.data_origin,
        spec=asdict(spec),records=[dict(r) for r in prepared.records])
    if output:
        immutable_write(output,(json.dumps(result,default=str,sort_keys=True,indent=2)+'\n').encode())
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--store',type=Path,default=ROOT/'data/market_store')
    sub=parser.add_subparsers(dest='command',required=True)
    pull=sub.add_parser('pull');pull.add_argument('symbol');pull.add_argument('--start',type=date.fromisoformat)
    pull.add_argument('--end',type=date.fromisoformat)
    pull.add_argument('--completed-through',type=date.fromisoformat)
    pull.add_argument('--refresh',action='store_true')
    imp=sub.add_parser('import',help='Import a declared raw daily CSV without network access')
    imp.add_argument('symbol');imp.add_argument('--master-csv',type=Path,required=True)
    imp.add_argument('--prices',type=Path,required=True)
    imp.add_argument('--calendar-json',type=Path);imp.add_argument('--actions-json',type=Path)
    imp.add_argument('--start',type=date.fromisoformat);imp.add_argument('--end',type=date.fromisoformat)
    imp.add_argument('--completed-through',type=date.fromisoformat);imp.set_defaults(refresh=False)
    for command in (pull,imp):
        command.add_argument('--study-spec',type=Path)
        command.add_argument('--output',type=Path,help='Immutable study packet export; requires --study-spec')
    inspect=sub.add_parser('inspect');inspect.add_argument('dataset_id')
    diff=sub.add_parser('diff');diff.add_argument('before');diff.add_argument('after')
    prep=sub.add_parser('prepare');prep.add_argument('dataset_id');prep.add_argument('--spec',type=Path,required=True)
    prep.add_argument('--output',type=Path)
    probe=sub.add_parser('probe');probe.add_argument('dataset_id');probe.add_argument('--min-bars',type=int,default=1)
    args=parser.parse_args();store=DatasetStore(args.store)
    try:
        if args.command in ('pull','import'):
            if args.output and not args.study_spec:raise ValueError('--output requires --study-spec')
            # Conservative default: exclude today's possibly unfinished session.
            cutoff=args.completed_through or datetime.now(ZoneInfo('Asia/Kolkata')).date()-timedelta(days=1)
            end=args.end or cutoff
            issues=json.loads((ROOT/'data/reference/known_market_data_issues.json').read_text())['issues']
            provider=NSEProvider(PublicHTTP(store),store) if args.command=='pull' else LocalCSVProvider(
                store,args.master_csv,args.prices,args.calendar_json,args.actions_json)
            pipeline=DataPipeline(store,provider,issues,
                                  progress=lambda event:print(json.dumps(event),flush=True))
            dataset_id=pipeline.pull(PullRequest(args.symbol,end,cutoff,args.start,args.refresh))
            result=inspect_dataset(store,dataset_id)
            if args.study_spec:
                prepared=packet(store,dataset_id,args.study_spec,args.output)
                result['study_handoff']={k:v for k,v in prepared.items() if k!='records'}
                result['study_handoff']['rows']=len(prepared['records'])
                result['study_handoff']['output']=str(args.output) if args.output else None
        elif args.command=='inspect':result=inspect_dataset(store,args.dataset_id)
        elif args.command=='diff':result=compare_datasets(store,args.before,args.after)
        elif args.command=='prepare':
            result=packet(store,args.dataset_id,args.spec,args.output)
        else:
            registry=StudyRegistry()
            registry.register(StudySpec('data-probe',args.min_bars),lambda prepared:dict(
                rows=len(prepared.records),first_session=prepared.records[0]['session'],
                last_session=prepared.records[-1]['session'],kind='data_handoff_check_not_a_strategy'),version='1')
            result=registry.run(store,args.dataset_id,'data-probe')
        print(json.dumps(result,default=str,indent=2),flush=True)
        if args.command in ('pull','import') and result['validation']['errors']:return 2
        return 0
    except (ValueError,KeyError,TypeError,OSError) as error:
        print(json.dumps(dict(status='FAILED',error_type=type(error).__name__,error=str(error),
                              **({'dataset_id':dataset_id} if 'dataset_id' in locals() else {}))),file=sys.stderr)
        return 2


if __name__=='__main__':raise SystemExit(main())
