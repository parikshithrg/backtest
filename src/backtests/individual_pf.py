"""Individual-stock PF reporting and frozen historical-selection follow-through.

No parameter search, return filtering, stock-universe pooled PF, or edge claim.
Selection uses only trades fully inside the development interval. Later rows
report only trades whose entries AND exits fall inside the later interval.
"""
from collections import Counter
from decimal import Decimal as D, localcontext
from pathlib import Path
import csv, gzip, json
from .execution_terms import context

PRIMARY='CENTRAL_STOP_FIRST_NATIVE'
SELECTION_POLICY=dict(schema='INDIVIDUAL_STOCK_PF_SCREEN_V1',pf_strictly_above='1',minimum_closed_trades=20,development_start='2000-01-01',development_end='2015-12-31',later_periods={'2016_2019':['2016-01-01','2019-12-31'],'2020_2026':['2020-01-01','2026-11-30']},selection_uses_later_outcomes=False,minimum_is_practical_screen_not_statistical_validation=True,pristine_oos=False)

def trade_stats(trades):
    """Net closed-trade PF for ONE stock across its independent episodes."""
    pnls=[D(t['net_pnl']) for t in trades]
    if any(not p.is_finite() for p in pnls):raise ValueError('Finite trade P&L required')
    with localcontext(context()):
        gains=sum((p for p in pnls if p>0),D(0));losses=-sum((p for p in pnls if p<0),D(0))
        state='FINITE' if losses else 'NO_LOSSES' if gains else 'NO_TRADES' if not pnls else 'ALL_ZERO'
        pf=str(gains/losses) if losses else 'INF' if gains else ''
        return dict(individual_stock_profit_factor=pf,pf_state=state,closed_trades=len(pnls),winning_trades=sum(p>0 for p in pnls),losing_trades=sum(p<0 for p in pnls),gains=str(gains),losses=str(losses),closed_net_pnl=str(sum(pnls,D(0))),win_rate_pct=str(D(sum(p>0 for p in pnls))/len(pnls)*100) if pnls else '',below_20_trades=len(pnls)<SELECTION_POLICY['minimum_closed_trades'])

def is_screen_candidate(stats):
    pf=stats['individual_stock_profit_factor']
    return stats['closed_trades']>=SELECTION_POLICY['minimum_closed_trades'] and bool(pf) and (pf=='INF' or D(pf)>1)

def stock_trades(stock,path=PRIMARY):
    return [t for episode in stock.get('episodes',[]) for t in episode.get('paths',{}).get(path,{}).get('trades',[])]

def period_trades(trades,start,end):
    return [t for t in trades if start<=t['entry']['session']<=t['exit']['session']<=end]

def _prefixed(prefix,stats):return {prefix+k:v for k,v in stats.items()}

def comparison_rows(control_stock,filtered_stock):
    if control_stock['symbol']!=filtered_stock['symbol']:raise ValueError('Paired stock identity mismatch')
    keys=sorted({k for s in (control_stock,filtered_stock) for e in s.get('episodes',[]) for k in e.get('paths',{})}) or [PRIMARY]
    rows=[]
    for key in keys:
        a=trade_stats(stock_trades(control_stock,key));b=trade_stats(stock_trades(filtered_stock,key))
        finite=a['pf_state']=='FINITE' and b['pf_state']=='FINITE'
        rows.append(dict(symbol=control_stock['symbol'],path=key,**_prefixed('baseline_',a),**_prefixed('regime_',b),pf_change=str(D(b['individual_stock_profit_factor'])-D(a['individual_stock_profit_factor'])) if finite else '',baseline_screen_candidate=is_screen_candidate(a),regime_screen_candidate=is_screen_candidate(b),comparison_scope='ONE_STOCK_PF_ACROSS_INDEPENDENT_EPISODES_NOT_UNIVERSE_POOLED',data_flags=json.dumps(filtered_stock.get('metadata',{}).get('flags',[])),data_status=filtered_stock.get('metadata',{}).get('status','UNKNOWN')))
    return rows

def selection_rows(control_stock,filtered_stock,path=PRIMARY):
    rows=[]
    for name,stock in [('BASELINE',control_stock),('REGIME',filtered_stock)]:
        trades=stock_trades(stock,path);development=trade_stats(period_trades(trades,SELECTION_POLICY['development_start'],SELECTION_POLICY['development_end']))
        selected=is_screen_candidate(development)
        row=dict(symbol=stock['symbol'],strategy=name,path=path,selected_using_development_only=selected,**_prefixed('development_',development),selection_rule='DEVELOPMENT_INDIVIDUAL_PF_GT_1_AND_AT_LEAST_20_CLOSED_TRADES',fresh_oos=False)
        for period,(start,end) in SELECTION_POLICY['later_periods'].items():row.update(_prefixed(period+'_',trade_stats(period_trades(trades,start,end))))
        rows.append(row)
    return rows

def write_csv(path,rows):
    fields=sorted(set().union(*(r.keys() for r in rows))) if rows else []
    with Path(path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def load_stock(path):return json.loads(gzip.decompress(Path(path).read_bytes()))

def compare_directories(control_dir,filtered_dir,out_dir):
    """Compare same-symbol saved shards. Missing labels are explicit errors."""
    control_dir=Path(control_dir);filtered_dir=Path(filtered_dir);out=Path(out_dir);out.mkdir(parents=True,exist_ok=True)
    # Accept either a release directory or its stocks subdirectory.
    if (control_dir/'stocks').is_dir():control_dir=control_dir/'stocks'
    if (filtered_dir/'stocks').is_dir():filtered_dir=filtered_dir/'stocks'
    control={p.name:p for p in control_dir.glob('*.json.gz')};filtered={p.name:p for p in filtered_dir.glob('*.json.gz')}
    if set(control)!=set(filtered):raise ValueError('Control and regime labels differ; no silent stock deletion')
    comparisons=[];selection=[]
    for name in sorted(control):
        a=load_stock(control[name]);b=load_stock(filtered[name]);comparisons.extend(comparison_rows(a,b));selection.extend(selection_rows(a,b))
    primary=[r for r in comparisons if r['path']==PRIMARY]
    screen=[r for r in primary if r['regime_screen_candidate']]
    def rank(r):
        value=r['regime_individual_stock_profit_factor'];return (value=='INF',D(value) if value not in ('','INF') else D(0),r['symbol'])
    screen.sort(key=rank,reverse=True)
    write_csv(out/'individual_stock_comparison.csv',comparisons);write_csv(out/'historical_selection_followthrough.csv',selection);write_csv(out/'descriptive_screen.csv',screen)
    summary=dict(schema='INDIVIDUAL_PF_COMPARISON_SUMMARY_V1',policy=SELECTION_POLICY,labels=len(control),primary_rows=len(primary),path_rows=len(comparisons),full_history_screen_is_retrospective=True,full_history_regime_screen_candidates=len(screen),primary_counts={})
    for name,prefix in [('BASELINE','baseline_'),('REGIME','regime_')]:
        summary['primary_counts'][name]=dict(stocks_with_closed_trades=sum(r[prefix+'closed_trades']>0 for r in primary),stocks_pf_above_1=sum(bool(r[prefix+'individual_stock_profit_factor']) and (r[prefix+'individual_stock_profit_factor']=='INF' or D(r[prefix+'individual_stock_profit_factor'])>1) for r in primary),stocks_passing_pf_and_20_trade_screen=sum(r[prefix+'screen_candidate'] if prefix+'screen_candidate' in r else r[name.lower()+'_screen_candidate'] for r in primary),no_losses_pf=sum(r[prefix+'pf_state']=='NO_LOSSES' for r in primary))
    paired=[r for r in primary if r['baseline_pf_state']=='FINITE' and r['regime_pf_state']=='FINITE']
    summary['paired_finite_pf']=dict(stocks=len(paired),improved=sum(D(r['pf_change'])>0 for r in paired),worsened=sum(D(r['pf_change'])<0 for r in paired),unchanged=sum(D(r['pf_change'])==0 for r in paired))
    summary['development_selection']={}
    for name in ['BASELINE','REGIME']:
        selected=[r for r in selection if r['strategy']==name and r['selected_using_development_only']]
        detail=dict(selected_count=len(selected),symbols=[r['symbol'] for r in selected],later={})
        for period in SELECTION_POLICY['later_periods']:
            later=[r for r in selected if r[period+'_closed_trades']>0]
            detail['later'][period]=dict(selected_stocks_with_trades=len(later),selected_stocks_pf_above_1=sum(bool(r[period+'_individual_stock_profit_factor']) and (r[period+'_individual_stock_profit_factor']=='INF' or D(r[period+'_individual_stock_profit_factor'])>1) for r in later),selected_stocks_with_at_least_20_later_trades=sum(r[period+'_closed_trades']>=20 for r in later))
        summary['development_selection'][name]=detail
    (out/'individual_pf_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary
