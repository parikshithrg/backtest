#!/usr/bin/env python3
"""Two unchanged admission books; verified fees and one genuinely shared account."""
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
from verified_shared_fee_adapter import simulate_instruments
OUT=ROOT/'outputs/nonpositive-rs-shared-capital-v1'
SOURCE=ROOT/'outputs/sector-nonpositive-rs-backtest-v1'
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def pct(change,initial='100000'):return str(D(change)/D(initial)*100)
def decision(cases,pairs):
 # Administrative research triage, not a calibrated significance test.
 unpriceable=any(int(r['locked_claims']) or int(r['final_stale_active_marks']) for r in cases)
 if unpriceable:return 'PAUSE_UNPRICEABLE_NOT_DEPLOYABLE'
 candidate=[r for r in cases if r['book']=='NONPOSITIVE_RS']
 if any(D(r['full_reference_account_change'])<=0 or D(r['recent_reference_account_change'])<=0 for r in candidate):return 'RETIRE_SETUP_CANDIDATE'
 if any(D(r['recent_incremental_reference_change'])<=0 or D(r['candidate_drawdown_pct'])>D(r['comparator_drawdown_pct']) for r in pairs):return 'RETIRE_RS_GATE'
 if any(int(r['recent_closed_trades'])<20 or int(r['recent_active_closed_years'])<2 for r in candidate):return 'PAUSE_SAMPLE_LIMITED'
 return 'CONTINUE_TO_FUTURE_PROTOCOL_DESIGN_ONLY'

def score(book,cost,priority,result):
 marks=result['marks'];prior=[m for m in marks if m['session']<='2023-12-31'];base=D(prior[-1]['equity']) if prior else D('100000');end=D(result['ending_equity']);initial=D('100000');recent=[t for t in result['trades'] if t['exit']['session']>='2024-01-01'];fees=sum((D(f['costs']['total']) for f in result['fills']),D(0));closed=sum((D(t['net_pnl']) for t in result['trades']),D(0));rejections=Counter(x['reason'] for x in result['rejections']);last=marks[-1]
 return dict(case=f'{book}_{cost}_{priority}',book=book,cost=cost,priority=priority,initial_cash='100000',last_observation=last['session'],closed_trades=len(result['trades']),closed_net_profit_INR=str(closed),fill_costs_INR=str(fees),ending_cash=last['cash'],ending_spendable=last['spendable'],ending_pending_cash=last['pending_cash'],ending_active_mark=last['active_mark'],ending_locked_claim_mark=last['locked_claim_mark'],ending_reference_equity=str(end),full_reference_account_change=str(end-initial),full_reference_return_pct=pct(end-initial),earlier_reference_account_change=str(base-initial),recent_start_reference_equity=str(base),recent_reference_account_change=str(end-base),recent_return_on_start_reference_pct=str((end/base-1)*100),max_drawdown_pct_reference=result['max_drawdown_pct'],locked_claims=len(result['locked_claims']),ending_positions=len(result['ending_positions']),ending_active_positions=sum(not p.get('frozen') for p in result['ending_positions'].values()),final_stale_active_marks=len(last['stale_active_mark_symbols']),recent_closed_trades=len(recent),recent_closed_net_profit_INR=str(sum((D(t['net_pnl']) for t in recent),D(0))),recent_active_closed_years=len({t['exit']['session'][:4] for t in recent}),max_occupied_slots=max(m['occupied_slots'] for m in marks),mean_occupied_slots=str(sum((D(m['occupied_slots']) for m in marks),D(0))/len(marks)),mean_invested_mark_fraction=str(sum(((D(m['active_mark'])+D(m['locked_claim_mark']))/D(m['equity']) for m in marks),D(0))/len(marks)),capital_rejections=sum(rejections[k] for k in ['MAX_SHARED_POSITIONS','INSUFFICIENT_SHARED_SPENDABLE_CASH']),rejections=dict(rejections),reference_mark_is_certified_economic_value=False,model_accounting_check=result['accounting_check'])

def task(book):
 manifest=load(SOURCE/'manifest.json');profile=load(ROOT/manifest['profile']);config=dict(manifest['policy']['config']);config.update(mode='SHARED',max_positions=4,priority='SYMBOL_ASC');instruments={};source_info={};admissions=[]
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
 for cost in ['CENTRAL','HEAVY']:
  for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
   key=f'{book}_{cost}_{priority}';result=simulate_instruments(instruments,'control',cost,'STOP_FIRST',priority,config=config,cost_profile=True);result.update(research_book=book,verified_fee_profile='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1',historical_fees_certified=False,admission_source='EXACT_SAVED_PRE_ENTRY_FLAGS',all500_universe=True,parameter_search=False)
   gzip_write(OUT/'cases'/f'{key}.json.gz',result);s=score(book,cost,priority,result);summaries.append(s)
   stats={r['symbol']:r for r in result['stock_metrics']}
   for symbol in manifest['symbols']:
    original=next(r for r in source_info[symbol]['stock_rows'] if r['book']==('SETUP' if book=='NONPOSITIVE_RS' else 'REFERENCE') and r['path']==cost+'_STOP_FIRST_NATIVE');own=[t for t in result['trades'] if t['symbol']==symbol];p=result['ending_positions'].get(symbol)
    r=dict(symbol=symbol,case=key,book=book,cost=cost,priority=priority,**trade_stats(own),source_status=original['status'],source_flags=source_info[symbol]['source_flags'],sector_index=source_info[symbol]['sector_index'] or '',ending_position=bool(p),ending_locked_claim=bool(p and p.get('frozen')),ending_units=p['quantity'] if p else 0,ending_reference_mark=stats.get(symbol,{}).get('ending_position_mark','0'),small_sample=len(own)<20,opportunity_count=sum(a['symbol']==symbol and a['allowed'] for a in admissions),entry_count=sum(f['symbol']==symbol and f['side']=='buy' for f in result['fills']),rejections=stats.get(symbol,{}).get('rejections',{}),no_individual_stock_edge_claim=True)
    stockrows.append(r)
    for year in range(2000,2027):
     tt=[t for t in own if t['exit']['session'][:4]==str(year)];yearrows.append(dict(symbol=symbol,case=key,book=book,cost=cost,priority=priority,year=year,scope='EXIT_YEAR_CLOSED_NET_NOT_MTM_RETURN',**trade_stats(tt),small_sample=len(tt)<20,full_account_ending_locked_claim=r['ending_locked_claim'],full_account_ending_position=r['ending_position'],source_status=original['status']))
   print(key,'complete',len(result['trades']),'closed;',len(result['locked_claims']),'locked',flush=True)
 return summaries,stockrows,yearrows

def main():
 outplan=load(OUT/'analysis_plan.json');source=load(SOURCE/'manifest.json');profile=load(ROOT/source['profile']);pins=load(OUT/'preservation_pins.json');pins.update(load(ROOT/'outputs/top10-marketcap-strategies-v1/manifest.json')['pins'])
 for p in [Path(__file__).resolve(),ROOT/'scripts/verified_shared_fee_adapter.py',ROOT/'tests/test_rs_shared_capital.py',OUT/'adapter_derivation.json',ROOT/'docs/RS_SHARED_CAPITAL_CONTRACT.md']:pins[str(p)]=sha(p)
 for symbol in source['symbols']:
  for p in [SOURCE/'stocks'/f'{symbol}.json.gz',ROOT/profile['symbols'][symbol]['path']]:pins[str(p)]=sha(p)
 verify_pins(pins);manifest=dict(schema='UNCHANGED_RS_SHARED_RUN_V1',plan=outplan,symbols=source['symbols'],source_profile=source['profile'],pins=pins,cases=8,workers=2);assert not (OUT/'manifest.json').exists(),'Preserve prior attempt';atomic_json(OUT/'manifest.json',manifest);start=time.monotonic()
 with ProcessPoolExecutor(max_workers=2,mp_context=multiprocessing.get_context('fork')) as pool:
  fs=[pool.submit(task,book) for book in ['SECTOR200_LEADER','NONPOSITIVE_RS']];results=[f.result() for f in as_completed(fs)]
 cases=[r for ss,_,_ in results for r in ss];stocks=[r for _,rr,_ in results for r in rr];years=[r for _,_,yy in results for r in yy];pairs=[]
 for cost in ['CENTRAL','HEAVY']:
  for priority in ['SYMBOL_ASC','SYMBOL_DESC']:
   c=next(r for r in cases if (r['book'],r['cost'],r['priority'])==('NONPOSITIVE_RS',cost,priority));b=next(r for r in cases if (r['book'],r['cost'],r['priority'])==('SECTOR200_LEADER',cost,priority));pairs.append(dict(cost=cost,priority=priority,candidate_case=c['case'],comparator_case=b['case'],recent_incremental_reference_change=str(D(c['recent_reference_account_change'])-D(b['recent_reference_account_change'])),full_incremental_reference_change=str(D(c['full_reference_account_change'])-D(b['full_reference_account_change'])),candidate_drawdown_pct=c['max_drawdown_pct_reference'],comparator_drawdown_pct=b['max_drawdown_pct_reference'],candidate_locked_claims=c['locked_claims'],comparator_locked_claims=b['locked_claims'],comparison_economic_value_certified=False))
 state=decision(cases,pairs);csv_write(OUT/'portfolio_cases.csv',cases);csv_write(OUT/'paired_comparisons.csv',pairs);csv_write(OUT/'stock_results.csv',stocks);csv_write(OUT/'stock_year_results.csv',years);verify_pins(pins);atomic_json(OUT/'summary.json',dict(status='COMPLETE_CONDITIONAL_RESEARCH',decision=state,cases=8,stock_rows=len(stocks),stock_year_rows=len(years),elapsed_seconds=round(time.monotonic()-start,1),rules_unchanged=True,frontend_changed=False,validated_edge=False,prospective_active=False));print(json.dumps(load(OUT/'summary.json')),flush=True)
if __name__=='__main__':
 with localcontext(context()):main()
