"""Synthetic scenario arithmetic and delivery-state invariants, not strategy tests."""
from datetime import date,timedelta
from decimal import Decimal as D,localcontext,Inexact,Rounded
from copy import deepcopy
import unittest
from backtests.execution_scenarios import (SCENARIOS,modeled_price,modeled_cost,credit_record,
    capacity_proxy,SyntheticDeliveryLedger,ObservedSessions)

REF=[dict(source_sha256='a'*64,locator='synthetic known-rule fixture')]
def terms():
 base=dict(kind='COST_COMPONENT',component='STT',state='SOURCE_SUPPORTED_REFERENCE',scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY',basis='TURNOVER',sides=['buy','sell'],references=REF)
 return [dict(base,id='old',valid_from='2007-01-01',valid_through='2012-06-30',rate_fraction='.00125'),dict(base,id='new',valid_from='2012-07-01',valid_through='2019-12-31',rate_fraction='.001'),dict(base,id='broker',component='BROKERAGE',scope='ZERODHA_RETAIL_INDIVIDUAL_EQUITY_ACTUAL_DELIVERY',valid_from='2015-12-01',valid_through='2019-12-31',rate_fraction='0')]
DATES=[(date(2019,1,1)+timedelta(days=i)).isoformat() for i in range(30)]
class ExecutionScenarioTests(unittest.TestCase):
 def book(self,s=0,cash='2000'):return SyntheticDeliveryLedger(DATES,SCENARIOS[s],terms(),cash)
 def buy(self,b,q=10):return b.buy('100',q,prior_volume='100000',prior_session=DATES[b.i-1])
 def exit(self,b,p='110'):return b.exit(p,prior_volume='100000',prior_session=DATES[b.i-1])
 def advance(self,b,i):
  while b.i<i:b.advance(b.i+1)
 def test_manual_oracle_three_scenarios(self):
  for s,expected in zip(SCENARIOS,[('100.05','109.90','7.35','91.15'),('100.10','109.85','12.60','84.90'),('100.25','109.70','23.10','71.40')]):
   with self.subTest(s=s['id']):
    buy=modeled_price('100','buy',s);sell=modeled_price('110','sell',s)
    a=modeled_cost(terms(),'2019-01-01','buy',10,buy,s);b=modeled_cost(terms(),'2019-01-20','sell',10,sell,s)
    fees=a['total_modeled_charge']+b['total_modeled_charge'];net=10*(sell-buy)-fees
    self.assertEqual((buy,sell,fees,net),tuple(map(D,expected)))
 def test_older_stt_and_unknown_brokerage(self):
  s=SCENARIOS[0];a=modeled_cost(terms(),'2012-06-30','buy',10,D('100.05'),s);b=modeled_cost(terms(),'2012-06-30','sell',10,D('109.90'),s)
  self.assertEqual(D('98.5')-a['total_modeled_charge']-b['total_modeled_charge'],D('90.63'));self.assertNotIn('BROKERAGE',a['known_reference_components']);self.assertIn('BROKERAGE',a['unresolved_historical_components'])
 def test_known_zero_brokerage_not_zero_other_costs(self):
  q=modeled_cost(terms(),'2019-01-01','buy',1,100,SCENARIOS[0]);self.assertEqual(q['known_reference_components']['BROKERAGE'],D(0));self.assertGreater(q['residual_reserve'],0);self.assertFalse(q['historical_all_in_certified'])
 def test_stock_pending_and_same_day_sales(self):
  b=self.book();self.advance(b,1);self.buy(b)
  self.assertEqual(b.sellable(),0);self.assertEqual(self.exit(b)['reason'],'PENDING_STOCK_OR_BONUS_UNITS')
  self.advance(b,3);self.assertEqual(self.exit(b)['status'],'REJECTED');self.advance(b,4);self.assertEqual(self.exit(b)['side'],'sell')
 def test_cash_pending_release_and_no_borrowing(self):
  b=self.book(cash='1004');self.advance(b,1);self.buy(b);self.advance(b,4);self.exit(b)
  self.advance(b,5);self.assertGreater(b.cash,1004);self.assertEqual(b.spendable,0);self.assertEqual(self.buy(b)['reason'],'INSUFFICIENT_SPENDABLE_CASH')
  self.advance(b,7);self.assertEqual(b.cash,b.spendable);self.assertEqual(self.buy(b)['side'],'buy')
 def test_no_same_session_reentry(self):
  b=self.book();self.advance(b,1);self.buy(b);self.advance(b,4);self.exit(b)
  self.assertEqual(self.buy(b)['reason'],'NO_SAME_SESSION_REENTRY')
 def test_bonus_pending_separate_from_original_stock(self):
  b=self.book();self.advance(b,1);self.buy(b)
  e=dict(event_id='bonus',effective_on=DATES[2],new_units_per_old_unit=dict(numerator=2,denominator=1))
  b.advance(2,bonuses=[e]);self.assertEqual(b.units(),20);self.assertEqual(b.sellable(),0)
  self.advance(b,4);self.assertEqual(b.sellable(),10);self.assertEqual(b.mark(50)['pending_units'],10);self.assertEqual(self.exit(b)['reason'],'PENDING_STOCK_OR_BONUS_UNITS')
  self.advance(b,5);self.assertEqual(b.sellable(),20);self.assertEqual(self.exit(b)['quantity'],20)
 def test_failed_event_batch_atomic_including_due_cash(self):
  b=self.book();self.advance(b,1);self.buy(b);self.advance(b,4);self.exit(b);self.advance(b,6)
  e=dict(event_id='b',effective_on=DATES[7],new_units_per_old_unit=dict(numerator=2,denominator=1))
  before=(b.i,b.cash,b.spendable,deepcopy(b.lots),deepcopy(b.cash_claims),list(b.events),set(b.seen_events))
  with self.assertRaises(ValueError):b.advance(7,bonuses=[e,e])
  self.assertEqual(before,(b.i,b.cash,b.spendable,b.lots,b.cash_claims,b.events,b.seen_events));b.advance(7);self.assertEqual(b.spendable,b.cash)
 def test_capacity_no_resize_or_future_volume(self):
  b=self.book();self.advance(b,1);self.assertEqual(b.buy(100,2,prior_volume=1000,prior_session=DATES[0])['reason'],'PRIOR_VOLUME_PROXY_CAP');self.assertEqual(b.units(),0)
  with self.assertRaises(ValueError):b.buy(100,1,prior_volume=100000,prior_session=DATES[1])
 def test_credit_outside_horizon_has_no_invented_date(self):
  q=credit_record(DATES,29,SCENARIOS[2]);self.assertEqual(q['due_source_observed_index'],39);self.assertIsNone(q['due_session']);self.assertFalse(q['historical_settlement_certified'])
 def test_invalid_clock_scenario_and_origin_refused(self):
  for ss in [[],['2019-01-02','2019-01-01'],['2019-01-01','2019-01-01']]:
   with self.assertRaises(ValueError):credit_record(ss,0,SCENARIOS[0])
  with self.assertRaises(ValueError):modeled_price(100,'buy',dict(SCENARIOS[0],reserve='0'))
  with self.assertRaises(ValueError):SyntheticDeliveryLedger(DATES,SCENARIOS[0],terms(),1000,data_origin='historical')
 def test_skip_or_replay_observed_step_refused(self):
  b=self.book()
  with self.assertRaises(ValueError):b.advance(1)
  b.advance(0)
  with self.assertRaises(ValueError):b.advance(0)
 def test_fixed_context_and_nonfinite_refusal(self):
  expected=modeled_cost(terms(),'2019-01-01','buy',10,modeled_price(100,'buy',SCENARIOS[0]),SCENARIOS[0])
  with localcontext() as ctx:
   ctx.prec=2;ctx.Emin=0;ctx.Emax=0;ctx.traps[Inexact]=True;ctx.traps[Rounded]=True
   self.assertEqual(modeled_cost(terms(),'2019-01-01','buy',10,modeled_price(100,'buy',SCENARIOS[0]),SCENARIOS[0]),expected)
  for x in ['NaN','Infinity','-1']:
   with self.assertRaises(ValueError):modeled_price(x,'buy',SCENARIOS[0])
 def test_capacity_whole_positive_proxy(self):
  self.assertEqual(capacity_proxy(1999),1);self.assertEqual(capacity_proxy(0),0)
  with self.assertRaises(ValueError):capacity_proxy('1.5')
 def test_no_historical_source_gap_defaults(self):
  with self.assertRaises(ValueError):modeled_cost(terms(),'2006-12-31','buy',1,100,SCENARIOS[0])
 def test_price_is_adverse_and_not_analytical_index(self):
  for s in SCENARIOS:self.assertGreaterEqual(modeled_price(100,'buy',s),D(100));self.assertLessEqual(modeled_price(100,'sell',s),D(100))

if __name__=='__main__':unittest.main()
