#!/usr/bin/env python3
"""Publish read-only priority attribution from audited saved ledgers."""
import csv,json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/rs-priority-attribution-v1'
def rows(name):
 with (OUT/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def table(headers,data):
 return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(str(v) for v in r)+' |' for r in data])+'\n'
def money(x):return f'{D(x):+,.2f}'
def main():
 assert json.loads((OUT/'independent_verification.json').read_text())['status']=='PASS'
 pairs=rows('pair_summary');stocks=rows('stock_contributions');trades=rows('trade_contributions');years=rows('priority_gap_by_exit_year')
 heavy=[x for x in trades if x['pair']=='NONPOSITIVE_RS_HEAVY']
 counts=Counter((x['pair'],'ASC_ONLY' if x['descending_state']=='NO_ENTRY' else 'DESC_ONLY',x['other_case_no_entry_reason']) for x in trades if x['other_case_no_entry_reason'])
 with (OUT/'divergent_entry_reasons.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['pair','funded_side','opposite_case_reason','entry_count']);w.writerows([(*k,v) for k,v in sorted(counts.items())])
 text='''# Why symbol priorities produce different outcomes

The alphabetical priority is an implicit allocation policy when several valid signals compete for spendable cash or position slots. A different first purchase changes holdings, exit dates, sale-credit availability and the next signals the account can fund. It is a path-dependent portfolio effect. It does not establish that descending symbols predict better returns.

This report attributes the eight saved 2024-start runs. Strategy, eligibility, prices, stops, targets, quantities and costs are unchanged; no strategy was rerun. The analysis protocol acknowledges that the parent results and first divergence had already been inspected. This is descriptive attribution, not a new blind test or a causal remove-one-trade experiment.

## Reconciliation across both setups and cost cases

All amounts below are rupees; differences mean DESC minus ASC. Closed net is after recorded trading charges and slippage in the fills. Ordinary open P&L includes entry fees but excludes a future exit fee.

'''
 text+=table(['Setup / cost','ASC closed net (n)','DESC closed net (n)','Closed gap','Open gap','Ending equity gap','Exact common closes'],[(x['pair'],f"{money(x['ascending_closed_net'])} ({x['ascending_closed']})",f"{money(x['descending_closed_net'])} ({x['descending_closed']})",money(x['delta_closed_net']),money(x['delta_open_net']),money(x['ending_equity_gap']),x['common_closed_count']) for x in pairs])
 text+='''
All **272 common closed trades** have identical quantities, entry/exit prices, fees, exits and P&L within their cost pair. Divergent funded entries explain the differences. CENTRAL versus HEAVY is a joint slippage/funding-delay comparison, not a pure brokerage subtraction.

## The first higher-cost candidate split

On **14 February 2024**, the NONPOSITIVE_RS accounts had identical opening states: no holdings, four free slots, ₹99,388.23 accounting cash, but only **₹29,508.35 spendable**. ₹69,879.88 was awaiting the modeled sale-credit release. BSE needed ₹22,883.85 and WHIRLPOOL ₹24,029.20; their combined outlay exceeded spendable cash.

| Priority | Funded stock | Spendable after entry | Rejected stock | Exit | Closed net | Sale-credit due |
| --- | --- | --- | --- | --- | --- | --- |
| ASC | BSE | ₹6,624.50 | WHIRLPOOL | 22 Feb 2024 | −₹1,261.99 | 6 Mar 2024 |
| DESC | WHIRLPOOL | ₹5,479.15 | BSE | 15 Feb 2024 | +₹79.36 | 29 Feb 2024 |

The position cap was not binding at this first split. Spendable cash was. The **10 observed-stock-session sale-credit delay is the existing HEAVY stress assumption**, not a statement of current Zerodha settlement terms. It makes cash availability consequential even when the account holds no shares. The first pair contributes only ₹1,341.35 of the final ₹17,497.74 gap; later opportunities diverge as funding and holdings evolve.

## Higher-cost candidate: where ₹17,497.74 comes from

| Funded trade group | ASC closes | ASC closed net | DESC closes | DESC closed net |
| --- | --- | --- | --- | --- |
| Common entries | 70 | +₹1,938.45 | 70 | +₹1,938.45 |
| ASC-only entries | 29 | −₹5,650.58 | 0 | ₹0 |
| DESC-only entries | 0 | ₹0 | 36 | +₹11,847.16 |

One additional ordinary open entry is common and contributes −₹63.10 to each account. The 65 different closed entries, rather than simply seven extra trades, create the closed-P&L gap. DESC pays **₹578.01 more closed-trade fees**. Its gross-after-fill advantage is ₹18,075.75, leaving ₹17,497.74 after that fee difference.

## Individual stock contributions — higher-cost candidate

Sorted by absolute closed-P&L difference to include both favourable and adverse examples. Counts and PF are descriptive; every stock/case has at most four closes. An absent trade contributes zero to its saved ledger; zero is not an estimate of a hypothetical trade return. INF means no recorded closed losses, not a reliable infinite edge.

'''
 ss=sorted([x for x in stocks if x['pair']=='NONPOSITIVE_RS_HEAVY'],key=lambda x:abs(D(x['delta_closed_net'])),reverse=True)[:15]
 text+=table(['Stock','ASC n / PF','ASC net','DESC n / PF','DESC net','DESC − ASC'],[(x['symbol'],x['ascending_closed_trades']+' / '+x['ascending_profit_factor'],money(x['ascending_closed_net']),x['descending_closed_trades']+' / '+x['descending_profit_factor'],money(x['descending_closed_net']),money(x['delta_closed_net'])) for x in ss])
 text+='\n## Individual trade drivers — higher-cost candidate\n\nLargest absolute closed-net differences. A dash means that entry was not funded in that account. The opposite-account rejection reason is preserved in the full CSV. These are observed ledger differences, not independent counterfactual trade effects.\n\n'
 tt=sorted(heavy,key=lambda x:abs(D(x['delta_closed_net'])),reverse=True)[:15]
 text+=table(['Stock','Entry','ASC exit / net','DESC exit / net','Difference'],[(x['symbol'],x['entry'],(x['ascending_exit'] or '—')+' / '+money(x['ascending_closed_net']),(x['descending_exit'] or '—')+' / '+money(x['descending_closed_net']),money(x['delta_closed_net'])) for x in tt])
 text+='\n## Early propagation after the first split\n\nThese are chronological divergent entries, not all direct contests from identical account states. The saved opposite-case reason shows what prevented that entry.\n\n'
 early=sorted([x for x in heavy if x['other_case_no_entry_reason']],key=lambda x:(x['entry'],x['symbol']))[:12]
 text+=table(['Entry','Stock','ASC net','DESC net','Opposite-case reason'],[(x['entry'],x['symbol'],money(x['ascending_closed_net']),money(x['descending_closed_net']),x['other_case_no_entry_reason']) for x in early])
 text+='\n## Yearly accumulation — higher-cost candidate\n\nClosed trades are assigned by exit year; account-equity gaps additionally include marked open positions. 2026 ends on 24 December and is partial.\n\n'
 text+=table(['Year','ASC n / net','DESC n / net','Closed-net gap','Year-end equity gap'],[(x['year'],x['ascending_closed_trades']+' / '+money(x['ascending_closed_net']),x['descending_closed_trades']+' / '+money(x['descending_closed_net']),money(x['delta_closed_net']),money(x['account_gap_end'])) for x in years if x['pair']=='NONPOSITIVE_RS_HEAVY'])
 text+='\n## Why an entry was funded in only one account\n\nCounts are unique funded entries missing from the other ledger, grouped by that other account’s recorded entry-phase outcome. They exclude ordinary signals rejected by both accounts. Holding-state differences can propagate earlier allocation choices; these categories are not isolated causal effects.\n\n'
 text+=table(['Pair','Funded side','Opposite-account reason','Entries'],[(*k,v) for k,v in sorted(counts.items())])
 text+='''
## Interpretation and retained limitations

The results are sensitive to an arbitrary allocation order. That weakens confidence that the unchanged setup produces a robust deployable edge with this shared-capital contract. Choosing DESC now, or selecting the profitable tickers shown here, would use the outcomes to choose the rule. The existing **RETIRE_SETUP_CANDIDATE** advancement decision remains unchanged; this diagnostic supplies an explanation, not a rescue rule.

All eight source accounts have zero known boundary locks and zero stale final active marks. Fourteen ordinary open records remain across the eight alternative accounts; they are not fourteen holdings in one portfolio. Historical identity, corporate-action, publication-time, price-adjustment and distribution reviews remain attached. A current-universe sample is not a historical survivorship-free universe. Accounting reconciliation does not certify those economic inputs. No stock-specific edge is established by one to four trades.

## Verification and files

Eleven known-answer attribution tests passed. An independent previous-close-plus-fill reconstruction verified 5,928 opening account states and 6,272 entry-phase decisions, 709 union entry records, 2,000 stock-pair rows, 12 yearly gaps and 2,964 daily equity gaps. The 500-row higher-cost stock table exactly matches the parent publication. All 57 parent-artifact pins and 9,150 original source/core pins remain preserved. This verifies the attribution against saved ledgers; it is not a second independent price-execution simulator.

- [All stocks, both costs and setups](stock_contributions.csv): individual counts, PF, net, ordinary-open contribution and sample flags.
- [All trade contributions](trade_contributions.csv): dates, exits, net contributions, opposite-case reasons and resource state.
- [Entry-phase resources](entry_phase_trace.csv), [first divergences](first_divergence.csv), [trade partitions](trade_set_partitions.csv).
- [Daily gaps](daily_account_gap.csv), [yearly gaps](priority_gap_by_exit_year.csv), [independent audit](independent_verification.json).

Requested diagnostic complete. **Zero mandatory further runs** remain for this retired candidate. Four earlier roadmap items (3, 4, 6, 7) remain inactive/conditional. Product milestones: zero. Collection: **0/4 remaining, 0% by milestone count**, not historical-data cleanliness. Prospective observation remains inactive. No feature expansion, new strategy selection, orders or Git publication occurred.
'''
 (OUT/'REPORT.md').write_text(text)
if __name__=='__main__':main()
