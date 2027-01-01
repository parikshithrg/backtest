#!/usr/bin/env python3
"""Recompute stock PF, fees, trade accounting and new signal clocks from sources."""
from pathlib import Path
from decimal import Decimal as D,localcontext
from collections import defaultdict,Counter
from itertools import groupby
import json,gzip,csv,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import verify_pins,atomic_json
from backtests.execution_terms import context
from backtests.intraday_service import IntradayService
OUT=ROOT/'outputs/top10-marketcap-strategies-v1'
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def check_stats(row,trades):
 vals=[D(t['net_pnl']) for t in trades];gain=sum((max(v,D(0)) for v in vals),D(0));loss=sum((max(-v,D(0)) for v in vals),D(0))
 assert len(vals)==int(row['closed_trades'])
 assert sum(vals,D(0))==D(row['closed_net_pnl'])
 pf=row['individual_stock_profit_factor']
 assert (pf=='INF' if gain and not loss else pf=='' if not gain and not loss else D(pf)==gain/loss),(row['symbol'],row['strategy'],row['cost'],'PF')

def main():
 counts=Counter();manifest=load(OUT/'manifest.json');verify_pins(manifest['pins']);profile=load(ROOT/manifest['dataset_profile']);svc=IntradayService();allrows=list(csv.DictReader((OUT/'stock_wise_results.csv').open()))
 assert len(allrows)==260;assert len({(r['symbol'],r['strategy'],r['book'],r['cost']) for r in allrows})==260
 with localcontext(context()):
  for symbol in manifest['symbols']:
   d=load(OUT/'daily'/f'{symbol}.json.gz');packet=load(ROOT/profile['symbols'][symbol]['path']);eps={e['episode_id']:e for e in packet['episodes']}
   for s in d['signals']:
    assert s['source_session']<s['order_session'];counts['daily_signal_clock_checks']+=1
    if s['strategy']=='CLOSE_CHANNEL20_10':
     rows=eps[s['episode_id']]['rows'];ix=next(i for i,r in enumerate(rows) if r['session']==s['source_session']);assert rows[ix+1]['session']==s['order_session']
     assert eps[s['episode_id']]['feature_price_mode']=='KITE_ADJUSTED_CLOSE_RESEARCH_V1'
     cl=[D(r['research_price']['close']) for r in rows]
     assert ix>=20
     assert cl[ix]>max(cl[ix-20:ix]) if s['action']=='BUY' else cl[ix]<min(cl[ix-10:ix]);counts['close_channel_source_checks']+=1
   for row in d['stock_rows']:
    es=d['details'][row['strategy']+'_'+row['cost']];trades=[t for e in es if row['path'] in e['paths'] for t in e['paths'][row['path']]['trades']];check_stats(row,trades);counts['daily_stock_path_rows']+=1
    for t in trades:
     assert D(t['exit']['quantity'])*D(t['exit']['price'])-D(t['entry_notional'])==D(t['gross_pnl'])
     assert D(t['entry']['costs']['total'])+D(t['exit']['costs']['total'])==D(t['model_costs'])
     assert D(t['gross_pnl'])-D(t['model_costs'])==D(t['net_pnl'])
     assert t['entry']['signal_source_session']<t['entry']['session']<=t['exit']['session'];counts['daily_closed_trade_arithmetic']+=1
   for a in d['audits']:assert a['state']=='PASS';counts['daily_cash_path_audits']+=1
   for p in d['parity']:assert p['financial_paths_exact'];counts['sector_financial_replays']+=1
   summary=load(OUT/'intraday'/symbol/'summary.json');sessions={r['session']:r['state'] for r in map(json.loads,gzip.open(OUT/'intraday'/symbol/'sessions.jsonl.gz','rt'))};assert Counter(sessions.values())==summary['session_states']
   signals=defaultdict(list)
   for s in summary['signals']:signals[s['session']].append(s)
   for day,gg in groupby(svc.reader.rows(symbol),lambda r:r['timestamp'][:10]):
    if day not in signals:continue
    bars=list(gg);bytime={b['timestamp']:i for i,b in enumerate(bars)};upper=max(D(b['high']) for b in bars[:3]);lower=min(D(b['low']) for b in bars[:3]);cl=[D(b['close']) for b in bars]
    assert sessions[day].startswith('CONDITIONAL_')
    for s in signals[day]:
     j=bytime[s['source_bar']];assert bars[j+1]['timestamp']==s['order_bar']
     if s['strategy']=='OPENING_RANGE15':
      assert j>=3
      assert cl[j-1]<=upper<cl[j] if s['action']=='LONG' else cl[j-1]>=lower>cl[j];counts['opening_range_source_checks']+=1
     else:
      assert j>=50
      now=sum(cl[j-19:j+1])*50-sum(cl[j-49:j+1])*20;prev=sum(cl[j-20:j])*50-sum(cl[j-50:j])*20
      assert prev<=0<now if s['action']=='LONG' else prev>=0>now;counts['intraday_sma_source_checks']+=1
   trades=defaultdict(list);permissions={(s['strategy'],s['order_bar'],s['action']) for s in summary['signals']}
   with gzip.open(OUT/'intraday'/symbol/'trades.jsonl.gz','rt') as f:
    for line in f:
     t=json.loads(line);trades[t['strategy'],t['cost'],t['book']].append(t);q=D(t['quantity']);e,x=t['entry'],t['exit'];direction=1 if t['direction']=='LONG' else -1
     assert q*(D(x['price'])-D(e['price']))*direction==D(t['gross_pnl'])
     assert D(e['costs']['total'])+D(x['costs']['total'])==D(t['costs'])
     assert D(t['gross_pnl'])-D(t['costs'])==D(t['net_pnl'])
     assert (t['strategy'],e['timestamp'],t['direction']) in permissions
     assert e['signal_bar_start']<e['timestamp']<=x['timestamp'];assert x['timestamp'][11:16]<='15:10';assert e['timestamp'][:10]==x['timestamp'][:10]
     assert not t['short_gross_proceeds_spendable'];counts['intraday_closed_trade_arithmetic']+=1
   for row in summary['results']:
    ts=trades[row['strategy'],row['cost'],row['book']];check_stats(row,ts);counts['intraday_stock_rows']+=1
    if not row['unresolved_claim']:
     assert D(row['ending_cash'])==D(row['initial_cash'])+D(row['closed_net_pnl']);assert row['accounting_check']=='PASS';counts['intraday_complete_account_checks']+=1
   counts['stocks']+=1
 if (OUT/'published_stock_wise_results.csv').exists():
  published=list(csv.DictReader((OUT/'published_stock_wise_results.csv').open()));assert len(published)==260
  raw={(r['symbol'],r['strategy'],r['book'],r['cost']):r for r in allrows}
  sources={'LEADER_REFERENCE':('sector-index-sma200-v1','REFERENCE'),'SECTOR200_LEADER':('sector-index-sma200-v1','SETUP'),'POSITIVE_RS':('sector-positive-rs-backtest-v1','SETUP'),'NONPOSITIVE_RS':('sector-nonpositive-rs-backtest-v1','SETUP')}
  for r in published:
   before=raw[r['symbol'],r['strategy'],r['book'],r['cost']]
   for k in ['closed_trades','individual_stock_profit_factor','closed_net_pnl','unresolved_boundary_claims','terminal_open_entries']:assert r[k]==before[k]
   if r['strategy'] in sources:
    folder,book=sources[r['strategy']];old=load(ROOT/'outputs'/folder/'stocks'/f"{r['symbol']}.json.gz");sr=next(x for x in old['stock_rows'] if x['book']==book and x['path']==r['path']);assert r['status']==sr['status'];assert set(old['source_flags'])<=set(json.loads(r['data_flags']));counts['published_source_admission_checks']+=1
   if r['timeframe']=='5MIN':
    assessment=svc.reader.assessment(r['symbol']);flags=json.loads(r['data_flags']);assert set(assessment.get('global_flags',[]))<=set(flags);assert {f['code'] for f in assessment['known_collection_flags']}<=set(flags);counts['published_intraday_source_flag_checks']+=1
   counts['published_financial_rows_unchanged']+=1
  allslots=list(csv.DictReader((OUT/'all_ranked_slot_results.csv').open()));assert len(allslots)==286
  missing=[r for r in allslots if r['symbol']=='JIO_PLATFORMS_UNAVAILABLE'];assert len(missing)==26
  for r in missing:
   assert r['status'].startswith('EXCLUDED_NOT_IN_FROZEN');assert all(r[k]=='' for k in ['closed_trades','individual_stock_profit_factor','closed_net_pnl']);counts['missing_slots_not_zero_results']+=1
 assert counts['sector_financial_replays']==80
 verify_pins(manifest['pins']);atomic_json(OUT/'independent_verification.json',dict(status='PASS',counts=dict(counts),pins_preserved=len(manifest['pins']),second_independent_execution_engine=False,fresh_OOS=False,validated_edge=False));print(json.dumps(dict(status='PASS',**counts)))
if __name__=='__main__':main()
