"""Explicit offline intraday route with pinned inputs and per-stock worker shards."""
import csv,gzip,hashlib,json,multiprocessing,fcntl
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from datetime import datetime,timezone
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
from .kite_quality import AnalyticalDataset,sha
from .intraday_engine import normalize,parse_session,basis_gate,crossover_actions,Book,FLAGS
from .backtest_service import atomic_json,gzip_write,digest,verify_pins,csv_write

ROOT=Path(__file__).resolve().parents[2]

def worker(args):
    symbol,entry,version,output,c,anchor,root=args;root=Path(root);out=Path(output)/'stocks'/symbol;out.mkdir(parents=True,exist_ok=True)
    reader=AnalyticalDataset(version,'5minute');assessment=reader.assessment(symbol);member=assessment['member'];raw_path=root/entry['path']
    if sha(raw_path)!=entry['sha256']:raise ValueError('Raw execution packet checksum mismatch '+symbol)
    packet=json.loads(gzip.decompress(raw_path.read_bytes()));native={r['session']:r for e in packet.get('episodes',[]) for r in e['rows']}
    discrepancies={f['session'] for f in assessment['known_collection_flags'] if f['code']=='DAILY_INTRADAY_RANGE_DIFFERENCE_REVIEW'}
    basis_path=Path(version)/'stocks'/symbol/'basis_differences.json'
    if sha(basis_path)!=assessment['artifact_sha256']['basis_differences.json']:raise ValueError('Basis diagnostic changed')
    discrepancies|={r['session'] for r in json.loads(basis_path.read_text())}
    tasks={str(t['id']):t['sha'] for t in assessment['source_tasks'] if t['interval']=='5minute'}
    flags=sorted(set(FLAGS+packet.get('flags',[])+assessment['global_flags']+[f['code'] for f in assessment['known_collection_flags']]))
    books=[Book(name,branch,c,anchor) for name in c['books'] for branch in c['branches']];states=Counter();valid_sessions=0;observed_sessions=0;last=None;first=None
    trades_path=out/'trades.jsonl.gz';sessions_path=out/'sessions.jsonl.gz'
    with gzip.open(trades_path,'wt',compresslevel=3) as trade_file,gzip.open(sessions_path,'wt',compresslevel=3) as session_file:
        def emit(trade):
            for leg in ['entry','exit']:trade[leg]['source_sha256']=tasks[str(trade[leg]['source_task_id'])]
            trade_file.write(json.dumps(trade,separators=(',',':'))+'\n')
        for day,group in groupby(reader.rows(symbol),lambda r:r['timestamp'][:10]):
            rows=list(group)
            if day<c['start'] or day>c['end']:continue
            observed_sessions+=1
            if member['Series']!='EQ':state='CURRENT_SERIES_'+member['Series']+'_INTRADAY_BLOCKED'
            elif c['eligibility_policy']=='STRICT_RECORDED':state='NO_DATED_HISTORICAL_ELIGIBILITY_EVIDENCE'
            else:
                try:bars=parse_session(rows)
                except (ValueError,KeyError) as exc:
                    state='SESSION_CONTRACT_FAILED';session_file.write(json.dumps(dict(session=day,state=state,error=str(exc)))+'\n');states[state]+=1;continue
                state=basis_gate(bars,native.get(day),day in discrepancies)
                if state.startswith('CONDITIONAL_'):
                    valid_sessions+=1;first=first or day;last=day;actions=crossover_actions(bars,c)
                    for book in books:book.run_day(bars,actions,emit)
            states[state]+=1
            session_file.write(json.dumps(dict(session=day,state=state,rows=len(rows),raw_nse_source_sha256=native.get(day,{}).get('source_sha256'),raw_nse_ohl={k:native[day]['native_values'][k] for k in ['open','high','low']} if day in native else None,conditional_price_basis=state.startswith('CONDITIONAL_')),separators=(',',':'))+'\n')
    results=[]
    for b in books:
        stat=b.stats();stat.update(symbol=symbol,status='UNRESOLVED_EXECUTION' if b.locked else 'COMPLETE_CONDITIONAL' if valid_sessions else 'NO_ADMITTED_SESSIONS',path=b.name+'_'+b.branch,observed_first=first,observed_last=last,observed_usable_sessions=observed_sessions,conditional_basis_sessions=valid_sessions,data_flags=flags,strict_historical_execution_certified=False)
        results.append(stat)
    summary=dict(symbol=symbol,status='COMPLETE_CONDITIONAL' if valid_sessions else 'NO_ADMITTED_SESSIONS',session_states=dict(states),source_usable_sessions=observed_sessions,conditional_basis_sessions=valid_sessions,results=results,assessment_path=str((Path(version)/reader.profile['symbols'][symbol]['assessment']).relative_to(root)),assessment_sha256=reader.profile['symbols'][symbol]['assessment_sha256'],flags=flags)
    atomic_json(out/'summary.json',summary)
    return dict(summary,artifact_pins={str(p.relative_to(Path(output))):sha(p) for p in [out/'summary.json',trades_path,sessions_path]})

class IntradayService:
    def __init__(self,root=None,run_root=None,dataset_profile=None,execution_profile=None):
        self.root=Path(root or ROOT).resolve();self.run_root=Path(run_root or self.root/'data/intraday_runs').resolve()
        if dataset_profile:
            path=Path(dataset_profile);path=path if path.is_absolute() else self.root/path
            if path.name!='5minute_profile.json':raise ValueError('Explicit five-minute analytical profile required')
            self.version=path.parent.resolve()
        else:
            sel=json.loads((self.root/'data/kite_datasets/latest.json').read_text());self.version=(self.root/sel['path']).resolve()
            if sha(self.version/'READY.json')!=sel['ready_sha256']:raise ValueError('Five-minute selection checksum mismatch')
        if not self.version.is_relative_to(self.root):raise ValueError('Analytical inputs outside project')
        self.reader=AnalyticalDataset(self.version,'5minute')
        if execution_profile:
            p=Path(execution_profile);self.raw_profile=p if p.is_absolute() else self.root/p
        else:
            sel=json.loads((self.root/'data/backtest_refresh/active.json').read_text());self.raw_profile=self.root/sel['profile_path']
            if sha(self.raw_profile)!=sel['sha256']:raise ValueError('Raw execution selector checksum mismatch')
        self.raw_profile=self.raw_profile.resolve()
        if not self.raw_profile.is_relative_to(self.root):raise ValueError('Execution inputs outside project')
        self.raw=json.loads(self.raw_profile.read_text())
        if self.raw.get('schema')!='VERSIONED_BACKTEST_DATASET_V1' or self.raw.get('price_basis')!='RAW_EXCHANGE_UNITS':raise ValueError('Raw NSE execution profile required')
        self.profile_sha=sha(self.version/'5minute_profile.json');self.raw_sha=sha(self.raw_profile)
        self.anchor=json.loads((self.root/'config/intraday_cost_anchor_v1.json').read_text())
    def validate(self,request):
        c=normalize(request);symbols=c['symbols'] or sorted(self.reader.profile['symbols'])
        if set(symbols)-set(self.reader.profile['symbols']) or set(symbols)-set(self.raw['symbols']):raise ValueError('Symbol unavailable in both sources')
        return dict(valid=True,spec=c,symbols=symbols,execution_mode='INDEPENDENT_STOCK_AND_DIRECTIONAL_ACCOUNTS',flags=FLAGS,shared_capital_supported=False)
    def catalog(self):return dict(schema='INTRADAY_CATALOG_V1',defaults=normalize({}),dataset=self.reader.profile['dataset_id'],raw_execution_profile=str(self.raw_profile),flags=FLAGS,live_orders=False)
    def manifest(self,v):
        if sha(self.version/'5minute_profile.json')!=self.profile_sha or sha(self.raw_profile)!=self.raw_sha:raise ValueError('Selected profile changed after construction')
        if self.raw!=json.loads(self.raw_profile.read_text()) or self.anchor!=json.loads((self.root/'config/intraday_cost_anchor_v1.json').read_text()) or self.reader.profile!=json.loads((self.version/'5minute_profile.json').read_text()):raise ValueError('Mutable service inputs changed; create a new explicit profile')
        paths=[self.version/'READY.json',self.version/'manifest.json',self.version/'5minute_profile.json',self.raw_profile,self.root/'config/intraday_policy_v1.json',self.root/'config/intraday_cost_anchor_v1.json',self.root/'scripts/backtest.py']
        # Include the transitive runtime dependency tree used by the delivery
        # service helpers too; fees/quality readers are not unpinned globals.
        from .backtest_service import code_pins
        pins=code_pins()
        for name in ['intraday_service.py','intraday_engine.py','intraday_costs.py','kite_quality.py','kite_collection.py']:paths.append(self.root/'src/backtests'/name)
        for symbol in v['symbols']:
            a=self.reader.assessment(symbol);e=self.reader.profile['symbols'][symbol];paths.extend([self.version/e['assessment'],self.version/e['usable'],self.root/self.raw['symbols'][symbol]['path'],self.version/'stocks'/symbol/'basis_differences.json'])
        for p in paths:
            if not p.resolve().is_relative_to(self.root):raise ValueError('Pinned input outside project')
            pins[str(p)]=sha(p)
        verify_pins(pins)
        return dict(schema='INTRADAY_RUN_MANIFEST_V1',spec=v['spec'],symbols=v['symbols'],pins=pins,dataset_id=self.reader.profile['dataset_id'],raw_profile_sha256=self.raw_sha,price_basis_state='RETROSPECTIVE_OHL_ANCHORED_CONDITIONAL_RESEARCH_NOT_CERTIFIED',optimisation=False)
    def _folder(self,run_id):
        import re
        if not re.fullmatch('[0-9a-f]{64}',run_id):raise ValueError('Invalid intraday run ID')
        return self.run_root/run_id
    def get_run(self,run_id):
        p=self._folder(run_id);r=json.loads((p/'record.json').read_text())
        if r['status'] in ('COMPLETE_CONDITIONAL','COMPLETE_WITH_UNRESOLVED','COMPLETE_NO_ADMITTED_SESSIONS'):
            if digest(json.loads((p/'manifest.json').read_text()))!=run_id:raise ValueError('Intraday run identity corrupted')
            for rel,h in json.loads((p/'artifacts.json').read_text()).items():
                f=(p/rel).resolve()
                if not f.is_relative_to(p) or sha(f)!=h:raise ValueError('Intraday result artifact corrupted')
        return r
    def list_runs(self):
        return [json.loads(p.read_text()) for p in sorted(self.run_root.glob('*/record.json'))]
    def stock_rows(self,run_id,**filters):
        self.get_run(run_id);rows=json.loads((self._folder(run_id)/'stock_results.json').read_text());path=filters.get('path');minimum=filters.get('min_trades',0);min_pf=filters.get('min_pf')
        if type(minimum) is not int or minimum<0:raise ValueError('Nonnegative trade count required')
        if min_pf is not None and (not D(str(min_pf)).is_finite() or D(str(min_pf))<0):raise ValueError('Nonnegative finite PF threshold required')
        rows=[r for r in rows if (path is None or r['path']==path) and r['closed_trades']>=minimum]
        if min_pf is not None:rows=[r for r in rows if not r['unresolved_claim'] and r['pf_state'] in ('FINITE','NO_LOSSES') and D(r['individual_stock_profit_factor'])>=D(str(min_pf))]
        order=filters.get('sort_by','symbol')
        if order not in ('symbol','individual_stock_profit_factor','closed_trades','closed_net_pnl'):raise ValueError('Unsupported ordering')
        valid=[r for r in rows if order=='symbol' or r.get(order) not in (None,'') and not r['unresolved_claim']];other=[r for r in rows if r not in valid]
        return sorted(valid,key=lambda r:r['symbol'] if order=='symbol' else D(str(r[order])),reverse=filters.get('descending',False))+other
    def execute(self,request,workers=4):
        if type(workers) is not int or not 1<=workers<=4:raise ValueError('One to four independent workers required')
        v=self.validate(request);manifest=self.manifest(v);run_id=digest(manifest);out=self._folder(run_id);out.mkdir(parents=True,exist_ok=True)
        with (out/'run.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            if (out/'record.json').exists():
                previous=json.loads((out/'record.json').read_text())
                if previous['status'].startswith('COMPLETE'):return self.get_run(run_id)|dict(cached=True)
            record=dict(run_id=run_id,status='RUNNING',spec=v['spec'],symbols=len(v['symbols']),completed_symbols=0,workers=workers,created_at_utc=datetime.now(timezone.utc).isoformat(),cached=False,flags=FLAGS)
            atomic_json(out/'manifest.json',manifest);atomic_json(out/'record.json',record);results=[];pins={};errors=[]
            try:
                with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as pool:
                    futures={pool.submit(worker,(s,self.raw['symbols'][s],str(self.version),str(out),v['spec'],self.anchor,str(self.root))):s for s in v['symbols']}
                    for f in as_completed(futures):
                        symbol=futures[f]
                        try:r=f.result();pins.update(r.pop('artifact_pins'));results.extend(r['results'])
                        except Exception as exc:errors.append(dict(symbol=symbol,error=f'{type(exc).__name__}: {exc}'))
                        record['completed_symbols']+=1;record['errors']=errors;atomic_json(out/'record.json',record)
                verify_pins(manifest['pins']);results.sort(key=lambda r:(r['symbol'],r['path']));atomic_json(out/'stock_results.json',results);csv_write(out/'stock_results.csv',results)
                for p in [out/'stock_results.json',out/'stock_results.csv']:pins[p.name]=sha(p)
                atomic_json(out/'artifacts.json',pins)
                record.update(status='FAILED_PARTIAL' if errors else 'COMPLETE_WITH_UNRESOLVED' if any(r['unresolved_claim'] for r in results) else 'COMPLETE_CONDITIONAL' if any(r['conditional_basis_sessions'] for r in results) else 'COMPLETE_NO_ADMITTED_SESSIONS',result_rows=len(results),errors=errors,finished_at_utc=datetime.now(timezone.utc).isoformat(),states=dict(Counter(r['status'] for r in results)))
                atomic_json(out/'record.json',record);return record
            except Exception as exc:
                record.update(status='FAILED',error=str(exc));atomic_json(out/'record.json',record);raise
