#!/usr/bin/env python3
"""Stock-wise reporting for a fixed mean-reversion hypothesis, without tuning."""
from pathlib import Path
from decimal import Decimal as D
import csv,html,json,re,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import csv_write,sha
OUT=ROOT/'outputs/mean-reversion-20261228'
def pf(v):return 'No losses' if v=='INF' else '—' if not v else f'{D(v):.2f}'
def number(v,places=3):return '—' if v=='' else f'{D(v):.{places}f}'
def markdown(rows,heads):return '| '+' | '.join(heads)+' |\n| '+' | '.join(['---']*len(heads))+' |\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in rows)
def passes(r):return r['pf_screen_eligible']=='True' and int(r['closed_trades'])>=20 and bool(r['individual_stock_profit_factor']) and D(r['individual_stock_profit_factor'])>1
def main():
    audit=json.loads((OUT/'independent_verification.json').read_text());assert audit['status']=='PASS';summary=json.loads((OUT/'execution_summary.json').read_text());rows=list(csv.DictReader((OUT/'primary_stock_results.csv').open()));annual=list(csv.DictReader((OUT/'annual_earlier_selection.csv').open()));latest={r['symbol']:r for r in annual if r['year']=='2026'};books={(r['symbol'],r['book']):r for r in rows};symbols=sorted(latest)
    scorecard=[];candidates=[];selected=[r for r in latest.values() if r['selected']=='True'];arm_summary=[]
    for kind in ['SHADOW','SELECTED']:
        xs=[r for r in rows if r['book']==kind];arm_summary.append(dict(book=kind,stocks_with_closed_trades=sum(int(r['closed_trades'])>0 for r in xs),complete_PF_gt1_min20=sum(passes(r) for r in xs),unresolved_stocks=sum(int(r['unresolved_boundary_claims'])>0 for r in xs)))
    for s in symbols:
        shadow=books[s,'SHADOW'];policy=books[s,'SELECTED'];later=latest[s]
        r=dict(symbol=s,source_status=shadow['status'],data_flags=shadow['data_flags'],candidate_screen_pass=passes(policy),candidate_is_validated_edge=False,
            **{'shadow_'+k:shadow[k] for k in ['individual_stock_profit_factor','closed_trades','closed_net_pnl','net_expectancy_R','model_costs','unresolved_boundary_claims','ending_open_episodes']},
            **{'selected_policy_'+k:policy[k] for k in ['individual_stock_profit_factor','closed_trades','closed_net_pnl','net_expectancy_R','model_costs','unresolved_boundary_claims','ending_open_episodes','worst_episode_drawdown_pct']},
            **{'jan2026_'+k:later[k] for k in ['selected','reason','known_prior_unresolved','training_individual_stock_profit_factor','training_closed_trades','actual_policy_individual_stock_profit_factor','actual_policy_closed_trades','actual_policy_net_expectancy_R','actual_policy_carried_in_trades']})
        scorecard.append(r)
        if passes(policy):candidates.append(r)
    csv_write(OUT/'stock_scorecard.csv',scorecard);csv_write(OUT/'research_candidates.csv',candidates);csv_write(OUT/'book_summary.csv',arm_summary)
    counts=[dict(year=y,selected_stocks=sum(r['year']==str(y) and r['selected']=='True' for r in annual)) for y in range(2016,2027)];csv_write(OUT/'annual_selected_counts.csv',counts)
    selected_with_trades=[r for r in selected if int(r['actual_policy_closed_trades'])>0];positive2026=[r for r in selected_with_trades if r['actual_policy_individual_stock_profit_factor'] and D(r['actual_policy_individual_stock_profit_factor'])>1]
    examples=sorted(selected,key=lambda r:(-D(r['training_individual_stock_profit_factor']),r['symbol']))[:10];csv_write(OUT/'earlier_selected_examples.csv',examples)
    testlog=OUT/'test-suite-final.log'
    if not testlog.exists():testlog=OUT/'test-suite.log'
    text=testlog.read_text();assert text.rstrip().endswith('OK');tests=int(re.findall(r'Ran (\d+) tests',text)[-1])
    report='''# Simple mean-reversion experiment — 28 December 2026

One frozen daily long-only RSI(2) pullback hypothesis was evaluated across all **500 stocks** using four parallel stock workers. There was no threshold/period search. All existing costs, sizing, stops/targets, source windows and execution mechanics remain unchanged. The result contains1,000primary stock/book rows,1,002including the retained alternative-LOW path, and5,500annual selection rows.

**The stock-level results below pass the descriptive PF>1 /20+closed-trade screen. They are research candidates, not validated edges.** The sample threshold is practical, not a statistical significance test. Selection across500stocks and all previously tried hypotheses has not yet been adjusted for multiple testing; this historical data has already been viewed. No pooled universe PF or total profit is used to identify stocks.

## Actual stock-wise candidates

'''+markdown([[r['symbol'],pf(r['selected_policy_individual_stock_profit_factor']),r['selected_policy_closed_trades'],number(r['selected_policy_net_expectancy_R']),number(r['selected_policy_closed_net_pnl'],2),pf(r['jan2026_actual_policy_individual_stock_profit_factor'])+' / '+r['jan2026_actual_policy_closed_trades']] for r in candidates],['Stock','Selected-policy PF','Closed trades','Net expectancy R/trade','Closed net P&L ₹','Actual2026 PF / trades'])+'''
Policy figures cover entries permitted by annual earlier-only selection from2016through24December2026. They combine independent stock episodes, not one shared-capital account. Actual2026numbers are exit-year closed-trade results; carried-in trades are counted separately in the exports. Ordinary terminal holdings remain open and are not automatically liquidated. Net expectancy R divides each net trade P&L by its original quantity×(entry price−initial stop), so gaps and costs can produce losses beyond−1R.

## Selection and sample counts

'''+markdown([[r['book'],r['stocks_with_closed_trades'],r['complete_PF_gt1_min20'],r['unresolved_stocks']] for r in arm_summary],['Book','Stocks with closed trades','Complete PF>1 /20+trades','Stocks with unresolved boundaries'])+'''
Before1January2026,'''+str(len(selected))+'''stocks passed the earlier-only selection rule. Ofthose,'''+str(len(selected_with_trades))+'''had2026closed policy trades and'''+str(len(positive2026))+'''had2026PFabove1. No-trade stocks are not counted as winners. These counts do not establish stability or a superior strategy.

## Earlier-selected examples, including later losses

Displayed in descending **training PF before2026**, never sorted on later performance:

'''+markdown([[r['symbol'],pf(r['training_individual_stock_profit_factor'])+' / '+r['training_closed_trades'],pf(r['actual_policy_individual_stock_profit_factor'])+' / '+r['actual_policy_closed_trades']] for r in examples],['Stock','Earlier PF / trades','Actual2026 PF / trades'])+'''
## Frozen trading rules

- **Signal data:** existing Kite daily research closes. **Fills, sizing and marks:** existing raw-NSE OHLCV. Indicators reset at each retained episode; no price interpolation or cross-boundary history is invented.
- Wilder RSI(2) uses the mean of the first two gain/loss changes as its seed; subsequent averages use half the prior value plus half the new change. RSI is50when gain and loss are both zero and100when gains are positive with no loss. Arithmetic uses60-digit precision.
- After201completed source closes, enter only on an RSI downcross from>=10to<10 while the stock closes strictly above its200-close SMA. Submit the buy for the next observed session's open. A rejected cross is not retried while RSI simply remains below10.
- A close strictly above the5-close SMA creates an exit for the next observed open. Exit takes precedence if entry/exit conditions coincide. Existing sticky exit/liquidity, 5% stop,10% target, stop-first ambiguity, adverse slippage, fees, whole-share sizing and modeled cash-release rules are unchanged. There is no added maximum holding period or forced final sale.
- ₹25,000 entry notional, ₹1lakh per independent episode, long-only. No broad-market/sector filter and no intraday data. The legacy execution adapter's old `SMA_sticky_exit` label is retained as provenance under `execution_adapter_reason`; new ledgers call the signal exit `MEAN_REVERSION_STICKY_EXIT`.
- Each Jan1from2016through2026, select stocks using only same-strategy shadow trades enteredANDclosed strictly before that date: PF>1,atleast20trades,no already-known unresolved boundary position. Then **actually resimulate** selected entry permissions. Existing holdings keep their exits through deselection; no later outcome chooses the earlier list.

## Verification and limitations

Independent checks passed for all500stocks and every source indicator/signal record, accepted entry clock, annual training cutoff, stock PF/expectancy and ledger arithmetic. Counts: **'''+f"{audit['counts']['source_observations']:,}"+'''source observations, '''+f"{audit['counts']['signal_records']:,}"+'''signal records, '''+f"{audit['counts']['accepted_entries_checked']:,}"+'''accepted entry records, '''+f"{audit['counts']['closed_trade_pnls_checked']:,}"+'''closed-trade records and '''+f"{audit['counts']['primary_marks_checked']:,}"+'''primary daily marks. This audits the implementation; it is not a second simulation of every rejected fill or statistical evidence of profitability. **'''+str(tests)+'''tests passed.**

'''+str(summary['unresolved_claim_rows'])+'''primary boundary-claim rows affect'''+str(summary['unresolved_stocks'])+'''distinct stocks. The selected book has no realized boundary claims in this run; shadow claims remain visible and disqualify selection only after their known date. The three trusts remain excluded. Unsupported source boundaries still produce independent episode resets; their held positions are not silently liquidated or economically resolved. Current-constituent survivorship, provider retrospective adjustments, historical identity/action/calendar/publication uncertainty, missing dividends and modeled fees/fills remain flags. No freshOOS, corrected p-value, confidence-bound edge, cost robustness or shared-capital profitability claim is made. Do not compare this directly with the trend study as if eligibility were identical: that study additionally required market/sector-proxy coverage.

## Files and remaining work

[500-stock scorecard](stock_scorecard.csv) · [Research candidates](research_candidates.csv) · [Primary stock results](primary_stock_results.csv) · [All paths](stock_wise_results.csv) · [Annual selections](annual_earlier_selection.csv) · [2026follow-through](selection_2026_followthrough.csv) · [Unresolved claims](unresolved_boundary_claims.csv) · [Independent checks](independent_verification.json).

**Two research campaign milestones remain:** chance/multiple-testing/robustness and shared-capital confirmation; prospective shadow observation(inactive). Product milestones0remaining;collection0/4remaining(0%by milestone count), not historical cleanliness. No live orders or prospective observation were activated.
'''
    (OUT/'REPORT.md').write_text(report)
    table=[]
    reasons={'UNRESOLVED_PRIOR_EPISODE_POSITION':'Prior unresolved boundary','INSUFFICIENT_CLOSED_TRADES':'Earlier sample below20','PF_NOT_ABOVE_ONE':'Earlier PF not above1','EARLIER_PF_AND_SAMPLE_PASS':'Selected Jan2026'}
    for r in scorecard:
        candidate='PF/sample screen pass' if r['candidate_screen_pass'] else 'No policy screen pass'
        status='Asset excluded' if r['source_status']=='UNSUPPORTED_ASSET_SCOPE' else candidate
        table.append('<tr><th>'+html.escape(r['symbol'])+'</th><td>'+pf(r['shadow_individual_stock_profit_factor'])+' / '+r['shadow_closed_trades']+('<small class="flag">Shadow boundaries: '+r['shadow_unresolved_boundary_claims']+'</small>' if int(r['shadow_unresolved_boundary_claims']) else '')+'</td><td><strong>'+pf(r['selected_policy_individual_stock_profit_factor'])+' / '+r['selected_policy_closed_trades']+'</strong><small>Net R/trade: '+number(r['selected_policy_net_expectancy_R'])+'</small></td><td>'+pf(r['jan2026_training_individual_stock_profit_factor'])+' / '+r['jan2026_training_closed_trades']+'<small>'+html.escape(reasons[r['jan2026_reason']])+'</small></td><td>'+pf(r['jan2026_actual_policy_individual_stock_profit_factor'])+' / '+r['jan2026_actual_policy_closed_trades']+'</td><td>'+status+'<small>Conditional research</small></td></tr>')
    head='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mean reversion · Backtests</title><link rel="stylesheet" href="/four-arm-report.css"></head><body><main><header><a href="/?view=results">← Backtest results</a><span>ONE FROZEN HYPOTHESIS · DAILY LONG-ONLY</span><h1>RSI(2) mean reversion</h1><p>500 stocks · Stored through24Dec2026 · RSI downcross10 above SMA200 · Exit above SMA5 ·5%stop /10%target</p></header><div class="notice"><strong>Research candidates, not validated edges.</strong> The candidate table reports selected-policy stocks with PF&gt;1 /20+trades. Multiple-testing, cost robustness and shared-capital confirmation remain. Historical source and account flags are retained.</div><section><h2>Actual research results</h2><div class="scroll"><table><thead><tr><th>Book</th><th>Stocks with trades</th><th>Complete PF&gt;1 /20+trades</th><th>Unresolved stocks</th></tr></thead><tbody>'''
    summary_html=''.join('<tr>'+''.join('<td>'+str(r[k])+'</td>' for k in ['book','stocks_with_closed_trades','complete_PF_gt1_min20','unresolved_stocks'])+'</tr>' for r in arm_summary)
    body=head+summary_html+'''</tbody></table></div><p>Policy entries2016–2026 use earlier-only annual stock selections. Before2026:'''+str(len(selected))+'''selected; '''+str(len(positive2026))+'''of'''+str(len(selected_with_trades))+'''with2026trades had PF&gt;1.</p></section><nav><a href="/research/mean-reversion/stock_scorecard.csv">500-stock CSV ↓</a><a href="/research/mean-reversion/research_candidates.csv">Candidate CSV ↓</a><a href="/research/mean-reversion/annual_earlier_selection.csv">Annual selections ↓</a><a href="/research/mean-reversion/unresolved_boundary_claims.csv">Unresolved claims ↓</a><a href="/research/mean-reversion/REPORT.md">Full report ↓</a></nav><section><h2>Stock-wise results</h2><p>Symbol order · PF after modeled charges / closed trades · No-loss samples labeled · Jan2026 is a historical selection, not a current watchlist. Use browser search to find a stock.</p><div class="scroll"><table><thead><tr><th>Stock</th><th>Shadow PF / trades<br>2000–2026</th><th>Policy PF / trades<br>2016–2026</th><th>Training before2026<br>and selection reason</th><th>Actual2026<br>PF / trades</th><th>Evidence</th></tr></thead><tbody>'''+''.join(table)+'''</tbody></table></div></section><footer>₹25,000entry · ₹1lakh per independent episode · CENTRAL modeled costs · STOP_FIRST · Current universe and provider-adjusted signals are retrospective.Boundary claims and source flags remain recorded; see the verified summary and full export. No shared-capital or fresh-OOS claim. Two research campaign milestones remain; prospective observation inactive.</footer></main></body></html>'''
    (OUT/'results.html').write_text(body)
    names=['results.html','stock_scorecard.csv','research_candidates.csv','primary_stock_results.csv','stock_wise_results.csv','annual_earlier_selection.csv','selection_2026_followthrough.csv','unresolved_boundary_claims.csv','REPORT.md']
    (OUT/'publication.json').write_text(json.dumps(dict(schema='READ_ONLY_MEAN_REVERSION_PUBLICATION_V1',status='COMPLETE_CONDITIONAL_RESEARCH',manifest_sha256=summary['manifest_sha256'],independent_verification_sha256=sha(OUT/'independent_verification.json'),files={n:sha(OUT/n) for n in names}),indent=2)+'\n')
    (OUT/'book_summary.json').write_text(json.dumps(dict(books=arm_summary,selected_before_2026=len(selected),selected_with_2026_closed_trades=len(selected_with_trades),selected_with_2026_PF_gt1=len(positive2026),research_candidates=[r['symbol'] for r in candidates]),indent=2)+'\n');print(json.dumps(dict(status='PUBLISHED_CONDITIONAL_RESEARCH',scorecard_stocks=len(scorecard),candidates=[r['symbol'] for r in candidates],selected2026=len(selected),positive2026=len(positive2026),tests=tests),indent=2))
if __name__=='__main__':main()
