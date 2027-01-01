#!/usr/bin/env python3
"""Read-only annual regrouping of frozen stock/strategy trade ledgers."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import csv,gzip,json,sys,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import csv_write,atomic_json,verify_pins,sha
from backtests.execution_terms import context
SOURCE=ROOT/'outputs/top10-marketcap-strategies-v1'
OUT=ROOT/'outputs/top10-yearly-results-v1'
SECTOR={'LEADER_REFERENCE','SECTOR200_LEADER','POSITIVE_RS','NONPOSITIVE_RS'}
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def metrics(trades):
 with localcontext(context()):
  values=[D(t['net_pnl']) for t in trades];g=sum((max(v,D(0)) for v in values),D(0));l=sum((max(-v,D(0)) for v in values),D(0))
  return dict(profit_factor=str(g/l) if l else 'INF' if g else '',pf_state='FINITE' if l else 'NO_LOSSES' if g else 'NO_CLOSED_TRADES' if not trades else 'ALL_ZERO',closed_trades=len(trades),net_profit_INR=str(g-l),closed_gains_INR=str(g),closed_losses_INR=str(l))
def position_state(trades,pending,cutoff):
 # Existing known_on is a modeled source-boundary clock, not verified PIT disclosure.
 ongoing=sum(t['entry_date']<=cutoff<t['exit_date'] for t in trades)
 opened=claims=0
 for p in pending:
  if p['entry_date']>cutoff:continue
  if p['kind']=='UNRESOLVED_BOUNDARY' and p['known_on']<=cutoff:claims+=1
  else:opened+=1
 return dict(open_positions_at_period_end=ongoing+opened,unresolved_positions_at_period_end=claims)
def eligible_metrics(coverage,trades,pending_at_end):
 if trades:return True
 return coverage=='CONDITIONAL_OBSERVED_COVERAGE' or any(pending_at_end.values())

def gather():
 source_rows=read(SOURCE/'published_stock_wise_results.csv');manifest=load(SOURCE/'manifest.json');profile=load(ROOT/manifest['dataset_profile']);books={};pending_rows=[];ledger=[]
 for symbol in manifest['symbols']:
  daily=load(SOURCE/'daily'/f'{symbol}.json.gz');packet=load(ROOT/profile['symbols'][symbol]['path'])
  stock_dates=sorted({r['session'] for e in packet['episodes'] for r in e['rows']});obs=Counter(d[:4] for d in stock_dates)
  signals=defaultdict(list)
  for s in daily['signals']:signals[s['strategy'],s['order_session'][:4]].append(s)
  for base in [r for r in source_rows if r['symbol']==symbol and r['timeframe']=='DAILY']:
   strategy,cost=base['strategy'],base['cost'];es=daily['details'][strategy+'_'+cost];path=cost+'_STOP_FIRST_NATIVE';ts=[];pending=[];warm=Counter();eligible_dates=[]
   slow=200 if strategy=='RSI2_PULLBACK' else 50
   for e in packet['episodes']:
    for i,r in enumerate(e['rows']):
     if i>=slow+1 and '2000-01-01'<=r['session']<='2026-12-24':eligible_dates.append(r['session'])
   warm.update(d[:4] for d in set(eligible_dates))
   cs={c['episode_id']:c for c in daily['claims'] if c['strategy']==strategy and c['cost']==cost and c['path']==path}
   cashclaims=0
   for e in es:
    result=e['paths'][path];cashclaims+=len(result.get('pending_cash_claims',[]))
    for t in result['trades']:
     flat=dict(symbol=symbol,strategy=strategy,timeframe='DAILY',book='LONG_ONLY',cost=cost,episode_id=e['episode_id'],entry_date=t['entry']['session'],exit_date=t['exit']['session'],net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],fees=t['model_costs']);ts.append(flat);ledger.append(flat)
    p=result['ending_position']
    if p:
     c=cs.get(e['episode_id']);row=dict(symbol=symbol,strategy=strategy,timeframe='DAILY',book='LONG_ONLY',cost=cost,episode_id=e['episode_id'],entry_date=p['entry']['session'],kind='UNRESOLVED_BOUNDARY' if c else 'TERMINAL_OPEN',known_on=c['known_on'] if c else '',last_mark_session=c['last_mark_session'] if c else e['window'][1],units=p['quantity'],valuation='NOT_COMPUTED_NOT_ZERO')
     pending.append(row);pending_rows.append(row)
   assert len(cs)==int(base['unresolved_boundary_claims'])
   assert sum(p['kind']=='TERMINAL_OPEN' for p in pending)==int(base['terminal_open_entries'])
   coverage={}
   for y in range(2000,2027):
    yy=str(y);sig=signals[strategy,yy];cross=[s for s in sig if s['action']=='BUY'];known=[]
    for s in cross:
     g=s.get('admission') or {}
     if g.get('state','UNKNOWN')=='UNKNOWN' or not g.get('engine_decision_allowed',False):continue
     if strategy in {'POSITIVE_RS','NONPOSITIVE_RS'} and g.get('rs_class')=='RS_UNKNOWN':continue
     known.append(s)
    state='EXCLUDED_SOURCE_ADMISSION' if base['status'].startswith('EXCLUDED') else 'NO_RETAINED_SOURCE_OBSERVATIONS' if not obs[yy] else 'WARMUP_ONLY' if not warm[yy] else 'NO_KNOWN_SECTOR_CROSSOVER_EVIDENCE' if strategy in SECTOR and not known else 'CONDITIONAL_OBSERVED_COVERAGE'
    coverage[y]=dict(coverage_state=state,observed_source_sessions=obs[yy],rule_warmup_ready_observations=warm[yy],known_sector_crossovers=len(known) if strategy in SECTOR else '',raw_buy_signals=len(cross))
   books[symbol,strategy,'LONG_ONLY',cost]=dict(base=base,trades=ts,pending=pending,coverage=coverage,pending_cash_claims_snapshot=cashclaims)
  intra=load(SOURCE/'intraday'/symbol/'summary.json');states=defaultdict(Counter)
  with gzip.open(SOURCE/'intraday'/symbol/'sessions.jsonl.gz','rt') as f:
   for line in f:
    r=json.loads(line);states[int(r['session'][:4])][r['state']]+=1
  itrades=defaultdict(list)
  with gzip.open(SOURCE/'intraday'/symbol/'trades.jsonl.gz','rt') as f:
   for line in f:
    t=json.loads(line);flat=dict(symbol=symbol,strategy=t['strategy'],timeframe='5MIN',book=t['book'],cost=t['cost'],episode_id='INTRADAY_CARRIED_CASH_ACCOUNT',entry_date=t['entry']['timestamp'][:10],exit_date=t['exit']['timestamp'][:10],net_pnl=t['net_pnl'],gross_pnl=t['gross_pnl'],fees=t['costs']);itrades[t['strategy'],t['book'],t['cost']].append(flat);ledger.append(flat)
  for base in [r for r in source_rows if r['symbol']==symbol and r['timeframe']=='5MIN']:
   row=next(r for r in intra['results'] if all(str(r[k])==base[k] for k in ['strategy','book','cost']));pending=[]
   if row['unresolved_claim']:
    p=row['unresolved_claim'];rr=dict(symbol=symbol,strategy=base['strategy'],timeframe='5MIN',book=base['book'],cost=base['cost'],episode_id='INTRADAY_CARRIED_CASH_ACCOUNT',entry_date=p['entry']['timestamp'][:10],kind='UNRESOLVED_BOUNDARY',known_on=p['timestamp'][:10],last_mark_session=p['timestamp'][:10],units=p['quantity'],valuation='NOT_COMPUTED_NOT_ZERO');pending.append(rr);pending_rows.append(rr)
   coverage={}
   for y in range(2015,2027):
    total=sum(states[y].values());admitted=sum(v for k,v in states[y].items() if k.startswith('CONDITIONAL_'))
    coverage[y]=dict(coverage_state='NO_RETAINED_SOURCE_OBSERVATIONS' if not total else 'NO_ADMITTED_INTRADAY_SESSIONS' if not admitted else 'CONDITIONAL_OBSERVED_COVERAGE',observed_source_sessions=total,rule_warmup_ready_observations=admitted,known_sector_crossovers='',raw_buy_signals='',excluded_intraday_sessions=total-admitted)
   books[symbol,base['strategy'],base['book'],base['cost']]=dict(base=base,trades=itrades[base['strategy'],base['book'],base['cost']],pending=pending,coverage=coverage,pending_cash_claims_snapshot=0)
 return books,pending_rows,ledger

def annual_rows(books,basis):
 rows=[]
 for (symbol,strategy,book,cost),b in books.items():
  base=b['base'];ts=b['trades'];pending=b['pending'];start=2000 if base['timeframe']=='DAILY' else 2015
  for y in range(start,2027):
   cutoff=min(f'{y}-12-31','2026-12-24');group=[t for t in ts if int(t['exit_date' if basis=='EXIT_YEAR' else 'entry_date'][:4])==y];cov=b['coverage'][y];pos=position_state(ts,pending,cutoff);display=eligible_metrics(cov['coverage_state'],group,pos);m=metrics(group)
   if not display:m={k:('NOT_ESTIMATED_NO_COVERAGE' if k=='pf_state' else '') for k in m}
   flags=[]
   if not display:flags.append(cov['coverage_state'])
   elif not group:flags.append('NO_CLOSED_TRADES')
   elif len(group)<20:flags.append('SMALL_SAMPLE_LT20')
   if pos['open_positions_at_period_end']:flags.append('OPEN_POSITION_PNL_EXCLUDED')
   if pos['unresolved_positions_at_period_end']:flags.append('UNRESOLVED_POSITION_PNL_UNKNOWN')
   if int(base['unresolved_boundary_claims']):flags.append('FULL_SNAPSHOT_ACCOUNT_HAS_UNRESOLVED_CLAIMS')
   if int(base['terminal_open_entries']):flags.append('FULL_SNAPSHOT_TERMINAL_OPEN')
   if y==2026:flags.append('PARTIAL_2026_THROUGH_DEC24')
   if cov['coverage_state']!='CONDITIONAL_OBSERVED_COVERAGE' and display:flags.append('OUTCOME_OR_HELD_POSITION_WITH_LIMITED_NEW_SIGNAL_COVERAGE')
   rows.append(dict(symbol=symbol,rank=base['rank'],universe_scope=base['universe_scope'],timeframe=base['timeframe'],strategy=strategy,book=book,cost=cost,year=y,basis=basis,period_end=cutoff,**m,**cov,**pos,new_unresolved_positions_in_year=sum(p['kind']=='UNRESOLVED_BOUNDARY' and p['known_on'][:4]==str(y) for p in pending),unclosed_entries_from_this_entry_year_at_snapshot=sum(p['entry_date'][:4]==str(y) for p in pending),snapshot_unresolved_positions=int(base['unresolved_boundary_claims']),snapshot_terminal_open_positions=int(base['terminal_open_entries']),snapshot_pending_cash_claims=b['pending_cash_claims_snapshot'],source_account_status=base['status'],performance_state='CLOSED_OUTCOMES_ONLY' if display else 'NO_PERFORMANCE_ESTIMATE',flags=';'.join(flags),source_data_flags=base['data_flags'],statistically_validated=False))
 # Preserve missing original rank-three slot without fabricated zero trades.
 templates={(r['timeframe'],r['strategy'],r['book'],r['cost'],r['year']):r for r in rows if r['symbol']=='RELIANCE'}
 for r in templates.values():
  x=dict(r,symbol='JIO_PLATFORMS_UNAVAILABLE',rank=3,universe_scope='PRIMARY_NSE_TOP10',coverage_state='MISSING_FROZEN_DATASET_NOT_JIOFIN',source_account_status='EXCLUDED_NOT_IN_FROZEN_DATASET',performance_state='NO_PERFORMANCE_ESTIMATE',flags='MISSING_HISTORY_NOT_ZERO_RETURN',source_data_flags='[]')
  for k in ['profit_factor','closed_trades','net_profit_INR','closed_gains_INR','closed_losses_INR','observed_source_sessions','rule_warmup_ready_observations','known_sector_crossovers','raw_buy_signals','open_positions_at_period_end','unresolved_positions_at_period_end','new_unresolved_positions_in_year','unclosed_entries_from_this_entry_year_at_snapshot','snapshot_unresolved_positions','snapshot_terminal_open_positions','snapshot_pending_cash_claims','excluded_intraday_sessions']:x[k]=''
  x['pf_state']='NOT_ESTIMATED_NO_COVERAGE';rows.append(x)
 order={name:i for i,name in enumerate(['SMA20_50','LEADER_REFERENCE','SECTOR200_LEADER','POSITIVE_RS','NONPOSITIVE_RS','RSI2_PULLBACK','CLOSE_CHANNEL20_10','SMA20_50_5MIN','OPENING_RANGE15'])}
 return sorted(rows,key=lambda r:(int(r['rank']),0 if r['timeframe']=='DAILY' else 1,order[r['strategy']],r['book'],r['year'],r['cost']))

def paired(rows):
 groups=defaultdict(dict)
 for r in rows:groups[r['symbol'],r['timeframe'],r['strategy'],r['book'],r['year']][r['cost']]=r
 result=[]
 for key,cases in groups.items():
  assert set(cases)=={'CENTRAL','HEAVY'};c=cases['CENTRAL'];h=cases['HEAVY'];x={k:c[k] for k in ['symbol','rank','universe_scope','timeframe','strategy','book','year','basis','period_end']}
  for cost,r in cases.items():
   for k,v in r.items():
    if k not in x and k not in ['cost']:x[cost.lower()+'_'+k]=v
  result.append(x)
 return result

def cell(r,cost):
 p=cost.lower()+'_';n=r[p+'closed_trades'];pf=r[p+'profit_factor'];net=r[p+'net_profit_INR']
 if n=='':return '— / — / —'
 pp='∞' if pf=='INF' else '—' if pf=='' else f'{D(pf):.2f}'
 return f'{pp} / {n} / {D(net):,.2f}'
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,r))+' |' for r in rows])
def write_reports(wide,entrywide,books):
 out=OUT/'stocks';out.mkdir(exist_ok=True);index=[]
 for symbol in dict.fromkeys(r['symbol'] for r in wide):
  rr=[r for r in wide if r['symbol']==symbol];scope=rr[0]['universe_scope'];lines=['# '+symbol+' — annual stock/strategy results','',f'Rank {rr[0]["rank"]}; {scope}. Primary table basis: **calendar exit year**. Cells are **net PF / closed trades / closed net profit ₹**. Both costs retain the original executions.','',
   'S = 1–19 closed trades; Z = no closed trades; O = open position at period end; U = unresolved at period end using existing modeled boundary clock. A = full saved account has unresolved entries somewhere in history (retrospective snapshot, not information known in that old year). T = terminal position still open in the saved snapshot. NC = no qualified coverage; blank cells are not zero returns. 2026* ends 24 December. Twenty trades is not edge validation.','',
   'A cross-year trade appears in the year it exits, with its full round-trip costs. These are closed-trade results, not annual marked-to-market returns or fee cash-flow statements. Open/unresolved P&L is not valued. No annual cash or position reset was added.','']
  for tf,strategy,book in dict.fromkeys((r['timeframe'],r['strategy'],r['book']) for r in rr):
   data=[]
   for r in rr:
    if (r['timeframe'],r['strategy'],r['book'])!=(tf,strategy,book):continue
    marks=[]
    for cost in ['central','heavy']:
     n=r[cost+'_closed_trades'];m=[]
     if n=='':m.append('NC')
     elif int(n)==0:m.append('Z')
     elif int(n)<20:m.append('S')
     for k,flag in [('open_positions_at_period_end','O'),('unresolved_positions_at_period_end','U'),('snapshot_unresolved_positions','A'),('snapshot_terminal_open_positions','T')]:
      if r[cost+'_'+k] not in ['',0,'0']:m.append(flag+str(r[cost+'_'+k]))
     marks.append('/'.join(m) or '—')
    data.append([str(r['year'])+('*' if r['year']==2026 else ''),cell(r,'CENTRAL'),cell(r,'HEAVY'),marks[0]+' ; '+marks[1],r['central_coverage_state']])
   lines+=['## '+tf+' / '+strategy+' / '+book,'',table(['Year','CENTRAL: PF / n / net ₹','HEAVY: PF / n / net ₹','Flags C ; H','Coverage'],data),'']
  (out/(symbol+'.md')).write_text('\n'.join(lines));csv_write(out/(symbol+'.csv'),rr);csv_write(out/(symbol+'_entry_year.csv'),[r for r in entrywide if r['symbol']==symbol]);index.append([rr[0]['rank'],symbol,scope,f'[Annual tables](stocks/{symbol}.md)',f'[CSV](stocks/{symbol}.csv)'])
 report=['# Annual results — every stock, strategy and cost case','', '**Rules unchanged. No backtest was rerun.** This release regroups the saved native STOP_FIRST trade ledgers from the top-market-cap strategy batch.','',
  '## How to read the tables','', '- Main tables use **exit year**: each completed trade’s full net P&L, including both entry and exit charges, is booked to the calendar year of closure. This is not a mark-to-market annual account return or an annual tax statement.','- Companion entry-year tables group eventual closed outcomes by entry date, matching the earlier report convention; later exits are included and open outcomes remain right-censored.','- Daily years: 2000–2026. Five-minute years: 2015–2026. Each stock retains its actual source windows; **2026 is partial through 24 December**.','- Both CENTRAL and HEAVY keep their original fills, fees, funding clocks, stops and targets. No yearly cash reset, invented exit or extra trade was introduced.','- PF is the sum of positive net closed trade P&L divided by the absolute sum of negative net closed P&L. ∞ means no losing closed trade, not certain profitability. Empty/no-trade PF is undefined. PFs across years must not be averaged.','- **Small sample: fewer than 20 closed trades in that stock/strategy/cost/year.** This is a visibility threshold, not a statistical validation standard.','- Open and unresolved positions are counted separately at each period end using saved entry/exit dates and existing modeled claim known_on clocks. Their P&L is unknown and excluded from closed net profit, not assumed zero. Full-snapshot account claims are also retained, explicitly retrospective.','- No source observations, excluded sector admission, no qualified sector crossover evidence or no admitted intraday sessions produces blank performance when there are no outcome/held-position records. Source-supported no-trade books show zero closed trades and zero closed net P&L with undefined PF. A stock-year with some coverage is not necessarily a complete year.','- Nine primary top-ten NSE names were available; Jio Platforms remains missing and is not JIOFIN. Kotak Bank remains a rank-eleven supplement.','',
  '## Stock-wise tables','',table(['Rank','Stock','Scope','Readable tables','Both-cost CSV'],index),'',
  '## Complete exports','', '- [Calendar exit-year results, both costs side by side](yearly_exit_both_costs.csv)','- [Entry-year cohort results, both costs side by side](yearly_entry_both_costs.csv)','- [Exit-year long-form rows](yearly_exit_long.csv)','- [Entry-year long-form rows](yearly_entry_long.csv)','- [Exact closed-trade attribution ledger](closed_trade_attribution.csv)','- [Open and unresolved positions](pending_positions.csv)','- [Source reconciliation](full_history_reconciliation.csv)','',
  '## Limits and progress','', 'Original current-market-cap/survivorship selection, source adjustments, corporate-action and cash-distribution gaps, sector-history exclusions, independent daily episode cash resets and conditional intraday price-basis/shortability assumptions remain unchanged. Different strategies have different available coverage; these annual tables do not constitute a new matched-coverage selection test. No stock or strategy is promoted based on the yearly split.','',
  'Requested annual split complete. Seven steps remain in the earlier edge-research sequence; Step 2 is not advanced by this regrouping. Product 0; original collection 0/4 remaining (0% by milestone count, not historical-data cleanliness). Prospective observation remains inactive.','']
 (OUT/'REPORT.md').write_text('\n'.join(report))

def main():
 verify_pins(load(OUT/'preservation_pins.json'));source_manifest=load(SOURCE/'manifest.json');verify_pins(source_manifest['pins'])
 books,pending,ledger=gather();exitrows=annual_rows(books,'EXIT_YEAR');entryrows=annual_rows(books,'ENTRY_YEAR');exitwide=paired(exitrows);entrywide=paired(entryrows)
 for name,rows in [('yearly_exit_long.csv',exitrows),('yearly_entry_long.csv',entryrows),('yearly_exit_both_costs.csv',exitwide),('yearly_entry_both_costs.csv',entrywide),('closed_trade_attribution.csv',ledger),('pending_positions.csv',pending)]:csv_write(OUT/name,rows)
 reconcile=[]
 for key,b in books.items():
  base=b['base'];ss=metrics(b['trades']);assert ss['closed_trades']==int(base['closed_trades']);assert D(ss['net_profit_INR'])==D(base['closed_net_pnl']);assert ss['profit_factor']==base['individual_stock_profit_factor']
  for basis,rows in [('EXIT_YEAR',exitrows),('ENTRY_YEAR',entryrows)]:
   annual=[r for r in rows if (r['symbol'],r['strategy'],r['book'],r['cost'])==key];assert sum(int(r['closed_trades'] or 0) for r in annual)==ss['closed_trades'];assert sum((D(r['net_profit_INR'] or 0) for r in annual),D(0))==D(ss['net_profit_INR'])
   reconcile.append(dict(symbol=key[0],strategy=key[1],book=key[2],cost=key[3],basis=basis,closed_trades=ss['closed_trades'],net_profit_INR=ss['net_profit_INR'],source_PF_exact=True,annual_counts_sum_exact=True,annual_net_sum_exact=True,pending_positions=len(b['pending']),snapshot_unresolved=base['unresolved_boundary_claims'],snapshot_terminal_open=base['terminal_open_entries']))
 csv_write(OUT/'full_history_reconciliation.csv',reconcile);write_reports(exitwide,entrywide,books)
 verify_pins(load(OUT/'preservation_pins.json'));verify_pins(source_manifest['pins'])
 atomic_json(OUT/'summary.json',dict(status='COMPLETE_READ_ONLY_YEARLY_SPLIT',exit_year_long_rows=len(exitrows),exit_year_both_cost_rows=len(exitwide),entry_year_long_rows=len(entryrows),entry_year_both_cost_rows=len(entrywide),stock_strategy_cost_books=len(books),symbols_including_missing=len({r['symbol'] for r in exitrows}),closed_trades=len(ledger),pending_positions=len(pending),full_history_reconciliations=len(reconcile),engine_rerun=False,rules_changed=False,remaining_research_steps=7));print(json.dumps(load(OUT/'summary.json')))
if __name__=='__main__':
 with localcontext(context()):main()
