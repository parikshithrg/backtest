from pathlib import Path
from tempfile import TemporaryDirectory
from decimal import Decimal as D
import unittest
from test_universe_runner import packet_fixture
from backtests.delivery_leadership_study import admission,gate_actions,outcome,outcome_stats,evaluate
from backtests.backtest_runtime import prepare_episode,run_independent
class DeliveryLeadershipTests(unittest.TestCase):
 def gate(self):return dict(source_session='2020-02-20',market_state='BULLISH',sector=dict(state='LEADING',return_mean='.1'))
 def own(self,v='.2'):return dict(episode_id='ONE',start='2020-01-23',value=v)
 def test_strict_leadership_and_matched_reference(self):
  a=admission(self.gate(),self.own(),'ONE','2020-02-20');self.assertTrue(a['setup']);self.assertTrue(a['reference'])
  b=admission(self.gate(),self.own('.1'),'ONE','2020-02-20');self.assertFalse(b['setup']);self.assertTrue(b['reference'])
 def test_unknown_stock_or_other_episode_is_not_negative_outcome(self):
  for own in [None,dict(self.own(),episode_id='OTHER')]:
   r=admission(self.gate(),own,'ONE','2020-02-20');self.assertFalse(r['reference']);self.assertEqual(r['state'],'UNKNOWN_STOCK_RETURN')
 def test_exact_previous_clock_and_prior_endpoint_required(self):
  with self.assertRaises(ValueError):admission(self.gate(),self.own(),'ONE','2020-02-21')
  with self.assertRaises(ValueError):admission(self.gate(),dict(self.own(),start='2020-02-20'),'ONE','2020-02-20')
 def test_market_and_sector_must_both_qualify(self):
  g=self.gate();g['market_state']='NOT_BULLISH';self.assertFalse(admission(g,self.own(),'ONE','2020-02-20')['setup'])
  g=self.gate();g['sector']['state']='UNKNOWN';self.assertFalse(admission(g,self.own(),'ONE','2020-02-20')['reference'])
 def test_entry_filter_never_changes_existing_exit(self):
  a=gate_actions(['BUY','EXIT',None],['a','b','c'],{'a':dict(reference=True,setup=False)},'SETUP');self.assertEqual(a,(None,'EXIT',None))
 def test_existing_exit_reasons_classified_without_net_pnl_selection(self):
  for reason,expected in [('opening_gap_target_limit','TARGET'),('intraday_target_limit','TARGET'),('pending_stop_market','STOP'),('opening_gap_stop','STOP'),('SMA_sticky_exit','TREND_EXIT')]:self.assertEqual(outcome(dict(exit=dict(reason=reason))),expected)
  with self.assertRaises(ValueError):outcome(dict(exit=dict(reason='UNSUPPORTED')))
 def test_unresolved_or_open_entries_stay_in_all_entry_denominator(self):
  t=dict(entry=dict(quantity=10,price='100',stop='95'),exit=dict(reason='intraday_target_limit'),net_pnl='90',holding_observations=3)
  r=outcome_stats([t],1);self.assertEqual(r['filled_entries'],2);self.assertEqual(D(r['target_pct_all_entries']),50);self.assertEqual(D(r['target_pct_closed_entries']),100);self.assertEqual(D(r['net_expectancy_R']),D('1.8'))
 def test_thin_adapter_matches_engine_and_actually_blocks_entries(self):
  with TemporaryDirectory() as tmp:ep=packet_fixture(Path(tmp))
  ep['episode_id']='ONE';packet=dict(symbol='ALPHA',flags=[],episodes=[ep]);config=dict(start='2000-01-01',end='2026-12-24',fast=20,slow=50,initial_cash='100000',allocation_notional='25000',stop_fraction='.05',target_fraction='.1',regime='NONE',costs=['CENTRAL'],branches=['STOP_FIRST'])
  b,a=prepare_episode(ep,config);ad={bar.session:dict(reference=True,setup=False) for bar,action in zip(b.market,a) if action=='BUY'};prepared=[(ep,b,a,ad)]
  eps,rows,_,os,_=evaluate('ALPHA',packet,prepared,config,'REFERENCE','CENTRAL');old=run_independent('ALPHA',packet,config)
  ts=eps[0]['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades']
  for t in ts:t['entry'].pop('setup_source_session');t['entry'].pop('setup_admission')
  self.assertEqual(ts,old['episodes'][0]['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades'])
  _,blocked,_,_,_=evaluate('ALPHA',packet,prepared,config,'SETUP','CENTRAL');self.assertEqual(blocked[0]['filled_entries'],0)
  self.assertEqual(rows[0]['filled_entries'],len(os))
 def test_alternate_low_present_in_only_one_episode_stays_separate(self):
  from copy import deepcopy
  with TemporaryDirectory() as tmp:ep=packet_fixture(Path(tmp))
  ep['episode_id']='ONE';second=deepcopy(ep);second['episode_id']='TWO';ep['low_variants']['ALTERNATE_LOW']={}
  config=dict(start='2000-01-01',end='2026-12-24',fast=20,slow=50,initial_cash='100000',allocation_notional='25000',stop_fraction='.05',target_fraction='.1',regime='NONE',costs=['CENTRAL'],branches=['STOP_FIRST']);prepared=[]
  for e in [ep,second]:
   b,a=prepare_episode(e,config);ad={bar.session:dict(reference=True,setup=True) for bar,action in zip(b.market,a) if action=='BUY'};prepared.append((e,b,a,ad))
  _,rs,_,_,_=evaluate('ALPHA',dict(episodes=[ep,second],flags=[]),prepared,config,'SETUP','CENTRAL')
  by={r['path']:r for r in rs};self.assertEqual(by['CENTRAL_STOP_FIRST_NATIVE']['closed_trades'],2*by['CENTRAL_STOP_FIRST_ALTERNATE_LOW']['closed_trades'])
 def test_rejected_gap_order_details_are_json_safe(self):
  import json
  with TemporaryDirectory() as tmp:ep=packet_fixture(Path(tmp))
  ep['episode_id']='ONE';config=dict(start='2000-01-01',end='2026-12-24',fast=20,slow=50,initial_cash='100000',allocation_notional='25000',stop_fraction='.05',target_fraction='.1',regime='NONE',costs=['CENTRAL'],branches=['STOP_FIRST'])
  b,a=prepare_episode(ep,config);i=next(i for i,x in enumerate(a) if x=='BUY' and b.decision_allowed[i]);v=ep['rows'][i]['native_values'];op=D(v['close'])*D('1.2');v['open']=str(op);v['high']=str(max(op,D(v['high']))*D('1.01'));b,a=prepare_episode(ep,config);ad={bar.session:dict(reference=True,setup=True) for bar,action in zip(b.market,a) if action=='BUY'}
  result=evaluate('ALPHA',dict(episodes=[ep],flags=[]),[(ep,b,a,ad)],config,'SETUP','CENTRAL');json.dumps(result);self.assertTrue(any(d['reason']=='OPENING_GAP_ALLOCATION_CAP' for d in result[-1]))
