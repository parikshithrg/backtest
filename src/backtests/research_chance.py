"""Conditional year-block null comparisons; never reselect on later outcomes."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import csv,gzip,hashlib,json,os,time

PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
REPLICATIONS=199999

def adjust(ps):
    """Holm FWER under arbitrary dependence; BH only exploratory under dependence."""
    m=len(ps);order=sorted(range(m),key=lambda i:(ps[i],i));holm=[1.]*m;bh=[1.]*m;v=0.
    for rank,i in enumerate(order):
        v=max(v,(m-rank)*ps[i]);holm[i]=min(1.,v)
    v=1.
    for rank in range(m-1,-1,-1):
        i=order[rank];v=min(v,ps[i]*m/(rank+1));bh[i]=min(1.,v)
    return holm,bh

def year_blocks(trades,start,end):
    import numpy as np
    years=list(range(start,end+1));totals=np.zeros(len(years));counts=np.zeros(len(years),dtype=int)
    for t in trades:
        y=int(t['exit']['session'][:4])
        if y not in years:continue
        e=t['entry'];risk=int(e['quantity'])*(float(e['price'])-float(e['stop']))
        if risk<=0:raise ValueError('Positive initial stop risk required')
        totals[y-start]+=float(t['net_pnl'])/risk;counts[y-start]+=1
    return totals,counts

def null_p(totals,weights):
    import numpy as np
    # Resample complete observed year blocks under a zero-mean annual net-R null.
    # Zero-trade years stay zero. Centring is across all observed years.
    obs=float(totals.sum());centered=totals-totals.mean()
    sims=weights@centered
    return (1+int(np.count_nonzero(sims>=obs-1e-12)))/(len(weights)+1)

def worker(args):
    import numpy as np
    root,symbol=args;root=Path(root);result=[]
    for family in ['four-arm-trend','mean-reversion']:
        d=json.loads(gzip.decompress((root/'outputs'/f'{family}-20261228'/'stocks'/f'{symbol}.json.gz').read_bytes()))
        arms=d.get('arms',{'RSI2':{'shadow':d.get('shadow',[]),'selected':d.get('selected',[])}})
        for arm,books in arms.items():
            for book in ['shadow','selected']:
                eps=books[book];trades=[t for ep in eps for t in ep['paths'].get(PRIMARY,{}).get('trades',[])];rows=[r for r in d['stock_rows'] if r['book']==book.upper() and r['path']==PRIMARY and r.get('arm',arm)==arm]
                if len(rows)!=1:raise ValueError('Ambiguous stock row')
                row=rows[0];dates=[ep['window'][0] for ep in eps];start=max(2016 if book=='selected' else 2000,int(min(dates)[:4])) if dates else 2026
                totals,counts=year_blocks(trades,start,2026);seed=int.from_bytes(hashlib.sha256(f'YEAR_NULL_V1|{family}|{symbol}|{arm}|{book}'.encode()).digest()[:8],'big')
                # Resampling multinomial block counts is algebraically identical to sampled block sums.
                rng=np.random.default_rng(seed);weights=rng.multinomial(len(totals),np.repeat(1/len(totals),len(totals)),size=REPLICATIONS).astype('int16')
                p=null_p(totals,weights) if trades and len(totals)>=5 else 1.
                eligible=bool(row.get('pf_screen_eligible')) and len(trades)>=20 and len(totals)>=5
                result.append(dict(symbol=symbol,strategy=arm,book=book.upper(),family=family,closed_trades=len(trades),PF=row['individual_stock_profit_factor'],closed_net_pnl=row['closed_net_pnl'],mean_net_R=float(totals.sum()/len(trades)) if trades else None,years=len(totals),years_with_trades=int((counts>0).sum()),raw_p=p,test_state='CONDITIONAL_DIAGNOSTIC' if trades and len(totals)>=5 else 'UNTESTED_IN_FAMILY_DENOMINATOR',candidate_eligible=eligible,unresolved_claims=row.get('unresolved_boundary_claims',0),data_flags=row.get('data_flags',d['flags']),year_net_R=totals.tolist(),year_trade_counts=counts.tolist(),observed_start_year=start,bootstrap_seed=seed))
    return result

def run(root,out,workers=2):
    root=Path(root).resolve();out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
    sources=sorted((root/'outputs/mean-reversion-20261228/stocks').glob('*.json.gz'));symbols=[p.name[:-8] for p in sources]
    pins={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources+sorted((root/'outputs/four-arm-trend-20261228/stocks').glob('*.json.gz'))}
    manifest=dict(schema='CONDITIONAL_YEAR_BLOCK_NULL_V1',replications=REPLICATIONS,null='CENTER_COMPLETE_CALENDAR_YEAR_NET_R_TOTALS_THEN_RESAMPLE_YEARS_WITH_REPLACEMENT',statistic='SUM_NET_R',one_sided='POSITIVE_NET_R',multiplicity_family='ALL500_X5STRATEGIES_X2BOOKS_INCLUDING_UNTESTED_P1',holm='FWER0.05',bh='EXPLORATORY_DEPENDENCE_NOT_CONTROLLED',years='2000_OR_EPISODE_START_THROUGH2026;SELECTED_START2016',zero_trade_years_retained=True,seed='SHA256 YEAR_NULL_V1|family|symbol|arm|book FIRST8',minimum_candidate_trades=20,pins=pins,limitations=['ALREADY_VIEWED_HISTORY_NOT_FRESH_OOS','CONDITIONAL_CLOSED_TRADES_NOT_FULL_PRICE_PATH_NULL','SELECTED_POLICY_NULL_DOES_NOT_RESELECT_EACH_RESAMPLE','YEAR_BLOCKS_ASSUMED_EXCHANGEABLE_MULTIPLE_YEAR_DEPENDENCE_NOT_MODELED','CROSS_STOCK_DEPENDENCE_NOT_SIMULATED_HOLM_REQUIRES_VALID_MARGINAL_P','MONTE_CARLO_RESOLUTION_5E-6_NOT_EXACT_SIGNIFICANCE','UNRESOLVED_ACCOUNTS_NEVER_CANDIDATES','NO_PRICE_OR_RULE_TUNING'])
    target=out/'manifest.json'
    if target.exists():raise ValueError('Preserve earlier attempts; new output needed')
    target.write_text(json.dumps(manifest,indent=2));start=time.monotonic();rows=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,part in enumerate(pool.map(worker,[(str(root),s) for s in symbols]),1):
            rows.extend(part)
            if i%25==0:print(f'chance {i}/{len(symbols)} {time.monotonic()-start:.1f}s',flush=True)
    h,b=adjust([r['raw_p'] for r in rows])
    for r,hp,bp in zip(rows,h,b):r.update(holm_p=hp,bh_q_exploratory=bp,holm_reject=hp<=.05 and r['candidate_eligible'],bh_screen_only=bp<=.05 and r['candidate_eligible'])
    for p,h in pins.items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
    (out/'results.json').write_text(json.dumps(rows))
    flat=[{k:json.dumps(v) if isinstance(v,(list,dict)) else v for k,v in r.items()} for r in rows]
    with (out/'stock_chance.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
    summary=dict(status='COMPLETE_CONDITIONAL_DIAGNOSTIC',stocks=len(symbols),hypotheses=len(rows),tested=sum(r['test_state']=='CONDITIONAL_DIAGNOSTIC' for r in rows),eligible=sum(r['candidate_eligible'] for r in rows),holm_rejections=sum(r['holm_reject'] for r in rows),bh_exploratory_passes=sum(r['bh_screen_only'] for r in rows),raw_p_below005=sum(r['raw_p']<=.05 for r in rows),replications=REPLICATIONS,elapsed_seconds=time.monotonic()-start,not_validated_edge=True)
    (out/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True);return summary
