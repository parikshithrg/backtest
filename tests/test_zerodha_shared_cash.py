from pathlib import Path
from datetime import date,timedelta
from decimal import Decimal as D
from copy import deepcopy
import ast,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from zerodha_cash_policy import SettlementCalendar,capped_quantity
from zerodha_shared_cash_adapter import simulate_instruments
from backtests.zerodha_delivery_costs import fill_fee
from test_shared_capital import instrument
from test_product_shared import config
C=SettlementCalendar(json.loads((ROOT/'outputs/zerodha-cash-availability-v1/settlement_calendar.json').read_text()))
def credit(entry,sale,gross='1100',fee='10',basis='1000',entryfee='5'):
 return C.sale_credit(entry,sale,D(basis),D(entryfee),D(gross),D(fee))
def stock(buy=2,exit=None,prices=None):
 v=instrument(buy_index=buy,exit_index=exit,n=12,prices=prices);old=list(v['observations'].values());days=['2024-10-'+str(d).zfill(2) for d in [7,8,9,10,11,14,15,16,17,18,21,22]];v['observations']={}
 for i,r in enumerate(old):r.update(session=days[i],dates=days);v['observations'][days[i]]=r
 return v
def run(v,mode='NOTIONAL_25K'):
 return simulate_instruments(deepcopy(v),'control','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE',start='2024-10-07',end='2024-10-22'),cost_profile=True,funding_calendar=C,allocation_mode=mode)
class CashRules(unittest.TestCase):
 def test_current_settled_holdings_full_net(self):
  x=credit('2024-10-07','2024-10-10');self.assertEqual(x['immediate_reuse'],D('1090'));self.assertEqual(x['deferred_reuse'],0)
 def test_old_eighty_percent_fee_debit(self):
  x=credit('2024-09-20','2024-10-04');self.assertEqual(x['immediate_reuse'],D('870'));self.assertEqual(x['deferred_reuse'],220);self.assertEqual(x['due_session'],'2024-10-07')
 def test_t1_sale_no_reuse(self):
  x=credit('2024-10-07','2024-10-08');self.assertEqual(x['immediate_reuse'],0);self.assertEqual(x['due_session'],'2024-10-09')
 def test_same_day_profit_only_deferred(self):
  x=credit('2024-10-07','2024-10-07');self.assertEqual(x['immediate_reuse'],D('1005'));self.assertEqual(x['deferred_reuse'],D('85'))
 def test_same_day_loss_no_deferred_profit(self):
  x=credit('2024-10-07','2024-10-07',gross='950');self.assertEqual(x['immediate_reuse'],940);self.assertEqual(x['deferred_reuse'],0)
 def test_settlement_holiday_sale_deferred(self):
  x=credit('2025-03-20','2025-04-01');self.assertEqual(x['immediate_reuse'],0);self.assertEqual(x['due_session'],'2025-04-02')
 def test_bank_holiday_extends_purchase_t1(self):
  x=credit('2025-03-28','2025-04-02');self.assertEqual(x['purchase_settlement_session'],'2025-04-02');self.assertEqual(x['immediate_reuse'],0)
 def test_september_amendments(self):
  self.assertEqual(C.next_settlement('2024-09-17'),'2024-09-19');self.assertEqual(C.next_settlement('2025-09-04'),'2025-09-09')
 def test_weekends_do_not_settle(self):self.assertEqual(C.next_settlement('2024-10-11'),'2024-10-14')
 def test_unknown_calendar_fails(self):
  with self.assertRaises(ValueError):C.next_settlement('2026-12-31')
 def test_allin_quantity_maximum(self):
  q=capped_quantity(250,D(100),D(25000),fill_fee);self.assertLess(q,250);self.assertLessEqual(q*100+fill_fee('buy',q,D(100))['total'],25000);self.assertGreater((q+1)*100+fill_fee('buy',q+1,D(100))['total'],25000)
 def test_four_slots_no_borrowing_fee_cap(self):
  r=run({s:stock() for s in 'ABCDE'},'ALL_IN_25K');self.assertEqual(len([f for f in r['fills'] if f['side']=='buy']),4);self.assertEqual(max(m['occupied_slots'] for m in r['marks']),4)
  for f in r['fills']:self.assertLessEqual(D(f['quantity'])*D(f['price'])+D(f['costs']['total']),25000)
  self.assertTrue(any(x['reason']=='MAX_SHARED_POSITIONS' for x in r['rejections']))
 def test_opening_sale_can_finance_new_open(self):
  r=run({'A':stock(exit=5),**{s:stock() for s in 'BCD'},'E':stock(buy=5)},'ALL_IN_25K');self.assertIn(('E','2024-10-14'),[(f['symbol'],f['session']) for f in r['fills'] if f['side']=='buy'])
 def test_later_intraday_sale_cannot_finance_open(self):
  v=stock();v['observations']['2024-10-14']['values'].update(high='115');r=run({'A':v,**{s:stock() for s in 'BCD'},'E':stock(buy=5)},'ALL_IN_25K');self.assertNotIn('E',[f['symbol'] for f in r['fills'] if f['side']=='buy'])
 def test_same_day_reclassification_cash_replay(self):
  v=stock();v['observations']['2024-10-09']['values'].update(high='115');r=run({'A':v});self.assertEqual(len(r['trades']),1);self.assertEqual(r['trades'][0]['entry']['costs']['classification'],'INTRADAY_NETTED');self.assertEqual(r['accounting_check'],'PASS')
 def test_original_function_derivation(self):
  p=ROOT/'scripts';old=(p/'verified_shared_fee_adapter.py').read_text();new=(p/'zerodha_shared_cash_adapter.py').read_text();changes=json.loads((ROOT/'outputs/zerodha-cash-availability-v1/adapter_derivation.json').read_text())
  for a,b in reversed(changes):self.assertEqual(new.count(b),1);new=new.replace(b,a)
  f=lambda s:ast.dump(next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name=='simulate_instruments'),include_attributes=False)
  self.assertEqual(f(old),f(new))
if __name__=='__main__':unittest.main()
