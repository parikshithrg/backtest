#!/usr/bin/env python3
"""Stock-wise results and independent output checks for one fixed setup."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import Counter
import csv,gzip,hashlib,json,statistics
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/delivery-leadership-v1'
def gz(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,rows):
 fields=sorted(set().union(*(r.keys() for r in rows))) if rows else []
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def fmt(x):
 try:return f'{D(str(x)):,.2f}'
 except Exception:return str(x or '—')
def equivalent(a,b):
 a,b=D(str(a)),D(str(b));assert abs(a-b)<=D('1e-35')*max(D(1),abs(a),abs(b)),(a,b)
def main():
 manifest=json.loads((OUT/'manifest.json').read_text());policy=manifest['policy'];count=Counter();rows=[];periods=[];summary=[]
 for name,h in manifest['pins'].items():assert sha(Path(name))==h,name
 with localcontext() as ctx:
  ctx.prec=60
  for symbol in manifest['symbols']:
   r=gz(OUT/'stocks'/f'{symbol}.json.gz');rows+=r['stock_rows'];sig={x['order_session']:x for x in r['signals']}
   for s in r['signals']:
    assert s['source_session']<s['order_session']
    if s['setup']:assert s['reference'] and D(s['stock_return'])>D(s['peer_return'])
   for key,eps in r['details'].items():
    book,cost=key.split('_');by={}
    for ep in eps:
     for path,res in ep['paths'].items():by.setdefault(path,[]).append(res)
    for row in [x for x in r['stock_rows'] if x['book']==book and x['scenario']==cost]:
     path=row['path'];results=by.get(path,[]);ts=[t for a in results for t in a['trades']];fills=[f for a in results for f in a['fills'] if f['side']=='buy'];ending=sum(bool(a['ending_position']) for a in results)
     assert len(fills)==len(ts)+ending==row['filled_entries'];assert len(ts)==row['closed_trades']
     gains=loss=pnl=rsum=D(0);outcomes=Counter()
     for t in ts:
      e,x=t['entry'],t['exit'];equivalent(D(t['gross_pnl'])-D(e['costs']['total'])-D(x['costs']['total']),t['net_pnl']);v=D(t['net_pnl']);pnl+=v;gains+=max(v,D(0));loss+=max(-v,D(0));rsum+=v/(D(e['quantity'])*(D(e['price'])-D(e['stop'])))
      reason=x['reason'];outcomes['target_exits' if 'target' in reason else 'stop_exits' if 'stop' in reason else 'trend_exits']+=1
     equivalent(pnl,row['closed_net_pnl'])
     if loss:equivalent(gains/loss,row['individual_stock_profit_factor'])
     if ts:equivalent(rsum/len(ts),row['net_expectancy_R'])
     for n in ['target_exits','stop_exits','trend_exits']:assert outcomes[n]==row[n]
     for f in fills:
      s=sig[f['session']];assert s[book.lower()] and s['engine_decision_allowed'] and f['signal_source_session']==s['source_session']
     count['paths']+=1;count['entry_fills']+=len(fills);count['closed_trades']+=len(ts);count['signals']+=0
     for label,(start,end) in policy['periods'].items():
      tt=[t for t in ts if start<=t['entry']['session']<=t['exit']['session']<=end];pnls=[D(t['net_pnl']) for t in tt];g=sum((p for p in pnls if p>0),D(0));l=-sum((p for p in pnls if p<0),D(0));pp=g/l if l else 'INF' if g else ''
      periods.append(dict(symbol=symbol,book=book,scenario=cost,path=path,period=label,closed_trades=len(tt),individual_stock_profit_factor=str(pp),closed_net_pnl=str(sum(pnls,D(0))),cross_period_closed_trades_excluded=sum(t['entry']['session']<start<=t['exit']['session']<=end for t in ts),scope='ENTRY_AND_EXIT_INSIDE_DESCRIPTIVE_BUCKET_ALREADY_VIEWED'))
   count['signals']+=len(r['signals'])
 assert len(manifest['symbols'])==500
 primary=[r for r in rows if r['path'].endswith('_NATIVE')];index={(r['symbol'],r['book'],r['scenario']):r for r in primary};cards=[]
 for symbol in manifest['symbols']:
  card={'symbol':symbol}
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    r=index[symbol,book,cost]
    for k,v in r.items():
     if k not in ['symbol','book','scenario','path']:card[book+'_'+cost+'_'+k]=json.dumps(v) if isinstance(v,(dict,list)) else v
  a=index[symbol,'SETUP','CENTRAL'];b=index[symbol,'REFERENCE','CENTRAL']
  card['leadership_minus_reference_netR']=str(D(a['net_expectancy_R'])-D(b['net_expectancy_R'])) if a['net_expectancy_R'] and b['net_expectancy_R'] else ''
  cards.append(card)
 write(OUT/'stock_scorecard.csv',cards);write(OUT/'stock_period_results.csv',periods)
 for book in ['REFERENCE','SETUP']:
  for cost in ['CENTRAL','HEAVY']:
   rs=[r for r in primary if r['book']==book and r['scenario']==cost];candidates=[r for r in rs if r['pf_screen_eligible'] and r['closed_trades']>=20 and r['individual_stock_profit_factor'] and (r['individual_stock_profit_factor']=='INF' or D(r['individual_stock_profit_factor'])>1)]
   item=dict(book=book,cost=cost,stocks_with_closed_trades=sum(r['closed_trades']>0 for r in rs),filled_entries=sum(r['filled_entries'] for r in rs),closed_trades=sum(r['closed_trades'] for r in rs),target_exits=sum(r['target_exits'] for r in rs),stop_exits=sum(r['stop_exits'] for r in rs),trend_exits=sum(r['trend_exits'] for r in rs),open_entries=sum(r['terminal_open_entries'] for r in rs),unresolved_entries=sum(r['unresolved_boundary_claims'] for r in rs),unresolved_stocks=sum(r['unresolved_boundary_claims']>0 for r in rs),descriptive_PF_gt1_min20_stocks=len(candidates),descriptive_candidate_symbols=[r['symbol'] for r in candidates]);summary.append(item)
 write(OUT/'book_summary.csv',[dict(r,descriptive_candidate_symbols=json.dumps(r['descriptive_candidate_symbols'])) for r in summary])
 audit=dict(status='PASS',counts=dict(count),old_source_and_code_pins_preserved=len(manifest['pins']),scope='All filled-entry permissions, signal clocks, outcome counts, net PnL/R and individual PF reconciled independently from output; existing engine performs per-path cash/mark audit; not a second execution implementation.')
 (OUT/'independent_verification.json').write_text(json.dumps(audit,indent=2)+'\n');(OUT/'book_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 lines=['# One delivery trend setup: market → sector → stock leadership','','Rules frozen before this run. All500stocks; raw archives/economic cores/old reports unchanged. No site feature work.','', '## Exact setup','','At a fresh20/50SMA bullish crossover: completedNifty50close>SMA200; existing20-session leave-one-out sector peer return>0and>Nifty50return; stock20-session return>peermean using exact same benchmark endpoints in one retained episode. Enter next observed open. Unknown coverage is excluded from both setup/reference opportunities, never treated as a loss.','','INR25000entry;INR100000independent episode cash;5%stop/10%target; exit on stop,target or next open after bearish20/50cross, whichever is executable first. No new holding-time limit, market-filter exit or end-of-data liquidation. STOP_FIRST ambiguous daily bar rule. CENTRALprimary/HEAVYstress; HEAVY jointly changes execution/cost assumptions, not brokerage alone.','','## Filled-entry outcomes','','Counts below summarize opportunities, not pooled profit factor or independent Bernoulli trials. Entry-to-exit duration varies. Open/unresolved outcomes remain in all-entry denominators; closed-only target frequency is not a calibrated probability.','','| Book / cost | Filled | Target | Stop | Trend exit | Open | Unresolved | Complete PF>1 /20+ stocks |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for r in summary:lines.append(f"| {r['book']} / {r['cost']} | {r['filled_entries']} | {r['target_exits']} | {r['stop_exits']} | {r['trend_exits']} | {r['open_entries']} | {r['unresolved_entries']} | {r['descriptive_PF_gt1_min20_stocks']} |")
 lines+=['','REFERENCE uses the same crossover,market/sector gates and known-stock-return coverage,without stock-outperformance. Both are actually resimulated; differences are not causal proof or a winner-selection instruction. No past-PF stock admission is used.','', '## Predeclared large-stock examples: CENTRAL','','| Stock | Reference PF / trades | Leadership PF / trades | Leadership mean net R | HEAVY leadership PF / trades | Target / all entries |','|---|---:|---:|---:|---:|---:|']
 for symbol in ['RELIANCE','HDFCBANK','INFY','TCS','ICICIBANK']:
  a=index[symbol,'SETUP','CENTRAL'];b=index[symbol,'REFERENCE','CENTRAL'];h=index[symbol,'SETUP','HEAVY'];lines.append(f"| {symbol} | {fmt(b['individual_stock_profit_factor'])} / {b['closed_trades']} | {fmt(a['individual_stock_profit_factor'])} / {a['closed_trades']} | {fmt(a['net_expectancy_R'])} | {fmt(h['individual_stock_profit_factor'])} / {h['closed_trades']} | {a['target_exits']} / {a['filled_entries']} |")
 both=[s for s in manifest['symbols'] if all(index[s,'SETUP',c]['pf_screen_eligible'] and index[s,'SETUP',c]['closed_trades']>=20 and index[s,'SETUP',c]['individual_stock_profit_factor'] and (index[s,'SETUP',c]['individual_stock_profit_factor']=='INF' or D(index[s,'SETUP',c]['individual_stock_profit_factor'])>1) for c in ['CENTRAL','HEAVY'])]
 paired=[c for c in cards if c['leadership_minus_reference_netR']]
 lines+=['',f"Descriptive leadership stocks meeting completePF>1/min20in bothCENTRALandHEAVY: {len(both)}; symbols: {', '.join(both) or 'none'}. Not validated edges. Paired stocks with closed trades in bothCENTRALbooks: {len(paired)}; leadership mean netR greater than reference in {sum(D(c['leadership_minus_reference_netR'])>0 for c in paired)}. Different signals/occupancy/sample counts and censoring prevent treating this as an unbiased causal effect.",'','## Files','','- stock_scorecard.csv:500stockrows,allreference/setupcostmetrics and sourceflags.','- primary_stock_results.csv:2000stock/book/costrows.','- entry_outcomes.csv:everyfilledentryoutcome includingopen/unresolved;alternateLOWpathsseparate.','- all_crossover_opportunities.csv:allcrosses,qualifyinggates,unknowncoverage,anddecisionclock.','- execution_decisions.csv:actualrejections;notcountedascompletedlosingtrades.','- stock_period_results.csv:already-viewedcalendarbuckets;entryandexitmustbothbeinsidebucket,cross-bucketexclusionsshown.','- unresolved_claims.csv:heldeconomicboundariesnotresolvedbythisrun.','','## Limitations and interpretation','','Sector is a current-industry leave-one-out peer proxy, not a verified dated sector index. Current-universe survivorship, provider retrospective adjustment, source identity/action/calendar uncertainty, omitted dividends, modeled charges/slippage and sellability/cash-release assumptions remain. Independent retained-episode resets are not shared capital or verified economic continuity. Raw NSE fills and Kite signal prices retain their original review flags. Unknown/failing gates, no-trade stocks, excluded trusts and unresolved accounts remain visible. Historical time buckets have already been viewed; no pristine OOS, calibrated trade probabilities, adjusted statistical significance or live-trade readiness is established.','','This test can reject a weak setup or identify a question for further fixed-rule examination; it does not automatically promote a highPFstock. The primary question is whether leadership adds useful stock-wise evidence after costs, not whether any historical winner can be found.','','## Verification','',''+json.dumps(audit),'','## Next and remaining','','No feature expansion. Review the stock-wise reference/setup and later-period evidence before changing anything; do not tune leadership lookback,stop,target or gates to repair losing outcomes. One separate prospective-shadow research milestone remains INACTIVE; no future observation or orders started. Product0remaining;collection0/4remaining(0%bycount),notdata-cleanliness.']
 comparison={}
 for book in ['REFERENCE','SETUP']:
  rr=[r for r in primary if r['book']==book and r['scenario']=='CENTRAL'];n=sum(r['filled_entries'] for r in rr);c=sum(r['closed_trades'] for r in rr);t=sum(r['target_exits'] for r in rr);vals=[D(r['net_expectancy_R']) for r in rr if r['net_expectancy_R'] and r['pf_screen_eligible']]
  comparison[book]=dict(filled_entries=n,closed_trades=c,targets=t,target_pct_closed_descriptive=str(D(t)*100/c) if c else '',target_pct_all_entries_censoring_explicit=str(D(t)*100/n) if n else '',median_stock_closed_net_R_without_known_boundary_claim=str(statistics.median(vals)) if vals else '')
 (OUT/'comparison_summary.json').write_text(json.dumps(comparison,indent=2)+'\n')
 at=lines.index('## Predeclared large-stock examples: CENTRAL');a=comparison['SETUP'];b=comparison['REFERENCE']
 conclusion=f"Leadership closed-trade target frequency {fmt(a['target_pct_closed_descriptive'])}% versus reference {fmt(b['target_pct_closed_descriptive'])}%; all-entry target share {fmt(a['target_pct_all_entries_censoring_explicit'])}% versus {fmt(b['target_pct_all_entries_censoring_explicit'])}%, with censoring explicit. Median stock closed net R without known boundary claims {fmt(a['median_stock_closed_net_R_without_known_boundary_claim'])} versus {fmt(b['median_stock_closed_net_R_without_known_boundary_claim'])}. This definition has not demonstrated a useful edge or calibrated high-probability trades. The prior5000-test correction does not cover this new hypothesis."
 lines[at:at]=['## What this run found','',conclusion,'']
 (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n');print(json.dumps({'summary':summary,'both_scenario_candidates':both,'audit':audit}))
if __name__=='__main__':main()
