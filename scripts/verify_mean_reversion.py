#!/usr/bin/env python3
"""Independent RSI clocks, earlier selection and ledger audit; no engine imports."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D,localcontext
from pathlib import Path
import argparse,gzip,hashlib,json,multiprocessing
ROOT=Path(__file__).resolve().parents[1];_C=None;PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
def read(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def stats(ts):
    with localcontext() as c:
        c.prec=60;pnls=[D(t['net_pnl']) for t in ts];g=sum((p for p in pnls if p>0),D(0));l=-sum((p for p in pnls if p<0),D(0));risks=[D(t['net_pnl'])/(t['entry']['quantity']*(D(t['entry']['price'])-D(t['entry']['stop']))) for t in ts]
        return dict(closed_trades=len(ts),gains=str(g),losses=str(l),closed_net_pnl=str(sum(pnls,D(0))),individual_stock_profit_factor=str(g/l) if l else 'INF' if g else '',net_expectancy_R=str(sum(risks,D(0))/len(risks)) if risks else '')
def check_stats(row,ts,prefix='',risk=True):
    for k,v in stats(ts).items():
        if k=='net_expectancy_R' and not risk:continue
        assert row[prefix+k]==v,(k,row.get(prefix+k),v)
def claims(eps,packet,path,through):
    output=[]
    for i,ep in enumerate(eps):
        r=ep['paths'].get(path)
        if not r or not r['ending_position']:continue
        end=ep['window'][1];possible=[eps[i+1]['window'][0]] if i+1<len(eps) else []
        possible.extend(b.get('effective_observed_session',b['session']) for b in packet.get('barriers',[]) if b.get('effective_observed_session',b['session'])>end)
        possible=[d for d in possible if end<d<=through]
        if possible:output.append((ep['episode_id'],min(possible)))
    return output
def independent_signals(ep):
    """Prefix-sum means and a separately implemented Wilder recursion."""
    rows=ep['rows'];prices=[D(r['research_price']['close']) for r in rows];out={};actions={}
    with localcontext() as c:
        c.prec=60;prefix=[D(0)];rsis=[None]*len(prices);gain=loss=None
        for i,x in enumerate(prices):
            prefix.append(prefix[-1]+x)
            if i<2:continue
            if i==2:
                d1=prices[1]-prices[0];d2=prices[2]-prices[1];gain=(max(d1,D(0))+max(d2,D(0)))/2;loss=(max(-d1,D(0))+max(-d2,D(0)))/2
            else:
                delta=x-prices[i-1];gain=(gain+max(delta,D(0)))/2;loss=(loss+max(-delta,D(0)))/2
            rsis[i]=D(50) if gain==loss==0 else D(100) if loss==0 else D(100)*gain/(gain+loss)
            if i<200 or i+1==len(prices):continue
            avg5=(prefix[i+1]-prefix[i-4])/5;avg200=(prefix[i+1]-prefix[i-199])/200
            buy=rsis[i-1]>=10 and rsis[i]<10 and x>avg200;exit=x>avg5;action='EXIT' if exit else 'BUY' if buy else None
            if action:
                day=rows[i+1]['session'];actions[day]=action;out[day]=dict(source_session=rows[i]['session'],order_session=day,action=action,signal_close=str(x),rsi=str(rsis[i]),previous_rsi=str(rsis[i-1]),sma200=str(avg200),sma5=str(avg5),completed_closes=i+1,buy_condition=buy,exit_condition=exit)
    return out,actions
def init(out,profile):
    global _C
    out=Path(out);_C=dict(out=out,profile=profile,manifest=read(out/'manifest.json'))
def worker(symbol):
    out=_C['out'];m=_C['manifest'];entry=_C['profile']['symbols'][symbol];path=ROOT/entry['path'];assert sha(path)==entry['sha256'];packet=read(path);r=read(out/'stocks'/f'{symbol}.json.gz');sources={};acts={};observations=0
    for ep in packet.get('episodes',[]):
        signals,actions=independent_signals(ep);sources.update({(ep['episode_id'],d):v for d,v in signals.items()});acts[ep['episode_id']]=actions;observations+=len(ep['rows'])
    saved={(s['episode_id'],s['order_session']):{k:v for k,v in s.items() if k!='episode_id'} for s in r['signals']}
    def numeric_records(records):
        return {key:{k:D(v) if k in ('signal_close','rsi','previous_rsi','sma200','sma5') else v for k,v in value.items()} for key,value in records.items()}
    assert numeric_records(saved)==numeric_records(sources),symbol
    shadow=[t for ep in r['shadow'] for t in ep['paths'].get(PRIMARY,{}).get('trades',[])];selected=[t for ep in r['selected'] for t in ep['paths'].get(PRIMARY,{}).get('trades',[])];selection={str(s['year']):s for s in r['selection_rows']};boundary=claims(r['shadow'],packet,PRIMARY,m['policy']['config']['end'])
    for year,row in selection.items():
        cutoff=year+'-01-01';training=[t for t in shadow if t['entry']['session']<cutoff and t['exit']['session']<cutoff];check_stats(row,training,'training_',risk=False);s=stats(training);known=sum(d<cutoff for ep,d in boundary);pf=s['individual_stock_profit_factor'];expected=not known and s['closed_trades']>=20 and bool(pf) and (pf=='INF' or D(pf)>1)
        assert row['selected']==expected and row['known_prior_unresolved']==known;assert row['training_last_exit']==max((t['exit']['session'] for t in training),default=None)
        check_stats(row,[t for t in selected if t['exit']['session'][:4]==year],'actual_policy_')
        check_stats(row,[t for t in shadow if t['entry']['session'][:4]==t['exit']['session'][:4]==year],'shadow_same_year_entry_exit_',risk=False)
    entries=closed=marks=mean_exits=0
    with localcontext() as c:
        c.prec=60
        for kind in ['shadow','selected']:
            eps=r[kind]
            for path in sorted({p for ep in eps for p in ep['paths']}) or [PRIMARY]:
                ts=[t for ep in eps for t in ep['paths'].get(path,{}).get('trades',[])];row=next(row for row in r['stock_rows'] if row['book']==kind.upper() and row['path']==path);check_stats(row,ts);locks=claims(eps,packet,path,m['policy']['config']['end']);assert row['unresolved_boundary_claims']==len(locks);assert row['pf_screen_eligible']==(bool(eps) and not locks)
            for ep in eps:
                for path,b in ep['paths'].items():
                    cash=D(100000);byday=defaultdict(list)
                    for f in b['fills']:
                        byday[f['session']].append(f);assert f['signal_strategy']=='RSI2_PULLBACK'
                        if f['side']=='buy':
                            s=sources[ep['episode_id'],f['session']];assert s['action']=='BUY' and s['source_session']==f['signal_source_session']<f['session'];assert D(s['rsi'])<10 and D(s['previous_rsi'])>=10 and D(s['signal_close'])>D(s['sma200']);entries+=1
                            if kind=='selected':assert f['session'][:4] in selection and selection[f['session'][:4]]['selected']
                    for mark in b['marks']:
                        for f in byday[mark['session']]:cash+=(f['quantity']*D(f['price'])-D(f['costs']['total'])) if f['side']=='sell' else -(f['quantity']*D(f['price'])+D(f['costs']['total']))
                        assert D(mark['cash'])==cash and D(mark['equity'])==cash+mark['units']*D(mark['raw_close']);assert 0<=D(mark['spendable'])<=cash;marks+=1
                    for t in b['trades']:
                        assert D(t['gross_pnl'])==t['exit']['quantity']*D(t['exit']['price'])-D(t['entry_notional']);assert D(t['net_pnl'])==D(t['gross_pnl'])-D(t['entry']['costs']['total'])-D(t['exit']['costs']['total']);closed+=1
                        if t['exit']['reason']=='MEAN_REVERSION_STICKY_EXIT':
                            assert t['exit']['execution_adapter_reason']=='SMA_sticky_exit';assert any(t['entry']['session']<day<=t['exit']['session'] and action=='EXIT' for day,action in acts[ep['episode_id']].items());mean_exits+=1
    return dict(symbol=symbol,status='PASS',source_observations=observations,signal_records=len(saved),buy_signals=sum(v['action']=='BUY' for v in saved.values()),accepted_entries_checked=entries,closed_trade_pnls_checked=closed,primary_marks_checked=marks,mean_reversion_exits_checked=mean_exits)
def main(out,workers):
    out=Path(out);m=read(out/'manifest.json');profile=read(ROOT/m['profile'])
    for p,h in m['pins'].items():assert sha(Path(p))==h,p
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork'),initializer=init,initargs=(str(out),profile)) as pool:reports=list(pool.map(worker,m['symbols']))
    report=dict(status='PASS',stocks=len(reports),all_source_indicators_and_signal_clocks_verified=True,all_annual_selections_earlier_only=True,all_accepted_entry_permissions_checked=True,all_stock_metrics_reconciled=True,not_second_resimulation_of_every_rejected_fill=True,counts={k:sum(r[k] for r in reports) for k in ['source_observations','signal_records','buy_signals','accepted_entries_checked','closed_trade_pnls_checked','primary_marks_checked','mean_reversion_exits_checked']},stock_audits=reports)
    (out/'independent_verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='stock_audits'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'outputs/mean-reversion-20261228'));p.add_argument('--workers',type=int,choices=range(1,5),default=4);a=p.parse_args();main(a.out,a.workers)
