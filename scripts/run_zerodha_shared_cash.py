#!/usr/bin/env python3
"""Separate2024flat account; unchanged admissions and shared execution."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor,as_completed
import sys,json,gzip,multiprocessing,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'));sys.path.insert(0,str(ROOT/'scripts'))
from backtests.backtest_service import sha,atomic_json,gzip_write,csv_write,verify_pins,digest
from backtests.product_shared import build_instruments
from backtests.individual_pf import trade_stats
from backtests.execution_terms import context
from zerodha_shared_cash_adapter import simulate_instruments
from zerodha_cash_policy import SettlementCalendar
from run_nonpositive_shared import score,decision
OUT=ROOT/'outputs/zerodha-cash-availability-v1'
SOURCE=ROOT/'outputs/sector-nonpositive-rs-backtest-v1'
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())

def task(book):
 manifest=load(SOURCE/'manifest.json');profile=load(ROOT/manifest['profile']);config=dict(manifest['policy']['config']);config.update(mode='SHARED',max_positions=4,priority='SYMBOL_ASC',start='2024-01-01');instruments={};source_info={};admissions=[]
 for index,symbol in enumerate(manifest['symbols'],1):
  entry=profile['symbols'][symbol];p=ROOT/entry['path'];assert sha(p)==entry['sha256'];packet=load(p);saved=load(SOURCE/'stocks'/f'{symbol}.json.gz');source_info[symbol]=saved
  built=build_instruments({symbol:packet},config,None)
  # Keep saved compact reporting metadata, not full old multi-path results.
  source_info[symbol]={k:saved[k] for k in ['symbol','sector_index','industry','source_flags','stock_rows']}
  if symbol in built:
   instrument=built[symbol];gates={(g['episode_id'],g['order_session']):g for g in saved['signals']}
   for day,row in instrument['observations'].items():
    if row['action']!='BUY':continue
    g=gates[row['episode_id'],day];assert g['engine_decision_allowed'];assert g['source_session']==row['dates'][row['index']-1];assert g['source_session']<day
    allowed=g['setup'] if book=='NONPOSITIVE_RS' else g['reference']
    admissions.append(dict(symbol=symbol,episode_id=row['episode_id'],order_session=day,source_session=g['source_session'],book=book,allowed=allowed,comparator=g['reference'],candidate=g['setup'],source_reason=g['reason'],source_state=g['state'],rs_class=g['rs_class']))
    if not allowed:row['action']=None
   instruments[symbol]=instrument
  if index%100==0:print(book,'prepared',index,'/500',flush=True)
 csv_write(OUT/f'{book}_admissions.csv',admissions);summaries=[];stockrows=[];yearrows=[]
 calendar=SettlementCalendar(load(OUT/'settlement_calendar.json'))
 for allocation in ['NOTIONAL_25K','ALL_IN_25K']:
  for cost in ['CENTRAL','HEAVY']:
   for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
    key=f'{allocation}_{book}_{cost}_{priority}';result=simulate_instruments(instruments,'control',cost,'STOP_FIRST',priority,config=config,cost_profile=True,funding_calendar=calendar,allocation_mode=allocation);result.update(research_book=book,verified_fee_profile='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1',historical_fees_certified=False,admission_source='EXACT_SAVED_PRE_ENTRY_FLAGS',all500_universe=True,parameter_search=False,legacy_scenario_credit_delay_ignored=True)
    gzip_write(OUT/'cases'/f'{key}.json.gz',result);s=score(book,cost,priority,result);s.update(case=key,allocation_mode=allocation);summaries.append(s)
    stats={r['symbol']:r for r in result['stock_metrics']}
    for symbol in manifest['symbols']:
     original=next(r for r in source_info[symbol]['stock_rows'] if r['book']==('SETUP' if book=='NONPOSITIVE_RS' else 'REFERENCE') and r['path']==cost+'_STOP_FIRST_NATIVE');own=[t for t in result['trades'] if t['symbol']==symbol];p=result['ending_positions'].get(symbol)
     r=dict(symbol=symbol,case=key,allocation_mode=allocation,book=book,cost=cost,priority=priority,**trade_stats(own),source_status=original['status'],source_flags=source_info[symbol]['source_flags'],sector_index=source_info[symbol]['sector_index'] or '',ending_position=bool(p),ending_locked_claim=bool(p and p.get('frozen')),ending_units=p['quantity'] if p else 0,ending_reference_mark=stats.get(symbol,{}).get('ending_position_mark','0'),small_sample=len(own)<20,opportunity_count=sum(a['symbol']==symbol and a['allowed'] for a in admissions),entry_count=sum(f['symbol']==symbol and f['side']=='buy' for f in result['fills']),rejections=stats.get(symbol,{}).get('rejections',{}),no_individual_stock_edge_claim=True)
     stockrows.append(r)
     for year in range(2024,2027):
      tt=[t for t in own if t['exit']['session'][:4]==str(year)];yearrows.append(dict(symbol=symbol,case=key,allocation_mode=allocation,book=book,cost=cost,priority=priority,year=year,scope='EXIT_YEAR_CLOSED_NET_NOT_MTM_RETURN',**trade_stats(tt),small_sample=len(tt)<20,full_account_ending_locked_claim=r['ending_locked_claim'],full_account_ending_position=r['ending_position'],source_status=original['status']))
    print(key,'complete',len(result['trades']),'closed;',len(result['locked_claims']),'locked',flush=True)
 return summaries,stockrows,yearrows

def main():
 pins=load(OUT/'preservation_pins.json');source=load(SOURCE/'manifest.json')
 for path in ['scripts/run_zerodha_shared_cash.py','scripts/zerodha_shared_cash_adapter.py','scripts/zerodha_cash_policy.py','tests/test_zerodha_shared_cash.py']:
  p=ROOT/path;pins[str(p)]=sha(p)
 for p in [OUT/'analysis_plan.json',OUT/'settlement_calendar.json',OUT/'sources/source_register.json',OUT/'adapter_derivation.json']:pins[str(p)]=sha(p)
 verify_pins(pins);assert not (OUT/'manifest.json').exists(),'Preserve prior attempts';atomic_json(OUT/'manifest.json',dict(schema='ZERODHA_CASH_RERUN_V1',pins=pins,symbols=source['symbols'],cases=16,workers=2));start=time.monotonic()
 with ProcessPoolExecutor(max_workers=2,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(task,book) for book in ['NONPOSITIVE_RS','SECTOR200_LEADER']];results=[f.result() for f in as_completed(fs)]
 cases=[r for ss,_,_ in results for r in ss];stocks=[r for _,rr,_ in results for r in rr];years=[r for _,_,yy in results for r in yy];pairs=[];decisions={}
 for allocation in ['NOTIONAL_25K','ALL_IN_25K']:
  cc=[r for r in cases if r['allocation_mode']==allocation];pp=[]
  for cost in ['CENTRAL','HEAVY']:
   for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
    c=next(r for r in cc if (r['book'],r['cost'],r['priority'])==('NONPOSITIVE_RS',cost,priority));b=next(r for r in cc if (r['book'],r['cost'],r['priority'])==('SECTOR200_LEADER',cost,priority))
    pp.append(dict(allocation_mode=allocation,cost=cost,priority=priority,candidate_case=c['case'],comparator_case=b['case'],recent_incremental_reference_change=str(D(c['recent_reference_account_change'])-D(b['recent_reference_account_change'])),candidate_drawdown_pct=c['max_drawdown_pct_reference'],comparator_drawdown_pct=b['max_drawdown_pct_reference']))
  decisions[allocation]=decision(cc,pp);pairs+=pp
 csv_write(OUT/'portfolio_cases.csv',cases);csv_write(OUT/'paired_comparisons.csv',pairs);csv_write(OUT/'stock_results.csv',stocks);csv_write(OUT/'stock_year_results.csv',years);verify_pins(pins)
 atomic_json(OUT/'summary.json',dict(status='COMPLETE_CONDITIONAL_RESEARCH',decisions=decisions,cases=16,stock_rows=len(stocks),stock_year_rows=len(years),elapsed_seconds=round(time.monotonic()-start,1),strategy_rules_unchanged=True,optional_allin_case_sizing_changed_only=True,cash_policy_corrected=True,validated_edge=False,prospective_active=False))
 print(json.dumps(load(OUT/'summary.json')),flush=True)
if __name__=='__main__':
 with localcontext(context()):main()
