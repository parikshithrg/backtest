#!/usr/bin/env python3
"""Independent source, signal-clock, selection and ledger audit; no engine imports."""
from collections import Counter,defaultdict,deque
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from decimal import Decimal as D,localcontext,ROUND_CEILING
from fractions import Fraction
from pathlib import Path
import argparse,gzip,hashlib,json,multiprocessing,time
ROOT=Path(__file__).resolve().parents[1];_C=None
ARMS=['BASELINE','MARKET','SECTOR','BOTH'];PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
def read(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def stats(ts):
    with localcontext() as c:
        c.prec=60;pnls=[D(t['net_pnl']) for t in ts];g=sum((p for p in pnls if p>0),D(0));l=-sum((p for p in pnls if p<0),D(0))
        return dict(closed_trades=len(ts),gains=str(g),losses=str(l),closed_net_pnl=str(sum(pnls,D(0))),individual_stock_profit_factor=str(g/l) if l else 'INF' if g else '')
def same_stats(row,ts,prefix=''):
    for k,v in stats(ts).items():assert row[prefix+k]==v,(k,row.get(prefix+k),v)
def permits(arm,g):
    return g['market_state']!='UNKNOWN' and g['sector']['state']!='UNKNOWN' and (arm in ('BASELINE','SECTOR') or g['market_state']=='BULLISH') and (arm in ('BASELINE','MARKET') or g['sector']['state']=='LEADING')
def claims(eps,packet,path,through):
    result=[]
    for i,e in enumerate(eps):
        r=e['paths'].get(path)
        if not r or not r['ending_position']:continue
        last=e['window'][1];possible=[eps[i+1]['window'][0]] if i+1<len(eps) else []
        possible.extend(b.get('effective_observed_session',b['session']) for b in packet.get('barriers',[]) if b.get('effective_observed_session',b['session'])>last)
        possible=[d for d in possible if last<d<=through]
        if possible:result.append((e['episode_id'],min(possible)))
    return result
def init(out,profile):
    global _C
    out=Path(out);_C=dict(out=out,ctx=read(out/'context.json.gz'),profile=profile,manifest=read(out/'manifest.json'))
def worker(symbol):
    out=_C['out'];ctx=_C['ctx'];policy=ctx['policy'];profile=_C['profile'];entry=profile['symbols'][symbol];packet=read(ROOT/entry['path']);assert sha(ROOT/entry['path'])==entry['sha256'];features=read(out/'features'/f'{symbol}.json.gz')['returns'];result=read(out/'stocks'/f'{symbol}.json.gz');dates=sorted(ctx['market']);positions={d:i for i,d in enumerate(dates)}
    expected_features={};crosses={};industry=ctx['industries'].get(symbol)
    with localcontext() as c:
        c.prec=48
        for ep in packet.get('episodes',[]):
            rows=ep['rows'];byday={r['session']:r for r in rows};window=deque();previous=None
            for i,r in enumerate(rows):
                day=r['session'];j=positions.get(day,-1)
                if j>=20 and dates[j-20] in byday:
                    earlier=dates[j-20];v=str(D(r['research_price']['close'])/D(byday[earlier]['research_price']['close'])-1);expected_features[day]=dict(value=v,start=earlier,episode_id=ep['episode_id'])
                window.append(Fraction(D(r['research_price']['close'])))
                if len(window)>50:window.popleft()
                if len(window)==50:
                    vals=list(window);diff=sum(vals[-20:])/20-sum(vals)/50
                    if previous is not None and previous<=0<diff and i+1<len(rows):crosses[(ep['episode_id'],rows[i+1]['session'])]=day
                    previous=diff
        assert expected_features==features,symbol
        observed={(g['episode_id'],g['session']):g for g in result['gate_crosses']};assert set(observed)==set(crosses)
        for key,source in crosses.items():
            g=observed[key];assert g['source_session']==source<g['session'];assert g['market_state']==ctx['market'].get(source,{'state':'UNKNOWN'})['state']
            sector=ctx['sectors'].get(industry,{}).get(source,{'total':'0','count':0});own=features.get(source);n=sector['count']-(own is not None);mapped=ctx['industry_counts'].get(industry,1)-1;needed=max(3,int((D(max(0,mapped))*D('.25')).to_integral_value(rounding=ROUND_CEILING)));bm=ctx['benchmark_returns'].get(source)
            sg=g['sector'];assert sg['peers']==n and sg['required_peers']==needed
            if n<needed or bm is None:assert sg['state']=='UNKNOWN'
            else:
                avg=(D(sector['total'])-(D(own['value']) if own else 0))/n
                assert D(sg['return_mean'])==avg;assert sg['state']==('LEADING' if avg>0 and avg>D(bm) else 'NOT_LEADING')
    entries=closed=marks=0
    with localcontext() as c:
        c.prec=60
        for arm,books in result['arms'].items():
            shadow=[t for ep in books['shadow'] for t in ep['paths'].get(PRIMARY,{}).get('trades',[])];selected=[t for ep in books['selected'] for t in ep['paths'].get(PRIMARY,{}).get('trades',[])];selection={str(r['year']):r for r in books['selection']};pastclaims=claims(books['shadow'],packet,PRIMARY,policy['config']['end'])
            for year,row in selection.items():
                cutoff=year+'-01-01';training=[t for t in shadow if t['entry']['session']<cutoff and t['exit']['session']<cutoff];same_stats(row,training,'training_');s=stats(training);known=sum(d<cutoff for ep,d in pastclaims);pf=s['individual_stock_profit_factor'];expected=not known and s['closed_trades']>=20 and bool(pf) and (pf=='INF' or D(pf)>1)
                assert row['selected']==expected and row['known_prior_unresolved']==known
                assert row['training_last_exit']==max((t['exit']['session'] for t in training),default=None)
            for kind in ('shadow','selected'):
                eps=books[kind];paths=sorted({p for ep in eps for p in ep['paths']}) or [PRIMARY]
                for path in paths:
                    ts=[t for ep in eps for t in ep['paths'].get(path,{}).get('trades',[])];row=next(r for r in result['stock_rows'] if r['arm']==arm and r['book']==kind.upper() and r['path']==path);same_stats(row,ts);locks=claims(eps,packet,path,policy['config']['end']);assert row['unresolved_boundary_claims']==len(locks);assert row['pf_screen_eligible']==(bool(eps) and not locks)
                for ep in eps:
                    for path,r in ep['paths'].items():
                        cash=D('100000');byday=defaultdict(list)
                        for f in r['fills']:
                            byday[f['session']].append(f)
                            if f['side']=='buy':
                                entries+=1;g=observed[(ep['episode_id'],f['session'])];assert permits(arm,g);assert f['signal_source_session']==g['source_session']
                                if kind=='selected':assert f['session'][:4] in selection and selection[f['session'][:4]]['selected']
                        for m in r['marks']:
                            for f in byday[m['session']]:cash+=(f['quantity']*D(f['price'])-D(f['costs']['total'])) if f['side']=='sell' else -(f['quantity']*D(f['price'])+D(f['costs']['total']))
                            assert D(m['cash'])==cash and D(m['equity'])==cash+m['units']*D(m['raw_close']);assert 0<=D(m['spendable'])<=cash;marks+=1
                        for t in r['trades']:
                            assert D(t['gross_pnl'])==t['exit']['quantity']*D(t['exit']['price'])-D(t['entry_notional']);assert D(t['net_pnl'])==D(t['gross_pnl'])-D(t['entry']['costs']['total'])-D(t['exit']['costs']['total']);closed+=1
            for row in [r for r in result['selection_rows'] if r['arm']==arm]:
                y=str(row['year']);same_stats(row,[t for t in selected if t['exit']['session'][:4]==y],'actual_policy_');same_stats(row,[t for t in shadow if t['entry']['session'][:4]==t['exit']['session'][:4]==y],'shadow_same_year_entry_exit_')
    return dict(symbol=symbol,status='PASS',features=len(features),raw_buy_crosses=len(crosses),entry_gates_checked=entries,closed_trade_pnls_checked=closed,primary_daily_marks_checked=marks)

def main(out,workers):
    out=Path(out);manifest=read(out/'manifest.json');derived=read(out/'derived_manifest.json');profile=read(ROOT/manifest['profile']);ctx=read(out/'context.json.gz')
    for p,h in manifest['pins'].items():assert sha(Path(p))==h,p
    assert derived['context_sha256']==sha(out/'context.json.gz');assert derived['source_manifest_sha256']==read(out/'execution_summary.json')['manifest_sha256']
    aggregate=defaultdict(dict)
    with localcontext() as c:
        c.prec=48
        for s in manifest['symbols']:
            path=out/'features'/f'{s}.json.gz';assert sha(path)==derived['features'][s];industry=ctx['industries'].get(s)
            if not industry:continue
            for day,r in read(path)['returns'].items():
                old=aggregate[industry].setdefault(day,dict(total='0',count=0));old['total']=str(D(old['total'])+D(r['value']));old['count']+=1
    assert dict(aggregate)==ctx['sectors']
    bmprofile=read(ROOT/profile['benchmark_profile']);candidate=read(ROOT/bmprofile['candidate_path']);rows=candidate['rows'];window=deque();total=Fraction();bm_dates=[];bm_closes={}
    for r in rows:
        day=r['session'];bm_dates.append(day);value=Fraction(D(r['close']));window.append(value);total+=value;bm_closes[day]=D(r['close'])
        if len(window)>200:total-=window.popleft()
        expected='UNKNOWN' if len(window)<200 else 'BULLISH' if value>total/200 else 'NOT_BULLISH'
        if day in bmprofile.get('blocked_regime_dates',[]):expected='UNKNOWN'
        assert ctx['market'][day]['state']==expected
    with localcontext() as c:
        c.prec=48
        for i,day in enumerate(bm_dates):
            if i>=20:assert D(ctx['benchmark_returns'][day])==bm_closes[day]/bm_closes[bm_dates[i-20]]-1
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork'),initializer=init,initargs=(str(out),profile)) as pool:reports=list(pool.map(worker,manifest['symbols']))
    report=dict(status='PASS',stocks=len(reports),aggregate_peer_panel_verified=True,independent_benchmark_states_verified=len(bm_dates),every_feature_endpoint_checked=True,every_signal_source_precedes_entry=True,every_selection_uses_prior_closed_trades=True,every_accepted_entry_gate_checked=True,not_second_resimulation_of_all_rejected_fills=True,counts={k:sum(r[k] for r in reports) for k in ['features','raw_buy_crosses','entry_gates_checked','closed_trade_pnls_checked','primary_daily_marks_checked']},stocks_audit=reports)
    (out/'independent_verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='stocks_audit'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'outputs/four-arm-trend-20261228'));p.add_argument('--workers',type=int,default=4);a=p.parse_args();main(a.out,a.workers)
