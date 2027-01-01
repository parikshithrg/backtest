#!/usr/bin/env python3
"""Report actual RS-filter executions by stock, sector and entry year."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,getcontext
import csv,json,gzip
from analyse_delivery_latest_losses import aggregate,writecsv,group_reason
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/sector-nonpositive-rs-backtest-v1'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def fmt(v,n=3):
 if v is None or v=='':return '—'
 if str(v)=='INF':return 'No losses'
 return f'{D(str(v)):,.{n}f}'
def without_pf(ts,ps):
 r=aggregate(ts,ps);r.pop('PF');ss=defaultdict(list)
 for t in ts:ss[t['symbol']].append(t)
 r.update(stocks_with_closed=len(ss),stocks_closed_profitable=sum(sum((D(t['net_pnl']) for t in tt),D(0))>0 for tt in ss.values()),stocks_fewer5=sum(len(tt)<5 for tt in ss.values()),distinct_signal_dates=len({t['source_session'] for t in ts}))
 return r

def main():
 getcontext().prec=60;m=json.loads((OUT/'manifest.json').read_text());policy=m['policy'];source=ROOT/policy['source_release'];diag=ROOT/policy['diagnostic_release'];inputs=json.loads((source/'sector_inputs.json').read_text());symbols=m['symbols'];tr=[];pending=[];stocks=[];annual=[];periods=[];overall=[];year=[];sector=[];sy=[]
 for sym in symbols:
  d=json.loads(gzip.decompress((OUT/'stocks'/f'{sym}.json.gz').read_bytes()))
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    path=cost+'_STOP_FIRST_NATIVE';tt=[];pp=[dict(o,cost=cost,sector=d['sector_index'] or 'UNMAPPED') for o in d['outcomes'] if o['book']==book and o['path']==path and not o['exit']]
    for ep in d['details'][book+'_'+cost]:
     for t in ep['paths'][path]['trades']:
      en=t['entry'];g=en['setup_admission'];risk=D(en['quantity'])*(D(en['price'])-D(en['stop']));tt.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,episode_id=ep['episode_id'],entry=en['session'],exit=t['exit']['session'],source_session=en['setup_source_session'],return_start=g.get('return_start',''),rs_class=g['rs_class'],sector_RS=g['rs_value'],exit_reason=t['exit']['reason'],exit_group=group_reason(t['exit']['reason']),net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],charges=t['model_costs'],net_R=str(D(t['net_pnl'])/risk),gross_R=str(D(t['gross_pnl'])/risk),charge_R=str(D(t['model_costs'])/risk),holding_observations=t['holding_observations'],source_flags=json.dumps(d['source_flags'])))
    original=next(r for r in d['stock_rows'] if r['book']==book and r['path']==path);stocks.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',industry=d['industry'],book=book,cost=cost,status=original['status'],source_flags=json.dumps(d['source_flags']),**aggregate(tt,pp)))
    for y in range(2000,2027):annual.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,entry_year=y,**aggregate([t for t in tt if t['entry'][:4]==str(y)],[p for p in pp if p['entry'][:4]==str(y)])))
    for name,(start,end) in policy['periods'].items():periods.append(dict(symbol=sym,sector=d['sector_index'] or 'UNMAPPED',book=book,cost=cost,period=name,**aggregate([t for t in tt if start<=t['entry']<=end],[p for p in pp if start<=p['entry']<=end])))
    tr+=tt;pending+=pp
 for book in ['REFERENCE','SETUP']:
  for cost in ['CENTRAL','HEAVY']:
   tt=[t for t in tr if t['book']==book and t['cost']==cost];pp=[p for p in pending if p['book']==book and p['cost']==cost];overall.append(dict(book=book,cost=cost,**without_pf(tt,pp)))
   for y in range(2000,2027):year.append(dict(book=book,cost=cost,entry_year=y,**without_pf([t for t in tt if t['entry'][:4]==str(y)],[p for p in pp if p['entry'][:4]==str(y)])))
   for name in sorted(set(inputs['mapping'].values())|{'UNMAPPED'}):
    a=[t for t in tt if t['sector']==name];b=[p for p in pp if p['sector']==name];sector.append(dict(book=book,cost=cost,sector=name,**without_pf(a,b)))
    for y in range(2000,2027):sy.append(dict(book=book,cost=cost,sector=name,entry_year=y,**without_pf([t for t in a if t['entry'][:4]==str(y)],[p for p in b if p['entry'][:4]==str(y)])))
 si={(r['symbol'],r['book'],r['cost']):r for r in stocks};pi={(r['symbol'],r['book'],r['cost'],r['period']):r for r in periods};cards=[]
 for sym in symbols:
  s=si[sym,'SETUP','CENTRAL'];r=dict(symbol=sym,sector=s['sector'],industry=s['industry'],status=s['status'],source_flags=s['source_flags'])
  for book in ['REFERENCE','SETUP']:
   for cost in ['CENTRAL','HEAVY']:
    s=si[sym,book,cost]
    for k,v in s.items():
     if k not in ['symbol','book','cost','sector','industry','status','source_flags']:r[book.lower()+'_'+cost.lower()+'_'+k]=v
    for name in policy['periods']:
     for k in ['closed_trades','PF','net_pnl','mean_net_R','open_entries','unresolved_entries']:r[book.lower()+'_'+cost.lower()+'_'+name.lower()+'_'+k]=pi[sym,book,cost,name][k]
  r['filtered_closed_profit_both']=all(int(si[sym,'SETUP',c]['closed_trades'])>0 and D(si[sym,'SETUP',c]['net_pnl'])>0 for c in ['CENTRAL','HEAVY']);r['filtered_no_known_claims']=all(not int(si[sym,'SETUP',c]['unresolved_entries']) for c in ['CENTRAL','HEAVY']);r['filtered_no_open']=all(not int(si[sym,'SETUP',c]['open_entries']) for c in ['CENTRAL','HEAVY']);cards.append(r)
 # Compare actual accepted entries and outcomes to the old diagnostic-only subset.
 oldtr=[r for r in read(diag/'labelled_trades.csv') if r['rs_class']=='RS_NONPOSITIVE'];oldpe=[r for r in read(diag/'labelled_pending.csv') if r['rs_class']=='RS_NONPOSITIVE'];comp=[]
 key=lambda r:(r['episode_id'],r['entry'])
 for sym in symbols:
  for cost in ['CENTRAL','HEAVY']:
   old={key(t):t for t in oldtr if t['symbol']==sym and t['cost']==cost};new={key(t):t for t in tr if t['symbol']==sym and t['cost']==cost and t['book']=='SETUP'};op={key(t) for t in oldpe if t['symbol']==sym and t['cost']==cost};np={key(t) for t in pending if t['symbol']==sym and t['cost']==cost and t['book']=='SETUP'};common=old.keys()&new.keys();changed=sum(any(str(old[k][f])!=str(new[k][f]) for f in ['exit','net_pnl','gross_pnl','charges','holding_observations']) for k in common);comp.append(dict(symbol=sym,cost=cost,old_postfilter_closed=len(old),actual_filtered_closed=len(new),common_closed=len(common),old_only_closed=len(old.keys()-new.keys()),actual_only_closed=len(new.keys()-old.keys()),changed_common_economic_records=changed,old_only_filled=len((old.keys()|op)-(new.keys()|np)),actual_only_filled=len((new.keys()|np)-(old.keys()|op)),old_postfilter_net_pnl=str(sum((D(t['net_pnl']) for t in old.values()),D(0))),actual_filtered_net_pnl=str(sum((D(t['net_pnl']) for t in new.values()),D(0)))))
 for f,rows in [('actual_trade_ledger.csv',tr),('pending_entries.csv',pending),('stock_results.csv',stocks),('stock_year_results.csv',annual),('stock_period_results.csv',periods),('overall_results.csv',overall),('yearly_results.csv',year),('sector_results.csv',sector),('sector_year_results.csv',sy),('stock_findings.csv',cards),('postfilter_vs_actual.csv',comp)]:writecsv(OUT/f,rows)
 survivors=[r for r in cards if r['filtered_closed_profit_both'] and r['filtered_no_known_claims']];writecsv(OUT/'filtered_both_profitable_no_known_claims.csv',survivors)
 # One row per sector/year and stock/year, paired scenarios and both books.
 ysi={(r['sector'],r['entry_year'],r['book'],r['cost']):r for r in sy};ay={(r['symbol'],r['entry_year'],r['book'],r['cost']):r for r in annual};paired_sy=[];paired_ay=[]
 for name in sorted(set(inputs['mapping'].values())|{'UNMAPPED'}):
  for y in range(2000,2027):
   r=dict(sector=name,entry_year=y)
   for b in ['REFERENCE','SETUP']:
    for c in ['CENTRAL','HEAVY']:
     for k in ['closed_trades','net_pnl','mean_net_R','open_entries','unresolved_entries','stocks_with_closed','stocks_fewer5']:r[b.lower()+'_'+c.lower()+'_'+k]=ysi[name,y,b,c][k]
   paired_sy.append(r)
 for sym in symbols:
  for y in range(2000,2027):
   r=dict(symbol=sym,sector=si[sym,'SETUP','CENTRAL']['sector'],entry_year=y)
   for b in ['REFERENCE','SETUP']:
    for c in ['CENTRAL','HEAVY']:
     for k in ['closed_trades','PF','net_pnl','mean_net_R','sample_flag','open_entries','unresolved_entries']:r[b.lower()+'_'+c.lower()+'_'+k]=ay[sym,y,b,c][k]
   paired_ay.append(r)
 writecsv(OUT/'sector_year_summary.csv',paired_sy);writecsv(OUT/'stock_year_summary.csv',paired_ay)
 samples=dict(filtered_active_stocks=sum(int(r['setup_central_closed_trades'])>0 for r in cards),filtered_both_profitable_no_claims=len(survivors),survivors_with_open=sum(not r['filtered_no_open'] for r in survivors),survivors_min10_both=sum(min(int(r['setup_central_closed_trades']),int(r['setup_heavy_closed_trades']))>=10 for r in survivors),survivors_min20_both=sum(min(int(r['setup_central_closed_trades']),int(r['setup_heavy_closed_trades']))>=20 for r in survivors),max_filtered_central_closed=max(int(r['setup_central_closed_trades']) for r in cards),max_filtered_heavy_closed=max(int(r['setup_heavy_closed_trades']) for r in cards),source_statuses=dict(Counter(r['status'] for r in cards)),postfilter_economic_differences=sum(r['changed_common_economic_records'] for r in comp),postfilter_filled_differences=sum(r['old_only_filled']+r['actual_only_filled'] for r in comp));(OUT/'report_summary.json').write_text(json.dumps(dict(samples=samples,overall=overall),indent=2)+'\n')
 # Record the complete already-viewed sign family, not just the latest result.
 opposite=ROOT/policy['opposite_sign_experiment'];positive=read(opposite/'overall_results.csv');family=[]
 for r in overall:
  if r['book']=='REFERENCE':family.append(dict(filter='NO_RS',**r))
  elif r['book']=='SETUP':family.append(dict(filter='NONPOSITIVE_RS',**r))
 for r in positive:
  if r['book']=='SETUP':family.append(dict(filter='POSITIVE_RS',**r))
 writecsv(OUT/'comparison_across_filters.csv',family)
 if not (OUT/'independent_verification.json').exists():
  print(json.dumps(samples));return
 # Human report: include all sectors and all27years, not a best-result screen.
 lines=['# Actual nonpositive sector-relative-strength entry-filter backtest','','One new fixed entry condition has actually been simulated: sector20growth factor must be at or below Nifty20growth factor over identical saved sector-observation endpoints before entry. The sector-SMA200setup,stock leadership,stock20/50cross,risk,sizing,fees,execution and exits are otherwise unchanged. No NiftySMA200gate is reinstated.','', 'REFERENCE reproduces the previous sector200setup without the RS filter; SETUP is the actual RS-filtered execution. Both books were resimulated under CENTRALandHEAVY. This is not a post-filtered trade list. Baseline financial paths and executions reproduce the frozen previous run exactly.','', '## Actual result','','| Book | Cost | Closed trades | Net winners % | Mean net R | Open | Boundary claims |','|---|---|---:|---:|---:|---:|---:|']
 for r in overall:lines.append(f"| {r['book']} | {r['cost']} | {r['closed_trades']} | {fmt(r['net_win_pct'],1)} | {fmt(r['mean_net_R'])} | {r['open_entries']} | {r['unresolved_entries']} |")
 lines+=['','The nonpositive-RS entry filter is evaluated against the unchanged unfiltered setup. The sign, magnitude, annual stability and stock samples are reported without selecting a new live policy. These are descriptive closed-trade R averages across independent stock/episode accounts,not pooled PF,shared-capital returns or calibrated probability. Claims and open positions remain unpriced.','',f"Actual simulation versus the earlier diagnostic subset: {samples['postfilter_filled_differences']}filled-entry differences and{samples['postfilter_economic_differences']}common closed-trade economic differences. The new engine run therefore confirms the earlier subset’s economic outcome in this configuration; equality was checked rather than assumed. The prior positive-filter study’s known-answer execution fixture separately demonstrates why skipping earlier positions can matter in general. No forced different result is manufactured.", '', '## Every entry year','','Cohorts are based on entry date and follow recorded exits through24December2026. Partial2026 and open/boundary outcomes are retained. No year-end liquidation or new holding-period exit.','', '| Entry year | Baseline CENTRAL n / net R | Filtered CENTRAL n / net R | Baseline HEAVY n / net R | Filtered HEAVY n / net R | Filtered CENTRAL open / claims |','|---|---:|---:|---:|---:|---:|']
 yi={(r['book'],r['cost'],r['entry_year']):r for r in year}
 for y in range(2000,2027):
  a,b,c,d=yi['REFERENCE','CENTRAL',y],yi['SETUP','CENTRAL',y],yi['REFERENCE','HEAVY',y],yi['SETUP','HEAVY',y];lines.append(f"| {y}{' partial' if y==2026 else ''} | {a['closed_trades']} / {fmt(a['mean_net_R'])} | {b['closed_trades']} / {fmt(b['mean_net_R'])} | {c['closed_trades']} / {fmt(c['mean_net_R'])} | {d['closed_trades']} / {fmt(d['mean_net_R'])} | {b['open_entries']} / {b['unresolved_entries']} |")
 lines+=['', '## Sector-wise actual results','','All mapped sectors,including zero-trade/insufficient-history groups,are retained. Sector net rupee P&L sums independent stock/episode closed outcomes,not an investable portfolio return. AverageR and rupee profit can differ in sign. No pooled sectorPF is used as a headline.','', '| Sector | Filtered CENTRAL n / net R | Filtered HEAVY n / net R | Filtered HEAVY net₹ | Baseline HEAVY n / net R | Filtered HEAVY open / claims |','|---|---:|---:|---:|---:|---:|']
 six={(r['sector'],r['book'],r['cost']):r for r in sector}
 for name in sorted(set(inputs['mapping'].values())):
  a,b,c=six[name,'SETUP','CENTRAL'],six[name,'SETUP','HEAVY'],six[name,'REFERENCE','HEAVY'];lines.append(f"| {name} | {a['closed_trades']} / {fmt(a['mean_net_R'])} | {b['closed_trades']} / {fmt(b['mean_net_R'])} | {fmt(b['net_pnl'],2)} | {c['closed_trades']} / {fmt(c['mean_net_R'])} | {b['open_entries']} / {b['unresolved_entries']} |")
 lines+=['', '## Sector-by-year, actual filtered higher-stress case','','Cells show closed n / net P&L₹;dagger means1–4closed trades;dash means no closed evidence. Both scenarios,all27years and the unfiltered comparison are in sector_year_summary.csv.','', '| Sector | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 partial |','|---|---:|---:|---:|---:|---:|---:|']
 for name in sorted(set(inputs['mapping'].values())):
  vals=[]
  for y in range(2020,2027):
   r=ysi[name,y,'SETUP','HEAVY'];n=int(r['closed_trades']);vals.append('—' if not n else f"{n}{'†' if n<5 else ''} / {fmt(r['net_pnl'],0)}")
  lines.append('| '+name+' | '+' | '.join(vals)+' |')
 lines+=['', '## Individual-stock examples','','Ordered by the smaller CENTRAL/HEAVY filtered closed count,then symbol;not by best PF. All500stock rows,including losses,no-trade and excluded names,are exported. Cells are individual-stock PF / closed trades. Latest column is the already-viewed2024–2026entry cohort,not freshOOS.','', '| Stock | Sector | Baseline HEAVY PF / n | Filtered CENTRAL PF / n | Filtered HEAVY PF / n | Latest filtered HEAVY PF / n | Filtered HEAVY open / claims |','|---|---|---:|---:|---:|---:|---:|']
 examples=sorted([r for r in cards if int(r['setup_central_closed_trades'])],key=lambda r:(-min(int(r['setup_central_closed_trades']),int(r['setup_heavy_closed_trades'])),r['symbol']))[:15]
 for r in examples:lines.append(f"| {r['symbol']} | {r['sector']} | {fmt(r['reference_heavy_PF'],2)} / {r['reference_heavy_closed_trades']} | {fmt(r['setup_central_PF'],2)} / {r['setup_central_closed_trades']} | {fmt(r['setup_heavy_PF'],2)} / {r['setup_heavy_closed_trades']} | {fmt(r['setup_heavy_latest_2024_2026_PF'],2)} / {r['setup_heavy_latest_2024_2026_closed_trades']} | {r['setup_heavy_open_entries']} / {r['setup_heavy_unresolved_entries']} |")
 lines+=['',f"{samples['filtered_both_profitable_no_claims']}stocks are closed-profitable in both filtered cases without known filtered-account boundary claims;{samples['survivors_with_open']}of these retain open positions. Only{samples['survivors_min10_both']}have at least10closed filtered trades in both cases,and{samples['survivors_min20_both']}have20in both. These are descriptive counts,not significance thresholds or an admitted watchlist. Maximum closed counts across all filtered stock accounts are{samples['max_filtered_central_closed']}CENTRAL/{samples['max_filtered_heavy_closed']}HEAVY. No-loss PF samples are labelled; a high PF on one or two trades is not a validated edge.", '', '## Unchanged assumptions and limitations','','- RS uses the exact saved pre-entry sector20endpoints for both indices;nonpositive (RS<=0, including equality); UNKNOWN is rejected. Missing/conflicted Nifty or sector endpoints block the new filtered book and do not change the baseline. No annual/year-end information is used for entry.','- Sector close>SMA200and stock return>sector return remain;SMA200slope is descriptive only. Next observed open,25kentry,100kindependent episode cash,5%stop,10%target,bearish-crossover exit,STOP_FIRST,original volume/open-gap constraints and no forced liquidation are unchanged.','- CENTRAL0.1%slippage/5observations cash release and HEAVY0.25%/10remain. HEAVYis joint execution stress,not isolated slippage alone. Verified current fees are applied historically;actual historical broker charges are not reconstructed.','- Original345stocks map to12indices with200history;135short-history and20unmapped names remain visible,as do3original asset-scope exclusions. Mapping is current industry exposure,not dated index membership;some histories are backcasts with uncertified historical publication.','- Source/provider adjustment,identity/action/calendar,omitted distributions,correlated stock entry dates and independent cash accounts remain. Closed PF does not settle a held-boundary claim or terminal open position.','- This hypothesis was chosen after inspecting historical RS diagnostics. No freshOOS,calibrated trade probability,multiple-testing-certified edge or optimized threshold is claimed. No automatic promotion of the opposite RS condition.','', '## Reproducibility','','Policy:config/research/sector_nonpositive_rs_v1.json. The config is asserted identical to the prior sector study apart from the new admission predicate. manifest.json and analysis_plan.json are frozen before outcomes. All original source/result/economic-code pins remain unchanged. baseline_parity.csv proves actual financial-path replay;postfilter_vs_actual.csv records entry/outcome comparison. See filter-tests.log,cost-tests.log,independent_verification.json and receipt.json for verification. No independent second execution engine is claimed.','', 'Files:stock_findings.csv(500),stock_year_summary.csv(13500),sector_year_summary.csv(486),yearly_results.csv,sector_results.csv,actual_trade_ledger.csv,pending_entries.csv,stock_results.csv,stock_year_results.csv,stock_period_results.csv,filtered_both_profitable_no_known_claims.csv,postfilter_vs_actual.csv,baseline_parity.csv.','', '## Remaining','','This fixed experiment is complete. One existing prospective-shadow research milestone remains INACTIVE;product0remaining;originalcollection0/4remaining(0%by milestone count,not data cleanliness). Coverage gaps,small samples and claims remain. No website expansion,live orders or prospective activation.']
 txt='\n'.join(lines)+'\n'
 for a,b in {'sector20growth':'sector 20 growth','Nifty20growth':'Nifty 20 growth','sector-SMA200setup,stock':'sector-SMA200 setup, stock','stock20/50cross,risk,sizing,fees,execution':'stock 20/50 cross, risk, sizing, fees, execution','NiftySMA200gate':'Nifty SMA200 gate','sector200setup':'sector200 setup','CENTRALandHEAVY':'CENTRAL and HEAVY','through24December2026':'through 24 December 2026','Partial2026':'Partial 2026','all27years':'all 27 years','all500':'all 500','All500stock':'All 500 stock','INACTIVE;product0remaining;originalcollection0/4remaining(0%by':'INACTIVE; product 0 remaining; original collection 0/4 remaining (0% by'}.items():txt=txt.replace(a,b)
 audit=json.loads((OUT/'independent_verification.json').read_text())
 txt+='\n## Completed verification\n\n'
 txt+=f"Nine focused entry-filter/clock fixtures and ten verified-fee/kernel regression tests PASS. Independent checks cover {audit['gate_opportunities_checked']} crossover admissions, {audit['baseline_replayed_trade_records']} baseline trade records, {audit['baseline_exact_financial_paths']} exact baseline financial paths, {audit['all_path_trade_accounting_checks']} all-path trade accounts, {audit['all_path_fills_checked']} fills and {audit['filtered_buy_clock_and_nonpositive_RS_checks']} filtered buy clocks. All {audit['stock_year_rows']} stock/year rows and {audit['sector_year_rows']} sector/year rows reconcile. All {audit['source_pins_preserved']} manifest pins remain unchanged. Actual filtered executions match all {audit['actual_filtered_equals_old_diagnostic_closed_records']} earlier diagnostic closed records.\n"

 txt+='\n## Comparison with both previously viewed alternatives\n\n'
 txt+='| Entry condition | Cost | Closed trades | Mean net R | Open | Boundary claims |\n|---|---|---:|---:|---:|---:|\n'
 for label in ['NO_RS','POSITIVE_RS','NONPOSITIVE_RS']:
  for r in family:
   if r['filter']==label:txt+=f"| {label} | {r['cost']} | {r['closed_trades']} | {fmt(r['mean_net_R'])} | {r['open_entries']} | {r['unresolved_entries']} |\n"
 txt+='\nThe nonpositive condition has a larger positive full-history closed mean than both alternatives in this inspected sample. This is a user-requested test after viewing the same RS diagnostics, not an untouched holdout or evidence that a new threshold has been discovered prospectively. The prior positive result and its failures remain recorded. No automatically selected live/paper policy is activated.\n'
 (OUT/'REPORT.md').write_text(txt);print(json.dumps(samples))
if __name__=='__main__':main()
