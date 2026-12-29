"""Explicit available-data research. Does not alter strict admission decisions."""
from pathlib import Path
from types import SimpleNamespace
from decimal import Decimal as D, localcontext
from fractions import Fraction
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv, gzip, hashlib, json, multiprocessing, os, statistics, time
from .baseline_admission import MarketBar, FeatureBar
from .baseline_brackets_v2 import serial, BRANCHES, SPEC
from .execution_scenarios import SCENARIOS
from .execution_terms import context
from .universe_inputs import crossings, metrics

_SHARED = None

def encoded(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()

def digest(x):
    return hashlib.sha256(encoded(x)).hexdigest()

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
    return h.hexdigest()

def write_json(path, value):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_bytes(encoded(value));os.replace(tmp,path)

def write_gzip(path, value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_bytes(gzip.compress(encoded(value),mtime=0));os.replace(tmp,path)

def prepare_episode(episode):
    rows=episode['rows'];events=episode['events'];factors={}
    for e in events:
        if type(e['multiplier']) is not int or e['multiplier']<1:raise ValueError('Unsupported unit multiplier')
        factors[e['effective_on']]=factors.get(e['effective_on'],1)*e['multiplier']
    market=[];features=[];units=1;dates=[]
    for row in rows:
        session=row['session'];v=row['native_values'];op,hi,lo,cl,vol=(D(v[k]) for k in ('open','high','low','close','volume'))
        if not all(x.is_finite() for x in (op,hi,lo,cl,vol)) or not 0<lo<=min(op,cl)<=max(op,cl)<=hi or vol<=0 or vol!=int(vol):raise ValueError('Invalid episode input')
        units*=factors.get(session,1);dates.append(session)
        market.append(MarketBar(session,op,cl,int(vol),row['source_sha256']));features.append(FeatureBar(session,Fraction(cl)*units))
    if dates!=sorted(set(dates)) or len(dates)<52:raise ValueError('Invalid episode dates/length')
    if set(factors)-set(dates):raise ValueError('Event outside episode')
    bundle=SimpleNamespace(market=tuple(market),features=tuple(features),events=tuple(events),terms=(),decision_allowed=tuple(i>=51 for i in range(len(rows))),dataset_origin='EXPLORATORY_FROZEN_NATIVE_SOURCE_NOT_CERTIFIED')
    return bundle,crossings(bundle.features)

def audit_path(result):
    """Independent ledger arithmetic from fills, not reported P&L fields."""
    cash=D(SPEC['initial_cash']);peak=cash;mdd=D(0)
    by_date=defaultdict(list)
    for fill in result['fills']:by_date[fill['session']].append(fill)
    for mark in result['marks']:
        for f in by_date[mark['session']]:
            notional=D(f['price'])*f['quantity'];fee=D(f['costs']['total'])
            cash+=notional-fee if f['side']=='sell' else -notional-fee
        equity=cash+mark['units']*D(mark['raw_close'])
        if cash!=D(mark['cash']) or equity!=D(mark['equity']):raise ValueError('Independent daily cash/equity replay failed')
        if not D(0)<=D(mark['spendable'])<=cash:raise ValueError('Spendable cash failed')
        peak=max(peak,equity);mdd=max(mdd,(peak-equity)/peak)
    for t in result['trades']:
        gross=t['exit']['quantity']*D(t['exit']['price'])-D(t['entry_notional'])
        net=gross-D(t['entry']['costs']['total'])-D(t['exit']['costs']['total'])
        if gross!=D(t['gross_pnl']) or net!=D(t['net_pnl']):raise ValueError('Independent trade P&L replay failed')
        if t['entry']['signal_source_session']>=t['entry']['session']:raise ValueError('Noncausal entry signal')
    return dict(state='PASS',daily_marks=len(result['marks']),fills=len(result['fills']),trades=len(result['trades']),max_drawdown_pct=str(mdd*100))

def run_episode(symbol, episode):
    from .exploratory_kernel import simulate
    bundle,actions=prepare_episode(episode);out={};metric_rows=[];audits={};annual=[]
    with localcontext(context()):
        for scenario in SCENARIOS:
            for branch in BRANCHES:
                for low,overlays in episode.get('low_variants',{'NATIVE':{}}).items():
                    key=f'{scenario["id"]}_{branch}_{low}'
                    r=simulate(bundle,episode['rows'],scenario,branch,low,overlays,actions)
                    audits[key]=audit_path(r)
                    wrapped=dict(symbol=symbol,kind='exploratory_historical',window=episode['window'],results={key:serial(r)})
                    m=metrics(wrapped)[0];m['episode_id']=episode['episode_id'];m['exposure_observations']=sum(mark['units']>0 for mark in r['marks']);m['ambiguous_sessions']=len(r['ambiguous_sessions']);metric_rows.append(m)
                    years=defaultdict(list)
                    for t in r['trades']:years[t['exit']['session'][:4]].append(t)
                    for year,trades in years.items():
                        pnl=[t['net_pnl'] for t in trades]
                        annual.append(dict(symbol=symbol,episode_id=episode['episode_id'],path=key,year=year,trades=len(pnl),net_pnl=str(sum(pnl,D(0))),gains=str(sum((p for p in pnl if p>0),D(0))),losses=str(-sum((p for p in pnl if p<0),D(0)))))
                    # Retain every fill/trade/decision. Primary daily equity is also stored;
                    # other complete mark paths are digest-bound and reproducible from inputs.
                    r['daily_marks_sha256']=digest(serial(r['marks']))
                    if key!='CENTRAL_STOP_FIRST_NATIVE':r['marks']=[]
                    out[key]=serial(r)
    return dict(episode_id=episode['episode_id'],window=episode['window'],metrics=metric_rows,audits=audits,paths=out,annual=annual)

def init_worker(root):
    global _SHARED
    from .exploratory_data import load_shared
    _SHARED=load_shared(Path(root))

def stock_worker(root, out, symbol, manifest_hash):
    from .exploratory_data import build_symbol
    root=Path(root);out=Path(out);dest=out/'stocks'/f'{symbol}.json.gz';receipt=out/'receipts'/f'{symbol}.json'
    if receipt.exists():
        saved=json.loads(receipt.read_text())
        if saved['manifest_sha256']!=manifest_hash or sha(dest)!=saved['result_sha256']:raise ValueError('Cached result mismatch')
        return saved|{'cached':True}
    try:
        data=build_symbol(root,symbol,shared=_SHARED)
        write_gzip(out/'inputs'/f'{symbol}.json.gz',data)
        results=[run_episode(symbol,e) for e in data.get('episodes',[])]
        metadata={k:v for k,v in data.items() if k!='episodes'}
        value=dict(schema='EXPLORATORY_STOCK_RESULT_V1',symbol=symbol,manifest_sha256=manifest_hash,input_sha256=sha(out/'inputs'/f'{symbol}.json.gz'),metadata=metadata,episodes=results)
        write_gzip(dest,value)
        state='COMPLETE' if results else data.get('status','EXCLUDED')
        saved=dict(symbol=symbol,state=state,episodes=len(results),manifest_sha256=manifest_hash,result_sha256=sha(dest),cached=False)
    except Exception as exc:
        saved=dict(symbol=symbol,state='ERROR',episodes=0,manifest_sha256=manifest_hash,error=f'{type(exc).__name__}: {exc}',cached=False)
        write_gzip(dest,saved);saved['result_sha256']=sha(dest)
    write_json(receipt,saved);return saved

def csv_write(path, rows):
    if not rows:Path(path).write_text('');return
    columns=sorted(set().union(*(r.keys() for r in rows)))
    with Path(path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(rows)

def summarize(out, receipts):
    metrics_all=[];annual=[];stock_metrics=[];coverage=[]
    for receipt in sorted(receipts,key=lambda r:r['symbol']):
        if receipt['state']=='ERROR':coverage.append(dict(symbol=receipt['symbol'],state='ERROR',error=receipt['error']));continue
        result=json.loads(gzip.decompress((out/'stocks'/f'{receipt["symbol"]}.json.gz').read_bytes()));meta=result['metadata']
        coverage.append(dict(symbol=receipt['symbol'],state=receipt['state'],episodes=receipt['episodes'],source_rows=meta.get('source_rows'),retained_rows=meta.get('retained_rows'),excluded_rows=meta.get('excluded_rows'),flags=json.dumps(meta.get('flags',[])),barriers=json.dumps(meta.get('barriers',[]))))
        grouped=defaultdict(list)
        for episode in result['episodes']:
            metrics_all.extend(episode['metrics']);annual.extend(episode['annual'])
            for key,path in episode['paths'].items():grouped[key].append((episode,path))
        for key,values in grouped.items():
            pnls=[D(t['net_pnl']) for e,p in values for t in p['trades']];gains=sum((p for p in pnls if p>0),D(0));losses=-sum((p for p in pnls if p<0),D(0))
            ms=[next(m for m in e['metrics'] if m['path']==key) for e,p in values]
            stock_metrics.append(dict(symbol=receipt['symbol'],path=key,episodes=len(values),first=min(m['start'] for m in ms),last=max(m['end'] for m in ms),observations=sum(m['observations'] for m in ms),closed_trades=len(pnls),wins=sum(p>0 for p in pnls),gains=str(gains),losses=str(losses),closed_net_pnl=str(sum(pnls,D(0))),pooled_episode_profit_factor=str(gains/losses) if losses else 'INF' if gains else '',sum_independent_account_change=str(sum((D(m['account_change']) for m in ms),D(0))),independent_initial_cash=str(D(100000)*len(values)),worst_episode_drawdown_pct=str(max(D(m['max_drawdown_pct']) for m in ms)),model_costs=str(sum((D(m['model_costs']) for m in ms),D(0))),ending_open_episodes=sum(int(m['ending_units'])>0 for m in ms),opening_gap_rejections=sum(m['opening_gap_rejections'] for m in ms)))
    csv_write(out/'episode_metrics.csv',metrics_all);csv_write(out/'stock_metrics.csv',stock_metrics);csv_write(out/'annual_closed_trades.csv',annual);csv_write(out/'coverage.csv',coverage)
    paths={}
    for key in sorted({r['path'] for r in stock_metrics}):
        rows=[r for r in stock_metrics if r['path']==key];gains=sum((D(r['gains']) for r in rows),D(0));losses=sum((D(r['losses']) for r in rows),D(0));finite=[D(r['pooled_episode_profit_factor']) for r in rows if r['pooled_episode_profit_factor'] not in ('','INF')]
        paths[key]=dict(stocks=len(rows),independent_episodes=sum(r['episodes'] for r in rows),closed_trades=sum(r['closed_trades'] for r in rows),winning_trades=sum(r['wins'] for r in rows),pooled_trade_profit_factor=str(gains/losses) if losses else None,median_stock_finite_profit_factor=str(statistics.median(finite)) if finite else None,stocks_positive_closed_pnl=sum(D(r['closed_net_pnl'])>0 for r in rows),stocks_with_trades=sum(r['closed_trades']>0 for r in rows),pooled_closed_net_pnl_independent_accounts=str(gains-losses),model_costs=str(sum((D(r['model_costs']) for r in rows),D(0))),ending_open_episodes=sum(r['ending_open_episodes'] for r in rows))
    summary=dict(schema='EXPLORATORY_UNIVERSE_SUMMARY_V1',states=dict(Counter(r['state'] for r in receipts)),universe_labels=len(receipts),source_rows=sum(r.get('source_rows') or 0 for r in coverage),retained_rows=sum(r.get('retained_rows') or 0 for r in coverage),paths=paths,shared_capital_portfolio=False,statistical_edge_established=False,strict_historical_certification=False)
    write_json(out/'summary.json',summary);return summary

def run(root,out,workers=4,symbols=None):
    root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    stocklist=json.loads((root/'outputs/universe-readiness-20261215/snapshot/stocks.json').read_text())
    all_symbols=sorted(r['metadata']['symbol'] for r in stocklist);symbols=all_symbols if symbols is None else sorted(symbols)
    if set(symbols)-set(all_symbols):raise ValueError('Symbol outside frozen universe')
    config=root/'config/research/exploratory_baseline_v1.json'
    pins=[config,root/'outputs/universe-readiness-20261215/snapshot/market.sqlite3',root/'outputs/universe-readiness-20261215/snapshot/stocks.json',root/'outputs/bulk-evidence-20261215/actions/per_stock_v3.json']
    pins+=sorted((root/'src/backtests').glob('*.py'))
    for p in (root/'outputs/priority-window-qualification-20261221/events/canonical_unit_events.json',root/'data/reference/known_market_data_issues.json'):
        if p.exists():pins.append(p)
    manifest=dict(schema='EXPLORATORY_RUN_MANIFEST_V1',contract=json.loads(config.read_text()),baseline_spec=SPEC,symbols=symbols,pins={str(p.relative_to(root)):sha(p) for p in pins},workers=workers,created_local_date='2026-12-22',strict_admissions_modified=False)
    path=out/'manifest.json'
    if path.exists() and json.loads(path.read_text())!=manifest:raise ValueError('Frozen run manifest differs; choose new output folder')
    write_json(path,manifest);h=digest(manifest);start=time.monotonic();receipts=[]
    print(f'Frozen {len(symbols)} labels; manifest {h}; {workers} parallel workers',flush=True)
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork'),initializer=init_worker,initargs=(str(root),)) as pool:
        futures={pool.submit(stock_worker,str(root),str(out),symbol,h):symbol for symbol in symbols}
        for future in as_completed(futures):
            receipts.append(future.result())
            if len(receipts)%10==0 or len(receipts)==len(symbols):
                progress=dict(completed=len(receipts),total=len(symbols),states=dict(Counter(r['state'] for r in receipts)),elapsed_seconds=round(time.monotonic()-start,1));write_json(out/'progress.json',progress);print(json.dumps(progress),flush=True)
    # Refuse a completed research release if another process changed inputs or
    # implementation during execution. Keep shards for diagnosis, never silently
    # certify a mixed-code run.
    changed=[path for path,expected in manifest['pins'].items() if sha(root/path)!=expected]
    if changed:
        write_json(out/'invalidated_run.json',dict(reason='PIN_CHANGED_DURING_EXECUTION',paths=changed))
        raise ValueError('Pinned files changed during execution; new frozen run required')
    summary=summarize(out,receipts);print(json.dumps(summary),flush=True);return summary
