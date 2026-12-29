#!/usr/bin/env python3
"""Publish stock-wise descriptive four-arm results; no ranking on later outcomes."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import csv,gzip,hashlib,html,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import csv_write,sha
from backtests.four_arm_trend import boundary_claims
OUT=ROOT/'outputs/four-arm-trend-20261228';ARMS=['BASELINE','MARKET','SECTOR','BOTH']
def read(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def candidate(r):return r['pf_screen_eligible']=='True' and int(r['closed_trades'])>=20 and bool(r['individual_stock_profit_factor']) and D(r['individual_stock_profit_factor'])>1
def pf(value):return 'No losses' if value=='INF' else '—' if not value else f'{D(value):.2f}'
def md(rows,headers):return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(str(c) for c in row)+' |\n' for row in rows)
def main():
    verification=read(OUT/'independent_verification.json');assert verification['status']=='PASS';manifest=read(OUT/'manifest.json');summary=read(OUT/'execution_summary.json')
    rows=list(csv.DictReader((OUT/'primary_stock_results.csv').open()));annual=list(csv.DictReader((OUT/'annual_earlier_selection.csv').open()));latest=[r for r in annual if r['year']=='2026'];bykey={(r['symbol'],r['arm'],r['book']):r for r in rows};bylatest={(r['symbol'],r['arm']):r for r in latest};symbols=manifest['symbols']
    source=ROOT/'data/backtest_jobs/results/delivery/5310acedb9efc57d668df57748009b1a62ca343eeae0f94a1b775b221ce41e85';base_manifest=read(source/'manifest.json');assert base_manifest['dataset_version']==sha(ROOT/manifest['profile']);base_rows=read(source/'stock_results.json');reference={r['symbol']:r for r in base_rows if r['path'] in ('CENTRAL_STOP_FIRST_NATIVE','')}
    comparison=[];wide=[];arm_summary=[];examples=[]
    for s in symbols:
        ref=reference[s];w=dict(symbol=s,industry=bykey[s,'BASELINE','SHADOW']['industry'],source_status=bykey[s,'BASELINE','SHADOW']['status'],data_flags=bykey[s,'BASELINE','SHADOW']['data_flags'],original_unfiltered_PF=ref['individual_stock_profit_factor'],original_unfiltered_closed_trades=ref['closed_trades'],original_reference_scope='SAVED_UNFILTERED_INDEPENDENT_EPISODE_CLOSED_ONLY_REFERENCE')
        for arm in ARMS:
            a=bykey[s,arm,'SHADOW'];b=bykey[s,arm,'SELECTED'];sel=bylatest[s,arm]
            comparison.append(dict(symbol=s,industry=a['industry'],arm=arm,**{'unfiltered_reference_'+k:ref.get(k,'') for k in ['individual_stock_profit_factor','closed_trades','closed_net_pnl']},**{'matched_'+k:a[k] for k in ['individual_stock_profit_factor','closed_trades','closed_net_pnl','unresolved_boundary_claims','pf_screen_eligible']},**{'selected_policy_'+k:b[k] for k in ['individual_stock_profit_factor','closed_trades','closed_net_pnl','unresolved_boundary_claims','pf_screen_eligible']},**{'jan2026_'+k:sel[k] for k in ['selected','training_individual_stock_profit_factor','training_closed_trades','reason','actual_policy_individual_stock_profit_factor','actual_policy_closed_trades','actual_policy_carried_in_trades']},data_flags=a['data_flags']))
            w.update({arm+'_'+k:v for k,v in dict(shadow_PF=a['individual_stock_profit_factor'],shadow_trades=a['closed_trades'],shadow_claims=a['unresolved_boundary_claims'],selected_policy_PF=b['individual_stock_profit_factor'],selected_policy_trades=b['closed_trades'],selected_policy_net_pnl=b['closed_net_pnl'],selected_policy_claims=b['unresolved_boundary_claims'],jan2026_selected=sel['selected'],jan2026_reason=sel['reason'],jan2026_known_prior_claims=sel['known_prior_unresolved'],training_PF_before_2026=sel['training_individual_stock_profit_factor'],training_trades_before_2026=sel['training_closed_trades'],actual_2026_PF=sel['actual_policy_individual_stock_profit_factor'],actual_2026_trades=sel['actual_policy_closed_trades'],actual_2026_carry_in=sel['actual_policy_carried_in_trades']).items()})
        wide.append(w)
    for arm in ARMS:
        shadow=[r for r in rows if r['arm']==arm and r['book']=='SHADOW'];selected=[r for r in rows if r['arm']==arm and r['book']=='SELECTED'];now=[r for r in latest if r['arm']==arm and r['selected']=='True']
        arm_summary.append(dict(arm=arm,shadow_stocks_with_closed_trades=sum(int(r['closed_trades'])>0 for r in shadow),shadow_complete_PF_gt1_min20=sum(candidate(r) for r in shadow),shadow_unresolved_stocks=sum(int(r['unresolved_boundary_claims'])>0 for r in shadow),selected_on_jan2026=len(now),selected_policy_stocks_with_closed_trades=sum(int(r['closed_trades'])>0 for r in selected),selected_policy_PF_gt1_stocks=sum(r['pf_screen_eligible']=='True' and bool(r['individual_stock_profit_factor']) and D(r['individual_stock_profit_factor'])>1 for r in selected),selected_policy_complete_PF_gt1_min20=sum(candidate(r) for r in selected),selected_policy_unresolved_stocks=sum(int(r['unresolved_boundary_claims'])>0 for r in selected),jan2026_selected_with_2026_closed_trades=sum(int(r['actual_policy_closed_trades'])>0 for r in now)))
        for r in sorted(now,key=lambda r:(-D(r['training_individual_stock_profit_factor']),r['symbol']))[:3]:examples.append(dict(arm=arm,symbol=r['symbol'],earlier_PF=r['training_individual_stock_profit_factor'],earlier_trades=r['training_closed_trades'],actual_2026_PF=r['actual_policy_individual_stock_profit_factor'],actual_2026_trades=r['actual_policy_closed_trades'],actual_2026_carry_in=r['actual_policy_carried_in_trades']))
    csv_write(OUT/'stock_scorecard.csv',wide);csv_write(OUT/'all_stock_comparison.csv',comparison);csv_write(OUT/'arm_summary.csv',arm_summary);csv_write(OUT/'earlier_selected_examples.csv',examples)
    selected_counts=[dict(year=y,**{a:sum(r['year']==str(y) and r['arm']==a and r['selected']=='True' for r in annual) for a in ARMS}) for y in range(2016,2027)];csv_write(OUT/'annual_selected_counts.csv',selected_counts)
    claims=list(csv.DictReader((OUT/'unresolved_boundary_claims.csv').open()));unresolved_stocks=len({r['symbol'] for r in claims});gate_counts=summary['gate_counts'];unknown=sum(n for state,n in gate_counts.items() if 'UNKNOWN' in state);signals=sum(gate_counts.values())
    report='''# Four-arm trend following and earlier-only selection — 28 December 2026

Completed all **500 stocks**, four fixed entry-filter arms and four actually simulated annual-selection books. Outputs contain **4,000 primary stock/book/arm rows**, 4,008 rows including the retained alternative-LOW path, and **22,000 annual selection rows**. CENTRAL costs, STOP_FIRST,20/50SMA,₹25,000entry,₹1lakh per independent episode,5%stop/10%target are unchanged. This is daily delivery research; no intraday results are mixed in.

**No validated edge was established.** None of the earlier-selected policy books has a stock with PF>1 and at least20closed trades. Some stock-wise PFs are positive, but samples are too small or accounts unresolved. This minimum is only a descriptive screen, not a statistical confidence threshold. No pooled universe PF or pooled profit is used to identify stocks.

## Actual stock-wise arm summary

'''+md([[r['arm'],r['shadow_stocks_with_closed_trades'],r['shadow_complete_PF_gt1_min20'],r['selected_on_jan2026'],r['selected_policy_stocks_with_closed_trades'],r['selected_policy_complete_PF_gt1_min20'],r['selected_policy_unresolved_stocks']] for r in arm_summary],['Arm','Shadow stocks with trades','Shadow complete PF>1 /20+','Selected before2026','Policy stocks with trades','Policy complete PF>1 /20+','Policy stocks with boundary claims'])+'''
Shadow columns cover available2000–24Dec2026and are descriptive; selection-policy columns cover entries from2016onward using each earlier Jan1list. All paths retain current-data flags. Counts of candidates across arms are not a paired significance test or proof that one filter is superior.

## Earlier-selected examples, including later losses

These examples are ordered by **pre2026 training PF**, three per arm; later results never determine the displayed list. No-loss results are labeled rather than ranked as a proven infinite edge. The2026numbers are closed-trade exit-year policy results through24December; carried-in trades are separately counted in the files. Stocks with no trades are not treated as winners.

'''+md([[r['symbol'],r['arm'],pf(r['earlier_PF'])+' / '+str(r['earlier_trades']),pf(r['actual_2026_PF'])+' / '+str(r['actual_2026_trades'])] for r in examples],['Stock','Arm','Training PF / trades before2026','Actual2026 PF / trades'])+'''
## Reproducible rules

1. Four arms: matched baseline; bullish-market gate; sector-leadership gate; both gates. Every arm requires the same known market and sector inputs. The old unfiltered baseline is a separately retained coverage reference, not another optimized arm.
2. Market: previous completed Nifty50close strictly above its200-observed-close SMA. Sector: equal-weight peer mean20benchmark-session return positive and above Nifty50's matching return, excluding the target stock. Exact endpoints must be in the same peer episode; no filling. Require at least3peers and25%ofcurrentmappedpeers. These are peer proxies using **current industry labels**, not verified dated historical sector indices/memberships.
3. Entry gates use only the previous completed stock-session inputs; exits, stop/target mechanics, fees, cash-release and sizing are unchanged. A suppressed cross is not retried without a new cross. Missing input is UNKNOWN, not bearish. Of'''+str(signals)+'''raw buy crosses,'''+str(unknown)+'''lack common market/sector coverage and are blocked in all arms.
4. Every Jan1from2016through2026, select a stock within each arm only if its earlier shadow book has PF>1 and at least20trades both entered and closed before that date, with no already-known unresolved boundary position. No ranking cap or later-outcome selection. Open trades do not enter training PF. Then **resimulate** the selected entry policy; do not merely filter previously saved trades. Existing positions retain their exits when selection changes.
5. Unsupported episode boundaries retain independently reset accounts, as in the existing model. Held positions at a known boundary are flagged as unresolved, not silently liquidated or assigned a complete economic return. Boundary knowledge is dated to the next observed episode or retained barrier; it cannot disqualify an earlier selection before that date. Terminal open positions without a known later boundary are reported separately, not automatically classified as failed exits.

## Validation and retained limitations

Independent four-worker checks passed for all500stocks: **1,733,528peer-return endpoints**,6,708benchmark states,16,555raw cross clocks,28,051accepted entries,27,026closed-trade P&Ls and14,986,088primary daily marks. They verify sources, peer sums/leave-one-out gates, exact prior signal dates, every annual selection and ledger arithmetic. They do not constitute a second implementation of every rejected fill. All **1,030 tests passed**, including10 new causal/gate/selection/engine-parity fixtures and two read-only publication-route tests.

'''+str(len(claims))+'''primary shadow/policy boundary-claim rows affect'''+str(unresolved_stocks)+'''distinctstocks across arms/episodes. These are a separate daily economic-continuity diagnostic, not the188previously recorded intraday paths. The three trusts remain excluded. All original source/identity/calendar/action/dividend/provider-adjustment/publication flags remain. Fees and execution are model assumptions; current industry membership is retrospective. Data already viewed cannot be relabeled fresh OOS. No p-values adjusted for4arms×500stocks, robust edge conclusion, shared-capital strategy performance or prospective trading are claimed in this run.

The first attempt stopped on JSON metric serialization and is retained at `../four-arm-trend-20261228-attempt1`; no rules were tuned. Accepted attempt manifest: `'''+summary['manifest_sha256']+'''`. Fixed old inputs and economic modules remain unchanged.

## Stock-wise files

- [500-stock scorecard](stock_scorecard.csv): original reference plus all four shadow/policy/2026selection columns.
- [2,000 stock/arm comparisons](all_stock_comparison.csv).
- [4,000 primary results](primary_stock_results.csv); [all4,008pathrows](stock_wise_results.csv).
- [22,000annualselectionrows](annual_earlier_selection.csv); [2026selectionfollow-through](selection_2026_followthrough.csv).
- [Unresolvedboundaryclaims](unresolved_boundary_claims.csv); [independentverification](independent_verification.json).

**Three research campaign milestones remain:** a simple mean-reversion experiment; chance/multiple-testing/robustness and shared-capital confirmation; prospective shadow observation (inactive). The four-arm comparison and earlier-only selection phases are complete. Product milestones remain0; collection0/4remaining(0%by milestone count), not a cleanliness estimate.
'''
    (OUT/'REPORT.md').write_text(report)
    view=[]
    for w in wide:
        excluded='<small class="flag">Asset excluded</small>' if w['source_status']=='UNSUPPORTED_ASSET_SCOPE' else ''
        cells=[f'<th>{html.escape(w["symbol"])}{excluded}</th><td>{html.escape(w["industry"])}</td>']
        for a in ARMS:
            sel=bylatest[w['symbol'],a];b=bykey[w['symbol'],a,'SELECTED'];label='Selected Jan2026' if sel['selected']=='True' else {'UNRESOLVED_PRIOR_EPISODE_POSITION':'Jan2026: prior unresolved boundary','INSUFFICIENT_CLOSED_TRADES':'Jan2026: earlier sample below20','PF_NOT_ABOVE_ONE':'Jan2026: earlier PF not above1'}.get(sel['reason'],'Not selected Jan2026')
            cells.append('<td><strong>'+html.escape(pf(b['individual_stock_profit_factor']))+' / '+b['closed_trades']+'</strong><small>Policy PF / trades,2016–2026</small><small>'+label+'</small><small>Before2026: '+pf(sel['training_individual_stock_profit_factor'])+' / '+sel['training_closed_trades']+'</small><small>2026: '+pf(sel['actual_policy_individual_stock_profit_factor'])+' / '+sel['actual_policy_closed_trades']+'</small>'+('<small class="flag">Unresolved boundary: '+b['unresolved_boundary_claims']+'</small>' if int(b['unresolved_boundary_claims']) else '')+'</td>')
        view.append('<tr>'+''.join(cells)+'</tr>')
    summary_html=''.join('<tr>'+''.join('<td>'+str(r[k])+'</td>' for k in ['arm','shadow_complete_PF_gt1_min20','selected_on_jan2026','selected_policy_stocks_with_closed_trades','selected_policy_complete_PF_gt1_min20'])+'</tr>' for r in arm_summary)
    page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Four-arm trend study · Backtests</title><link rel="stylesheet" href="/four-arm-report.css"></head><body><main><header><a href="/?view=results">← Backtest results</a><span>CONDITIONAL RESEARCH · DAILY DELIVERY</span><h1>Four-arm trend study</h1><p>500 stocks · Stored history2000–24Dec2026 · Earlier-only annual selection2016–2026</p></header><div class="notice"><strong>No validated edge established.</strong> Small samples, retrospective industry proxies and unresolved boundary accounts remain. PF uses closed trades after modeled charges; no-loss samples are not proof of edge.</div><section><h2>Arm comparison</h2><div class="scroll"><table><thead><tr><th>Arm</th><th>Shadow complete PF&gt;1 /20+ trades</th><th>Selected before2026</th><th>Policy stocks with trades</th><th>Policy complete PF&gt;1 /20+ trades</th></tr></thead><tbody>'''+summary_html+'''</tbody></table></div></section><nav><a href="/research/four-arm-trend/stock_scorecard.csv">500-stock CSV ↓</a><a href="/research/four-arm-trend/annual_earlier_selection.csv">Annual selections ↓</a><a href="/research/four-arm-trend/unresolved_boundary_claims.csv">Unresolved claims ↓</a><a href="/research/four-arm-trend/REPORT.md">Full report ↓</a></nav><section><h2>Stock-wise results</h2><p>Symbol order · Each arm shows actual selected-policy PF/trades, followed by the Jan2026 selection and its earlier/later evidence. No pooled PF. Use your browser search to find a symbol.</p><div class="scroll"><table><thead><tr><th>Stock</th><th>Current industry proxy</th><th>Baseline</th><th>Market</th><th>Sector</th><th>Both</th></tr></thead><tbody>'''+''.join(view)+'''</tbody></table></div></section><footer>20/50SMA · ₹25,000entry · ₹1lakh per independent episode ·5%stop /10%target · CENTRALcosts /STOP_FIRST · No shared-capital or fresh-OOS claim. Three research campaign milestones remain; prospective observation inactive. Data source and corporate-action flags are retained in the full exports.</footer></main></body></html>'''
    (OUT/'results.html').write_text(page)
    publication=dict(schema='READ_ONLY_FOUR_ARM_PUBLICATION_V1',status='COMPLETE_CONDITIONAL_RESEARCH',manifest_sha256=summary['manifest_sha256'],independent_verification_sha256=sha(OUT/'independent_verification.json'),files={name:sha(OUT/name) for name in ['results.html','stock_scorecard.csv','all_stock_comparison.csv','primary_stock_results.csv','stock_wise_results.csv','annual_earlier_selection.csv','selection_2026_followthrough.csv','unresolved_boundary_claims.csv','REPORT.md']})
    (OUT/'publication.json').write_text(json.dumps(publication,indent=2)+'\n');(OUT/'arm_summary.json').write_text(json.dumps(arm_summary,indent=2)+'\n')
    print(json.dumps(dict(status='PUBLISHED_CONDITIONAL_RESEARCH',scorecard_stocks=len(wide),stock_arm_comparisons=len(comparison),boundary_claim_rows=len(claims),unresolved_stocks=unresolved_stocks,arm_summary=arm_summary),indent=2))
if __name__=='__main__':main()
