#!/usr/bin/env python3
"""Recorded-ledger attribution only. Never recalculate signals or execute trades."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import json,gzip,csv,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import csv_write,atomic_json,verify_pins
from backtests.execution_terms import context
SRC=ROOT/'outputs/nonpositive-rs-shared-2024-v1';OUT=ROOT/'outputs/rs-priority-attribution-v1'
OPENING={'pending_stop_market','opening_gap_stop','opening_gap_target_limit','SMA_sticky_exit'}
INTRADAY={'intraday_stop','intraday_target_limit'}
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def outlay(fill):return D(fill['quantity'])*D(fill['price'])+D(fill.get('provisional_delivery_costs',fill['costs'])['total'])
def records(r):
 assert not r['locked_claims'],'Cannot attribute unknown frozen values as economic P&L'
 trades={(t['symbol'],t['entry']['session']):t for t in r['trades']};pending={(s,p['entry']['session']):(p,r['marks'][-1]['position_marks'][s]) for s,p in r['ending_positions'].items()};result={}
 for f in r['fills']:
  if f['side']!='buy':continue
  k=f['symbol'],f['session'];assert k not in result
  t=trades.get(k);pp=pending.get(k);assert bool(t)!=bool(pp)
  opened=D(0) if not pp else D(pp[1]['quantity'])*D(pp[1]['close'])-D(pp[0]['entry_notional'])-D(pp[0]['entry']['costs']['total'])
  result[k]=dict(fill=f,state='CLOSED' if t else 'OPEN',trade=t,closed_net=D(t['net_pnl']) if t else D(0),closed_gross=D(t['gross_pnl']) if t else D(0),closed_fees=D(t['model_costs']) if t else D(0),open_net=opened,exit=t['exit']['session'] if t else '',exit_reason=t['exit']['reason'] if t else '')
 return result

def replay_entries(r,admissions):
 """Replay recorded money/holding transfers at the actual entry phase.

 Uses stored decisions/fills. No price path, indicator, stop, target, new
 rejection or new fill is generated. Provisional fees stay reserved until the
 recorded same-day correction; same-day sale proceeds stay unsettled.
 """
 assert not r['locked_claims'];candidates=defaultdict(set);fills=defaultdict(list);rejections=defaultdict(list)
 for x in admissions:
  if x['allowed'] in [True,'True']:candidates[x['order_session']].add(x['symbol'])
 for f in r['fills']:fills[f['session']].append(f)
 for x in r['rejections']:rejections[x['session'],x['symbol']].append(x)
 cash=spendable=D(r['initial_cash']);held={};released=set();rows=[];states=[]
 def sell(f,day):
  nonlocal cash,spendable
  entry=held.pop(f['symbol']);adjustment=D(entry.get('same_day_fee_cash_adjustment','0')) if entry['session']==day else D(0)
  if entry['session']==day:assert 'provisional_delivery_costs' in entry
  cash+=adjustment+D(f['quantity'])*D(f['price'])-D(f['costs']['total']);spendable+=adjustment
 for mark in r['marks']:
  day=mark['session'];released_today=D(0)
  for i,claim in enumerate(r['cash_release_history']):
   if i not in released and claim['due_session'] is not None and claim['due_session']<=day:
    assert claim['origin_session']<day;amount=D(claim['amount']);spendable+=amount;released_today+=amount;released.add(i)
  exits=[];buys={};intraday=[]
  for f in fills[day]:
   if f['side']=='buy':assert f['symbol'] not in buys;buys[f['symbol']]=f
   elif f['reason'] in OPENING:exits.append(f)
   else:assert f['reason'] in INTRADAY;intraday.append(f)
  exited=set()
  for f in exits:sell(f,day);exited.add(f['symbol'])
  states.append(dict(session=day,cash_before_entry_phase=str(cash),spendable_before_entry_phase=str(spendable),pending_before_entry_phase=str(cash-spendable),slots_before_entry_phase=len(held),held_before_entry_phase=sorted(held),released_today=str(released_today),eligible_signal_symbols=sorted(candidates[day])))
  actual_buys=[]
  for symbol in sorted(candidates[day],reverse=r['priority']=='SYMBOL_DESC'):
   row=dict(session=day,symbol=symbol,cash_before=str(cash),spendable_before=str(spendable),pending_before=str(cash-spendable),slots_before=len(held),held_symbols_before=sorted(held),held_entry_session=held[symbol]['session'] if symbol in held else '',required_outlay='',source_reason='',accepted=False)
   if symbol in held:row['outcome']='ALREADY_HELD_AT_ENTRY_PHASE';assert symbol not in buys
   elif symbol in exited:row['outcome']='OPENING_EXIT_NO_SAME_DAY_REENTRY';assert symbol not in buys
   elif symbol in buys:
    f=buys[symbol];required=outlay(f);assert len(held)<r['max_positions'];assert required<=spendable;row.update(outcome='ACCEPTED',accepted=True,required_outlay=str(required));cash-=required;spendable-=required;held[symbol]=f;actual_buys.append(symbol)
   else:
    rs=[x for x in rejections[day,symbol] if not x['reason'].startswith('EXIT_')];assert len(rs)==1,(r['priority'],day,symbol,rs);reject=rs[0];row.update(outcome=reject['reason'],source_reason=reject['reason'],required_outlay=reject.get('required',''))
    if reject['reason']=='INSUFFICIENT_SHARED_SPENDABLE_CASH':assert D(reject['spendable'])==spendable;assert D(reject['required'])>spendable
    if reject['reason']=='MAX_SHARED_POSITIONS':assert len(held)>=r['max_positions']
   rows.append(row)
  assert actual_buys==[f['symbol'] for f in fills[day] if f['side']=='buy']
  for f in intraday:sell(f,day)
  assert cash==D(mark['cash']),(r['priority'],day,'cash',cash,mark['cash']);assert spendable==D(mark['spendable']),(r['priority'],day,'spendable',spendable,mark['spendable']);assert set(held)==set(mark['position_marks']);assert D(0)<=spendable<=cash
 return rows,states

def stats(rr):
 ts=[r['closed_net'] for r in rr if r['state']=='CLOSED'];g=sum((max(x,D(0)) for x in ts),D(0));l=sum((max(-x,D(0)) for x in ts),D(0));return dict(closed_trades=len(ts),profit_factor=str(g/l) if l else 'INF' if g else '',closed_net=str(g-l),gross=str(sum((r['closed_gross'] for r in rr),D(0))),fees=str(sum((r['closed_fees'] for r in rr),D(0))),open_net=str(sum((r['open_net'] for r in rr),D(0))),open_entries=sum(r['state']=='OPEN' for r in rr))
def same_closed(a,d):
 if not(a and d and a['state']==d['state']=='CLOSED'):return False
 for k in ['net_pnl','gross_pnl','model_costs','entry_notional','holding_observations','bonus_events']:
  if a['trade'][k]!=d['trade'][k]:return False
 for side in ['entry','exit']:
  for k in ['session','quantity','price','costs']:
   if a['trade'][side][k]!=d['trade'][side][k]:return False
 return True

def main():
 verify_pins(load(OUT/'preservation_pins.json'));verify_pins(load(SRC/'manifest.json')['pins']);summary=[];stock_rows=[];trade_rows=[];trace_rows=[];state_rows=[];year_rows=[];day_rows=[];first_rows=[];partition_rows=[]
 symbols=load(SRC/'manifest.json')['symbols']
 for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']:
  admission=read(SRC/f'{book}_admissions.csv')
  for cost in ['CENTRAL','HEAVY']:
   pair=book+'_'+cost;cases={p:load(SRC/'cases'/f'{pair}_{p}.json.gz') for p in ['SYMBOL_ASC','SYMBOL_DESC']};ar,dr=cases.values();a,d=records(ar),records(dr);traces={};states={}
   for priority,r in cases.items():
    tt,ss=replay_entries(r,admission);traces[priority]={(x['symbol'],x['session']):x for x in tt};states[priority]={x['session']:x for x in ss};trace_rows.extend(dict(pair=pair,book=book,cost=cost,priority=priority,**x) for x in tt);state_rows.extend(dict(pair=pair,book=book,cost=cost,priority=priority,**x) for x in ss)
   akeys,dkeys=set(a),set(d);common=akeys&dkeys;closed_common=[k for k in common if a[k]['state']==d[k]['state']=='CLOSED'];identical=sum(same_closed(a[k],d[k]) for k in closed_common);onlya=akeys-dkeys;onlyd=dkeys-akeys
   for label,aa,dd in [('COMMON_ENTRIES',[a[k] for k in common],[d[k] for k in common]),('ASC_ONLY_ENTRIES',[a[k] for k in onlya],[]),('DESC_ONLY_ENTRIES',[],[d[k] for k in onlyd])]:
    sa,sd=stats(aa),stats(dd);partition_rows.append(dict(pair=pair,book=book,cost=cost,partition=label,ascending_entries=len(aa),descending_entries=len(dd),ascending_closed=sa['closed_trades'],descending_closed=sd['closed_trades'],ascending_closed_net=sa['closed_net'],descending_closed_net=sd['closed_net'],delta_closed_net=str(D(sd['closed_net'])-D(sa['closed_net'])),delta_open_net=str(D(sd['open_net'])-D(sa['open_net'])),ascending_fees=sa['fees'],descending_fees=sd['fees']))
   for k in sorted(akeys|dkeys,key=lambda x:(x[1],x[0])):
    aa,dd=a.get(k),d.get(k);ac=aa['closed_net'] if aa else D(0);dc=dd['closed_net'] if dd else D(0);ao=aa['open_net'] if aa else D(0);do=dd['open_net'] if dd else D(0);other=traces['SYMBOL_DESC'].get(k) if aa and not dd else traces['SYMBOL_ASC'].get(k) if dd and not aa else None
    direct_state_equal=all(states['SYMBOL_ASC'][k[1]][f]==states['SYMBOL_DESC'][k[1]][f] for f in ['cash_before_entry_phase','spendable_before_entry_phase','held_before_entry_phase'])
    trade_rows.append(dict(pair=pair,book=book,cost=cost,symbol=k[0],entry=k[1],ascending_state=aa['state'] if aa else 'NO_ENTRY',descending_state=dd['state'] if dd else 'NO_ENTRY',ascending_exit=aa['exit'] if aa else '',descending_exit=dd['exit'] if dd else '',ascending_exit_reason=aa['exit_reason'] if aa else '',descending_exit_reason=dd['exit_reason'] if dd else '',ascending_closed_net=str(ac),descending_closed_net=str(dc),delta_closed_net=str(dc-ac),ascending_open_net=str(ao),descending_open_net=str(do),delta_open_net=str(do-ao),delta_total_contribution=str(dc-ac+do-ao),common_closed_financials_exact=same_closed(aa,dd),other_case_no_entry_reason=other['outcome'] if other else '',other_case_spendable=other['spendable_before'] if other else '',other_case_slots=other['slots_before'] if other else '',other_case_held_entry=other['held_entry_session'] if other else '',same_opening_state_before_entries=direct_state_equal,standalone_trade_removal_interpretation_valid=False))
   for symbol in symbols:
    sa,sd=stats([v for k,v in a.items() if k[0]==symbol]),stats([v for k,v in d.items() if k[0]==symbol]);row=dict(pair=pair,book=book,cost=cost,symbol=symbol)
    for prefix,values in [('ascending',sa),('descending',sd)]:row.update({prefix+'_'+k:v for k,v in values.items()})
    row.update(delta_closed_net=str(D(sd['closed_net'])-D(sa['closed_net'])),delta_open_net=str(D(sd['open_net'])-D(sa['open_net'])),delta_total_contribution=str(D(sd['closed_net'])+D(sd['open_net'])-D(sa['closed_net'])-D(sa['open_net'])),small_sample_either=sa['closed_trades']<20 or sd['closed_trades']<20,selection_rule=False);stock_rows.append(row)
   am,dm={m['session']:m for m in ar['marks']},{m['session']:m for m in dr['marks']};assert set(am)==set(dm)
   for day in sorted(am):
    acase,dcase=am[day],dm[day];day_rows.append(dict(pair=pair,book=book,cost=cost,session=day,equity_gap=str(D(dcase['equity'])-D(acase['equity'])),cash_gap=str(D(dcase['cash'])-D(acase['cash'])),spendable_gap=str(D(dcase['spendable'])-D(acase['spendable'])),pending_gap=str(D(dcase['pending_cash'])-D(acase['pending_cash'])),ascending_held=sorted(acase['position_marks']),descending_held=sorted(dcase['position_marks'])))
   previous_gap=D(0)
   for y in [2024,2025,2026]:
    aend=[m for m in ar['marks'] if m['session'][:4]==str(y)][-1];dend=[m for m in dr['marks'] if m['session'][:4]==str(y)][-1];aown=[v for v in a.values() if v['state']=='CLOSED' and v['exit'][:4]==str(y)];down=[v for v in d.values() if v['state']=='CLOSED' and v['exit'][:4]==str(y)];sa,sd=stats(aown),stats(down);gap=D(dend['equity'])-D(aend['equity']);year_rows.append(dict(pair=pair,book=book,cost=cost,year=y,ascending_closed_trades=sa['closed_trades'],descending_closed_trades=sd['closed_trades'],ascending_closed_net=sa['closed_net'],descending_closed_net=sd['closed_net'],delta_closed_net=str(D(sd['closed_net'])-D(sa['closed_net'])),account_gap_end=str(gap),change_in_account_gap_during_year=str(gap-previous_gap),partial2026=y==2026));previous_gap=gap
   differences=akeys^dkeys;first=min(k[1] for k in differences) if differences else '';firstkeys=sorted(k for k in differences if k[1]==first)
   for k in firstkeys:
    for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
     tr=traces[priority][k];st=states[priority][first];rec=a.get(k) if priority=='SYMBOL_ASC' else d.get(k)
     first_rows.append(dict(pair=pair,book=book,cost=cost,first_divergence_date=first,priority=priority,symbol=k[0],**st,decision=tr['outcome'],decision_spendable_before=tr['spendable_before'],decision_slots_before=tr['slots_before'],required=tr['required_outlay'],actual_later_exit=rec['exit'] if rec else '',actual_closed_net=str(rec['closed_net']) if rec else '',same_opening_state=all(states['SYMBOL_ASC'][first][f]==states['SYMBOL_DESC'][first][f] for f in ['cash_before_entry_phase','spendable_before_entry_phase','held_before_entry_phase'])))
   astat,dstat=stats(a.values()),stats(d.values());delta_closed=D(dstat['closed_net'])-D(astat['closed_net']);delta_open=D(dstat['open_net'])-D(astat['open_net']);gap=D(dr['ending_equity'])-D(ar['ending_equity']);assert delta_closed+delta_open==gap
   owntrades=[x for x in trade_rows if x['pair']==pair];ownstocks=[x for x in stock_rows if x['pair']==pair];assert sum((D(x['delta_total_contribution']) for x in owntrades),D(0))==gap;assert sum((D(x['delta_total_contribution']) for x in ownstocks),D(0))==gap
   summary.append(dict(pair=pair,book=book,cost=cost,ascending_closed=astat['closed_trades'],descending_closed=dstat['closed_trades'],ascending_closed_net=astat['closed_net'],descending_closed_net=dstat['closed_net'],delta_closed_net=str(delta_closed),delta_open_net=str(delta_open),ending_equity_gap=str(gap),delta_gross_after_fills=str(D(dstat['gross'])-D(astat['gross'])),delta_closed_fees=str(D(dstat['fees'])-D(astat['fees'])),common_entry_count=len(common),common_closed_count=len(closed_common),common_closed_financials_exact=identical,ascending_only_entries=len(onlya),descending_only_entries=len(onlyd),first_divergence_date=first,descending_priority_is_validated_edge=False))
 for name,rows in [('pair_summary.csv',summary),('stock_contributions.csv',stock_rows),('trade_contributions.csv',trade_rows),('trade_set_partitions.csv',partition_rows),('entry_phase_trace.csv',trace_rows),('opening_account_states.csv',state_rows),('priority_gap_by_exit_year.csv',year_rows),('daily_account_gap.csv',day_rows),('first_divergence.csv',first_rows)]:csv_write(OUT/name,rows)
 heavy=[r for r in trade_rows if r['pair']=='NONPOSITIVE_RS_HEAVY'];csv_write(OUT/'heavy_candidate_trade_drivers.csv',sorted(heavy,key=lambda r:(-abs(D(r['delta_closed_net'])),r['entry'],r['symbol'])));csv_write(OUT/'heavy_candidate_stock_drivers.csv',sorted([r for r in stock_rows if r['pair']=='NONPOSITIVE_RS_HEAVY'],key=lambda r:(-abs(D(r['delta_closed_net'])),r['symbol'])))
 verify_pins(load(OUT/'preservation_pins.json'));atomic_json(OUT/'summary.json',dict(status='COMPLETE_READ_ONLY_PRIORITY_ATTRIBUTION',pairs=4,stock_rows=len(stock_rows),trade_entry_rows=len(trade_rows),entry_phase_decision_rows=len(trace_rows),opening_state_rows=len(state_rows),daily_gap_rows=len(day_rows),case_count=8,rules_changed=False,engine_rerun=False,existing_retirement_decision_unchanged=True));print(json.dumps(load(OUT/'summary.json')))
 for x in summary:print(json.dumps(x))
if __name__=='__main__':
 with localcontext(context()):main()
