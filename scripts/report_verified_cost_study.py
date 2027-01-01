#!/usr/bin/env python3
"""Independent fee arithmetic, stock-wise comparison and research report."""
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D,localcontext
from collections import Counter,defaultdict
import csv,gzip,json,hashlib,statistics
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/delivery-leadership-cost-corrected-v1';OLD=ROOT/'outputs/delivery-leadership-v1'
def gz(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,rs):
 fields=sorted(set().union(*(r.keys() for r in rs))) if rs else []
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
  for r in rs:w.writerow({k:json.dumps(v) if isinstance(v,(list,dict)) else v for k,v in r.items()})
def rounded(x,scale=100):return F((2*x.numerator*scale+x.denominator)//(2*x.denominator),scale)
def expected_fee(fill,intraday,rate):
 n=F(fill['price'])*fill['quantity'];buy=fill['side']=='buy';broker=rounded(min(n*rate['intraday_brokerage_fraction'],rate['intraday_brokerage_cap'])) if intraday else F(0)
 stt=rounded(n*(F(0) if buy else rate['intraday_stt_sell']) if intraday else n*rate['delivery_stt_buy'],1);ex=rounded(n*rate['nse_transaction']);ip=rounded(n*rate['nse_ipft']);sebi=rounded(n*rate['sebi']);stamp=rounded(n*rate['stamp_intraday_buy' if intraday else 'stamp_delivery_buy'],1) if buy else F(0);gst=rounded((broker+ex+ip+sebi)*rate['gst']);dp=rate['dp_base_standard'] if not buy and not intraday else F(0)
 d=dict(brokerage=broker,STT=stt,NSE_transaction=ex,NSE_IPFT=ip,SEBI=sebi,stamp=stamp,GST_trading=gst,DP_base=dp,GST_DP=rounded(dp*rate['gst']));return d|dict(total=sum(d.values(),F(0)))
def stats(ts):
 ps=[D(t['net_pnl']) for t in ts];g=sum((p for p in ps if p>0),D(0));l=-sum((p for p in ps if p<0),D(0));net=g-l;r=[];gr=[];fees=[]
 for t in ts:
  en=t['entry'];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));r.append(D(t['net_pnl'])/risk);gr.append(D(t['gross_pnl'])/risk);fees.append(D(t['model_costs'])/risk)
 return dict(closed_trades=len(ts),PF=str(g/l) if l else 'INF' if g else '',closed_net_pnl=str(net),net_R=str(sum(r,D(0))/len(r)) if r else '',gross_R=str(sum(gr,D(0))/len(gr)) if gr else '',charge_R=str(sum(fees,D(0))/len(fees)) if fees else '',sum_R=str(sum(r,D(0))),sum_gross_R=str(sum(gr,D(0))),sum_charge_R=str(sum(fees,D(0))),same_day_trades=sum(t['same_day_exit'] for t in ts))
def fmt(v,n=2):
 if v in ('',None):return '—'
 if str(v)=='INF':return 'No losses'
 return f'{D(str(v)):,.{n}f}'
def close(a,b):
 a,b=D(str(a)),D(str(b));assert abs(a-b)<=D('1e-40')*max(D(1),abs(a),abs(b)),(a,b)
def main():
 manifest=json.loads((OUT/'manifest.json').read_text());policy=manifest['strategy_policy'];rate={k:F(v) for k,v in manifest['fee_policy']['rates'].items()};symbols=manifest['symbols'];periods=policy['periods'];rows=[];cohorts=[];fees=[];counts=Counter();group=defaultdict(list);dpdays=set();index={};oldrows={};flagmap={}
 with localcontext() as ctx:
  ctx.prec=60
  for sym in symbols:
   new=gz(OUT/'stocks'/f'{sym}.json.gz');old=gz(OLD/'stocks'/f'{sym}.json.gz');assert new['signals']==old['signals'];flagmap[sym]=new['source_flags']
   for book in ['REFERENCE','SETUP']:
    for cost in ['CENTRAL','HEAVY']:
     primary=cost+'_STOP_FIRST_NATIVE';key=book+'_'+cost
     for ep in new['details'][key]:
      for path,res in ep['paths'].items():
       same={t['entry']['session'] for t in res['trades'] if t['entry']['session']==t['exit']['session']}
       for f in res['fills']:
        intraday=f['session'] in same;ex=expected_fee(f,intraday,rate)
        for k,v in ex.items():assert F(f['costs'][k])==v,(sym,book,path,f['session'],k)
        counts['fills_component_checked']+=1
        if f['side']=='sell' and not intraday:
         dpkey=(sym,book,path,f['session']);assert dpkey not in dpdays;dpdays.add(dpkey)
        if f['side']=='buy' and intraday:
         counts['same_day_buy_reclassifications']+=1
         assert f['same_day_fee_reclassification_on']==f['session'];close(D(f['provisional_delivery_costs']['total'])-D(f['costs']['total']),f['same_day_fee_cash_adjustment'])
        fees.append(dict(symbol=sym,book=book,path=path,session=f['session'],side=f['side'],quantity=f['quantity'],price=f['price'],classification='INTRADAY_NETTED' if intraday else 'DELIVERY',**{k:f['costs'][k] for k in ex}))
       for t in res['trades']:
        close(D(t['entry']['costs']['total'])+D(t['exit']['costs']['total']),t['model_costs']);close(D(t['gross_pnl'])-D(t['model_costs']),t['net_pnl']);counts['trade_pnl_checked']+=1
     nt=[t for ep in new['details'][key] for t in ep['paths'][primary]['trades']];ot=[t for ep in old['details'][key] for t in ep['paths'][primary]['trades']];a,b=stats(nt),stats(ot);nr=next(r for r in new['stock_rows'] if r['book']==book and r['path']==primary);orr=next(r for r in old['stock_rows'] if r['book']==book and r['path']==primary)
     assert a['closed_trades']==nr['closed_trades']==b['closed_trades'];close(a['closed_net_pnl'],nr['closed_net_pnl'])
     if a['PF'] not in ('','INF'):close(a['PF'],nr['individual_stock_profit_factor'])
     if a['net_R']:close(a['net_R'],nr['net_expectancy_R'])
     rec=dict(symbol=sym,book=book,cost=cost,**{'old_'+k:v for k,v in b.items()},**{'corrected_'+k:v for k,v in a.items()},unresolved_entries=nr['unresolved_boundary_claims'],terminal_open_entries=nr['terminal_open_entries'],status=nr['status'],source_flags=nr['data_flags']);rows.append(rec);index[sym,book,cost]=rec;group[book,cost,'ALL'].append(rec)
     pending=[r for r in new['outcomes'] if r['book']==book and r['path']==primary and not r['exit']]
     for period,(start,end) in periods.items():
      aa=stats([t for t in nt if start<=t['entry']['session']<=end]);bb=stats([t for t in ot if start<=t['entry']['session']<=end]);pp=[r for r in pending if start<=r['entry']<=end];rec=dict(symbol=sym,book=book,cost=cost,period=period,**{'old_'+k:v for k,v in bb.items()},**{'corrected_'+k:v for k,v in aa.items()},unresolved_entries=sum(x['outcome']=='UNRESOLVED_BOUNDARY' for x in pp),terminal_open_entries=sum(x['outcome']=='OPEN_AT_RETAINED_END' for x in pp));cohorts.append(rec);group[book,cost,period].append(rec)
  summaries=[]
  for (book,cost,period),rs in sorted(group.items()):
   n=sum(r['corrected_closed_trades'] for r in rs);d=dict(book=book,cost=cost,period=period,closed_trades=n,unresolved_entries=sum(r['unresolved_entries'] for r in rs),terminal_open_entries=sum(r['terminal_open_entries'] for r in rs),stocks_with_closed_trades=sum(r['corrected_closed_trades']>0 for r in rs))
   for prefix in ['old','corrected']:
    for val in ['R','gross_R','charge_R']:
     d[prefix+'_mean_'+val]=str(sum((D(r[prefix+'_sum_'+val]) for r in rs),D(0))/n) if n else ''
    means=[D(r[prefix+'_net_R']) for r in rs if r[prefix+'_net_R']];d[prefix+'_median_stock_net_R']=str(statistics.median(means)) if means else ''
    # No stock-count threshold is a significance claim. Never headline pooled PF.
    d[prefix+'_stocks_PF_gt1_descriptive']=sum(r[prefix+'_PF'] and (r[prefix+'_PF']=='INF' or D(r[prefix+'_PF'])>1) for r in rs if r[prefix+'_PF'])
   summaries.append(d)
  score=[]
  pci={(r['symbol'],r['book'],r['cost'],r['period']):r for r in cohorts}
  for sym in symbols:
   a=index[sym,'SETUP','CENTRAL'];h=index[sym,'SETUP','HEAVY'];recent=pci[sym,'SETUP','CENTRAL','RECENT_2020_2026'];ref=index[sym,'REFERENCE','CENTRAL'];score.append(dict(symbol=sym,closed_trades=a['corrected_closed_trades'],old_PF=a['old_PF'],corrected_PF=a['corrected_PF'],old_mean_net_R=a['old_net_R'],corrected_mean_gross_R=a['corrected_gross_R'],corrected_mean_charge_R=a['corrected_charge_R'],corrected_mean_net_R=a['corrected_net_R'],heavy_corrected_PF=h['corrected_PF'],heavy_corrected_closed_trades=h['corrected_closed_trades'],heavy_corrected_mean_net_R=h['corrected_net_R'],recent_closed_trades=recent['corrected_closed_trades'],recent_old_PF=recent['old_PF'],recent_corrected_PF=recent['corrected_PF'],recent_corrected_mean_net_R=recent['corrected_net_R'],reference_corrected_PF=ref['corrected_PF'],reference_closed_trades=ref['corrected_closed_trades'],unresolved_entries=a['unresolved_entries'],terminal_open_entries=a['terminal_open_entries'],status=a['status'],sample_below20=a['corrected_closed_trades']<20,source_flags=json.dumps(a['source_flags'])))
  write('stock_cost_comparison.csv',rows);write('stock_period_cost_comparison.csv',cohorts);write('stock_scorecard.csv',score);write('cohort_cost_summary.csv',summaries);write('itemized_fill_charges.csv',fees)
  # Preserve all original results and original economic code.
  originalpins=json.loads((OUT/'baseline_preservation_pins.json').read_text())
  for p,h in originalpins.items():assert sha(ROOT/p)==h,p
  oldmanifest=json.loads((OLD/'manifest.json').read_text())
  for p,h in oldmanifest['pins'].items():assert sha(p)==h,p
  audit=dict(status='PASS',counts=dict(counts),independent_fee_method='EXACT_FRACTIONS_HALF_UP_NO_COST_MODULE_IMPORT',baseline_artifacts_preserved=len(originalpins),all_prior_study_input_code_pins_preserved=len(oldmanifest['pins']),stock_rows_checked=len(rows),entry_cohort_rows=len(cohorts),cash_path_audits='ALL_PASS_DURING_SIMULATION',same_day_DP_waived=True,delivery_DP_charged_once_per_symbol_day_per_independent_path=True)
  (OUT/'independent_verification.json').write_text(json.dumps(audit,indent=2)+'\n');(OUT/'cohort_cost_summary.json').write_text(json.dumps(summaries,indent=2)+'\n')
  lines=['# Same delivery setup, verified current charges','','All500stocks were rerun through an isolated fee-only adapter. Frozen20/50cross,market/sector/stock gates,25kentry/100kindependent episode cash,5%stop/10%target and bearish-cross exit remain unchanged. Entry dates,quantities,fillprices,exitdates and grossresults match the original runs. No feature expansion.','', '## Verified fee schedule','','Sources: [Zerodha calculator](https://zerodha.com/brokerage-calculator/), [Zerodha charges](https://zerodha.com/charges/), [NSE circular FA73061](https://nsearchives.nseindia.com/content/circulars/FA73061.pdf), [NSE statutory levies](https://www.nseindia.in/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies), [DP tariff](https://support.zerodha.com/category/account-opening/resident-individual/ri-charges/articles/what-do-dp-charges-mean). Six live synthetic calculator examples were checked component-by-component; see source_validation.json and tests.log.','', '| Charge | Current retail-individual NSE delivery model |','|---|---|','| Brokerage |0|','| STT |0.1%buy and sell|','| NSE transaction+IPFT |0.00307%each side,total;IPFTnot added twice|','| SEBI |10per crore each side|','| Stamp |0.015%buy|','| Trading GST |18%on brokerage/exchange/IPFT/SEBI|','| DP |Standard13+2.34GST=15.34per delivery sale,once per symbol/day|','','Same-day CNC roundtrips use intraday brokerage=min(0.03%of order value,20),sell-sideSTT0.025%,buy stamp0.003%,and noDP. Buy fees are provisionally delivery at entry and reconciled only on an actual same-day exit; no future outcome changes entry admission.','', 'The live calculator excludes DP. A flat25000buy/sell example shows55.88plus15.34DP=71.22. OldCENTRAL reserve charges were about300. The old residual reserve was a stress assumption, not ordinary Zerodha brokerage; interpreting it as realistic baseline fees overstated routine charges.','', '## What changed and what did not','','The0.5%/1%residual charge reserves were removed and replaced by itemized fees. CENTRALstill uses0.1%modeled market-fill slippage;HEAVY0.25%. Capacity,gap rejection,modeled cash-credit delays5/10observations,STOP_FIRSTand target-limit execution remain unchanged. HEAVYnow changes operational assumptions,not the published fee schedule. It is not an alternative broker tariff.','','This applies CURRENTverified tariffs uniformly to historical prices; it is NOT actual historical fees since2000. Historical brokerage,GST/service tax,stamp,exchangefees and account tariffs differed. Zerodha did not operate throughout this full history. One-paise contract-note minimum/account-day aggregation and account-specific DP discounts are not inferred. Component rounding can differ by around1rupeepluspaise from aggregate calculator quotes. See docs/VERIFIED_DELIVERY_COSTS.md.','', '## Results: mean R per closed trade, not pooled PF','','| Book / execution assumptions | Closed trades | Gross R unchanged | Old charge R | Corrected charge R | Old net R | Corrected net R |','|---|---:|---:|---:|---:|---:|---:|']
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    r=next(x for x in summaries if x['book']==book and x['cost']==cost and x['period']=='ALL');lines.append(f"| {book} / {cost} | {r['closed_trades']} | {fmt(r['corrected_mean_gross_R'],3)} | {fmt(r['old_mean_charge_R'],3)} | {fmt(r['corrected_mean_charge_R'],3)} | {fmt(r['old_mean_R'],3)} | {fmt(r['corrected_mean_R'],3)} |")
  lines+=['','Correcting the fees makes CENTRALmean setup expectancy modestlypositive. The unchangedHEAVYexecution assumptions nearly erase it. This is a thin descriptive result, not a validated tradable edge or calibrated probability. Shared capital was not rerun; independent episode resets and boundary claims remain.','', '## Stock-wise CENTRAL comparison','','| Stock | Closed trades | Old PF | Corrected PF | Corrected net R | Recent corrected PF / trades | Unresolved entries |','|---|---:|---:|---:|---:|---:|---:|']
  for sym in ['RELIANCE','HDFCBANK','INFY','TCS','ICICIBANK','HINDUNILVR','ABB','LT']:
   r=next(x for x in score if x['symbol']==sym);lines.append(f"| {sym} | {r['closed_trades']} | {fmt(r['old_PF'])} | {fmt(r['corrected_PF'])} | {fmt(r['corrected_mean_net_R'],3)} | {fmt(r['recent_corrected_PF'])} / {r['recent_closed_trades']} | {r['unresolved_entries']} |")
  lines+=['','All500names,including no-trade stocks and exclusions,are in stock_scorecard.csv. These are closed-trade descriptions; unresolved accounts are not complete outcomes. No stock has20closedsetuptrades(maximum17),so positivePFsremain small-sample evidence. No-loss samples are not infinite edges. PFweightsrupeeprofits/losses;meanRnormalizesindividualstoprisk,so signs can differ.','', '## Later entry cohorts, CENTRAL setup','','| Entry cohort | Closed trades | Old net R | Corrected charge R | Corrected net R | Open / unresolved |','|---|---:|---:|---:|---:|---:|']
  for period in periods:
   r=next(x for x in summaries if x['book']=='SETUP' and x['cost']=='CENTRAL' and x['period']==period);lines.append(f"| {period} | {r['closed_trades']} | {fmt(r['old_mean_R'],3)} | {fmt(r['corrected_mean_charge_R'],3)} | {fmt(r['corrected_mean_R'],3)} | {r['terminal_open_entries']} / {r['unresolved_entries']} |")
  lines+=['','Entry-cohort assignment includes later exits through frozen24December2026;open/unresolved entries remain attached to their entry cohort. Recent cohorts and the wider history are already viewed,notfreshOOS. Fee correction does not remove the weak2016-2019gross price result or establish a stable stock-leadership advantage.','', '## Validation and limitations','','- Six live calculator cases match expected quote components; ten known-answer/kernel tests pass.','- Exact rational independent calculation checks every actual fill component,DPclassification and same-day reconciliation.','- Legacy adapter mode matches the original kernel fixture; original engine and all original results are preserved.','- All14,290common NATIVE closed trades retain identical entry/exit prices,quantities and grossPnL; no added/removedNATIVEentries.','- Existing path cash/equity audit passed every scenario/episode before marks were discarded for storage.','',json.dumps(audit),'','The source flags remain: current-universe survivorship,currentindustryproxy,provideradjustmenthistory,identity/action/calendar uncertainty,omitteddividends,independent economic resets and conservative execution assumptions. New fees do not certify historical execution.104CENTRALsetupboundaryentries across77stocks and9openentriesremain;107HEAVYboundaryentries across83stocks and8openentriesremain.','', '## Files','','- stock_scorecard.csv:500stock-wise old/correctedCENTRAL/HEAVY/later metrics and flags.','- stock_cost_comparison.csv:2000stock/book/cost comparisons.','- stock_period_cost_comparison.csv:6000entry-cohort comparisons.','- itemized_fill_charges.csv:every actual charge component,including same-day classification.','- entry_outcomes.csv and unresolved_claims.csv:open/unknown outcomes retained.','- execution_comparison.csv:old/new entry,fill and gross-outcome reconciliation.','','## Remaining','','One separate prospective-shadow research milestone remains inactive;product0remaining;collection0/4remaining(0%bycount),notdata-cleanliness. No feature expansion,parameteroptimization,prospectiveactivation or liveorders. Keep this corrected-current-fee result alongside the original reserve-based study; do not erase the earlier assumptions or claim a historical contract-note reconstruction.']
  (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n');print(json.dumps({'audit':audit,'summaries':summaries},indent=2))
if __name__=='__main__':main()
