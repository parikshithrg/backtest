from pathlib import Path
from copy import deepcopy
from decimal import Decimal as D
import sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from analyse_rs_priority import replay_entries,outlay,stats,same_closed

def same_day_record(second=False):
 buy=dict(symbol='A',session='2024-01-02',side='buy',quantity=1,price='890' if second else '100',costs={'total':'3'},provisional_delivery_costs={'total':'10'},same_day_fee_cash_adjustment='7')
 sell=dict(symbol='A',session='2024-01-02',side='sell',quantity=1,price='1000' if second else '110',costs={'total':'2'},reason='intraday_target_limit')
 cash='1105' if second else '1005';spend='107' if second else '897';proceeds='998' if second else '108'
 r=dict(initial_cash='1000',max_positions=2,priority='SYMBOL_ASC',locked_claims=[],fills=[buy,sell],cash_release_history=[dict(origin_session='2024-01-02',due_session='2024-01-04',amount=proceeds)],marks=[dict(session='2024-01-02',cash=cash,spendable=spend,position_marks={}),dict(session='2024-01-03',cash=cash,spendable=spend,position_marks={}),dict(session='2024-01-04',cash=cash,spendable=cash,position_marks={})],rejections=[])
 ad=[dict(order_session='2024-01-02',symbol='A',allowed=True)]
 if second:r['rejections']=[dict(session='2024-01-02',symbol='B',reason='INSUFFICIENT_SHARED_SPENDABLE_CASH',required='500',spendable='100')];ad.append(dict(order_session='2024-01-02',symbol='B',allowed=True))
 return r,ad
def held_record():
 return dict(initial_cash='1000',max_positions=1,priority='SYMBOL_ASC',locked_claims=[],fills=[dict(symbol='A',session='2024-01-02',side='buy',quantity=1,price='100',costs={'total':'3'})],cash_release_history=[],marks=[dict(session='2024-01-02',cash='897',spendable='897',position_marks={'A':{}}),dict(session='2024-01-03',cash='897',spendable='897',position_marks={'A':{}})],rejections=[])

class RecordedPriorityReplay(unittest.TestCase):
 def test_entry_reserves_provisional_not_later_actual_fee(self):
  r,ad=same_day_record();tr,ss=replay_entries(r,ad);self.assertEqual(tr[0]['required_outlay'],'110');self.assertEqual(outlay(r['fills'][0]),D(110))
 def test_same_day_correction_reconciles_recorded_end_cash(self):
  r,ad=same_day_record();tr,ss=replay_entries(r,ad);self.assertEqual(ss[1]['cash_before_entry_phase'],'1005');self.assertEqual(ss[1]['spendable_before_entry_phase'],'897')
 def test_sale_credit_releases_before_future_opening(self):
  r,ad=same_day_record();tr,ss=replay_entries(r,ad);self.assertEqual(ss[2]['spendable_before_entry_phase'],'1005');self.assertEqual(ss[2]['released_today'],'108')
 def test_intraday_sale_cannot_finance_earlier_entry(self):
  r,ad=same_day_record(True);tr,ss=replay_entries(r,ad);b=next(x for x in tr if x['symbol']=='B');self.assertFalse(b['accepted']);self.assertEqual(b['spendable_before'],'100');self.assertEqual(b['outcome'],'INSUFFICIENT_SHARED_SPENDABLE_CASH')
 def test_preexisting_holding_is_separate_from_cash_rejection(self):
  r=held_record();ad=[dict(order_session=d,symbol='A',allowed=True) for d in ['2024-01-02','2024-01-03']];tr,_=replay_entries(r,ad);self.assertEqual(tr[1]['outcome'],'ALREADY_HELD_AT_ENTRY_PHASE');self.assertEqual(tr[1]['held_entry_session'],'2024-01-02')
 def test_slots_binding_even_with_cash(self):
  r=held_record();r['rejections']=[dict(session='2024-01-02',symbol='B',reason='MAX_SHARED_POSITIONS')];ad=[dict(order_session='2024-01-02',symbol=s,allowed=True) for s in ['A','B']];tr,_=replay_entries(r,ad);self.assertEqual(tr[1]['outcome'],'MAX_SHARED_POSITIONS');self.assertEqual(tr[1]['slots_before'],1)
 def test_opening_exit_blocks_same_day_reentry(self):
  r=held_record();r['fills'].append(dict(symbol='A',session='2024-01-03',side='sell',quantity=1,price='110',costs={'total':'2'},reason='opening_gap_target_limit'));r['cash_release_history']=[dict(origin_session='2024-01-03',due_session=None,amount='108')];r['marks'][1].update(cash='1005',spendable='897',position_marks={});ad=[dict(order_session=d,symbol='A',allowed=True) for d in ['2024-01-02','2024-01-03']];tr,_=replay_entries(r,ad);self.assertEqual(tr[1]['outcome'],'OPENING_EXIT_NO_SAME_DAY_REENTRY')
 def test_missing_recorded_entry_reason_rejected(self):
  r=held_record();ad=[dict(order_session='2024-01-02',symbol=s,allowed=True) for s in ['A','B']]
  with self.assertRaises(AssertionError):replay_entries(r,ad)
 def test_false_fee_replay_cannot_silently_pass(self):
  r,ad=same_day_record();r['marks'][0]['spendable']='999'
  with self.assertRaises(AssertionError):replay_entries(r,ad)
 def test_unknown_locked_values_not_assumed_zero(self):
  r,ad=same_day_record();r['locked_claims']=[{'symbol':'X'}]
  with self.assertRaises(AssertionError):replay_entries(r,ad)
 def test_open_mark_is_separate_from_closed_net(self):
  rows=[dict(state='CLOSED',closed_net=D(90),closed_gross=D(100),closed_fees=D(10),open_net=D(0)),dict(state='OPEN',closed_net=D(0),closed_gross=D(0),closed_fees=D(0),open_net=D(-5))];r=stats(rows);self.assertEqual(r['closed_net'],'90');self.assertEqual(r['open_net'],'-5');self.assertEqual(r['closed_trades'],1)

if __name__=='__main__':unittest.main()
