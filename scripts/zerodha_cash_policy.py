"""Broker-guided sale-credit reuse; calendar and payout-time limits stay explicit."""
from datetime import date,timedelta
from decimal import Decimal as D
class SettlementCalendar:
 def __init__(self,record):
  self.record=record;self.holidays=set(record['settlement_holidays'])|set(record['trading_closures']);self.start=record['valid_from'];self.end=record['valid_through']
 def is_settlement_day(self,day):
  if not self.start<=day<=self.end:raise ValueError('Settlement date outside documented calendar')
  return date.fromisoformat(day).weekday()<5 and day not in self.holidays
 def next_settlement(self,day):
  d=date.fromisoformat(day)+timedelta(days=1)
  while not self.is_settlement_day(d.isoformat()):d+=timedelta(days=1)
  return d.isoformat()
 def sale_credit(self,entry_day,sale_day,entry_notional,entry_fee,gross,sale_fee):
  gross=D(gross);fee=D(sale_fee);net=gross-fee
  if net<0:raise ValueError('Negative sale proceeds')
  purchase_due=self.next_settlement(entry_day)
  if not self.is_settlement_day(sale_day):immediate=D(0);kind='SETTLEMENT_HOLIDAY_DEFERRED'
  elif sale_day==entry_day:
   immediate=min(net,D(entry_notional)+D(entry_fee));kind='INTRADAY_PRINCIPAL_NET_AVAILABLE_PROFIT_DEFERRED'
  elif sale_day<=purchase_due:immediate=D(0);kind='T1_UNSETTLED_HOLDINGS_DEFERRED'
  else:
   fraction=D('.8') if sale_day<'2024-10-07' else D(1)
   immediate=max(D(0),fraction*gross-fee);kind='SETTLED_HOLDINGS_80_PERCENT' if fraction<1 else 'SETTLED_HOLDINGS_100_PERCENT'
  deferred=net-immediate;due=self.next_settlement(sale_day) if deferred else None
  return dict(policy='ZERODHA_GUIDED_REUSE_V1',category=kind,purchase_settlement_session=purchase_due,immediate_reuse=immediate,deferred_reuse=deferred,due_session=due,total_net_proceeds=net,calendar_basis='NCL_ANNUAL_PLUS_KNOWN_AMENDMENTS_AND_TRADING_CLOSURES',payout_time_certified=False,historical_settlement_certified=False)

def capped_quantity(requested,price,budget,fee_function):
 """Whole-share maximum within entry budget, never exceeds original sizing."""
 q=requested;budget=D(budget)
 while q>0 and q*price+fee_function('buy',q,price)['total']>budget:q-=1
 return q
