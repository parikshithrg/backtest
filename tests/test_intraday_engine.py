import json,unittest
from copy import deepcopy
from datetime import datetime,timedelta
from decimal import Decimal as D
from pathlib import Path
from backtests.intraday_engine import normalize,parse_session,basis_gate,crossover_actions,Book,market_price
from backtests.intraday_costs import fill_cost
ROOT=Path(__file__).resolve().parents[1]
ANCHOR=json.loads((ROOT/'config/intraday_cost_anchor_v1.json').read_text())

def candles(direction='LONG',day='2026-12-01'):
 first=datetime.fromisoformat(day+'T09:15:00+05:30');rows=[]
 for i in range(75):
  close='100'
  if i==49:close='90' if direction=='LONG' else '110'
  if i==50:close='120' if direction=='LONG' else '80'
  op='80' if direction=='SHORT' and i>=51 else '100'
  if direction=='SHORT' and i>=51:close='80'
  rows.append(dict(timestamp=(first+timedelta(minutes=5*i)).isoformat(),open=op,high=str(max(D(close),D(op))+D('.5')),low=str(min(D(close),D(op))-D('.5')),close=close,volume='1000000',source_task_id='1',source_row_number=str(i),window_id='W1'))
 return rows

class IntradayTests(unittest.TestCase):
 def runbook(self,rows,book='LONG_SHORT',branch='STOP_FIRST',config=None):
  c=normalize(config or {});bars=parse_session(rows);b=Book(book,branch,c,ANCHOR);trades=[];b.run_day(bars,crossover_actions(bars,c),trades.append);return b,trades
 def test_default_long_next_bar_and_flatten_accounting(self):
  b,trades=self.runbook(candles(),book='LONG_ONLY');self.assertTrue(trades);t=trades[0]
  self.assertEqual(t['direction'],'LONG');self.assertEqual(t['entry']['timestamp'][11:16],'13:30');self.assertEqual(t['entry']['signal_bar_start'][11:16],'13:25');self.assertEqual(t['exit']['timestamp'][11:16],'15:10');self.assertEqual(t['exit']['reason'],'SCHEDULED_MANUAL_FLATTEN')
  self.assertEqual(b.cash,D('100000')+sum(D(t['net_pnl']) for t in trades));self.assertEqual(b.stats()['accounting_check'],'PASS')
 def test_short_cash_and_side_charges(self):
  b,trades=self.runbook(candles('SHORT'),book='SHORT_ONLY');t=trades[0];self.assertEqual(t['entry']['side'],'sell');self.assertEqual(t['exit']['side'],'buy');self.assertGreater(D(t['entry']['costs']['components']['stt']),0);self.assertEqual(t['entry']['costs']['components']['stamp'],'0');self.assertGreater(D(t['exit']['costs']['components']['stamp']),0);self.assertFalse(t['short_gross_proceeds_spendable']);self.assertEqual(b.stats()['accounting_check'],'PASS')
 def test_ambiguity_long_and_short_is_not_favorably_hidden(self):
  for direction,book in [('LONG','LONG_ONLY'),('SHORT','SHORT_ONLY')]:
   r=candles(direction);r[51].update(high='120',low='60')
   a,ta=self.runbook(r,book,'STOP_FIRST');b,tb=self.runbook(r,book,'TARGET_FIRST')
   self.assertEqual(ta[0]['exit']['reason'],'INTRABAR_STOP');self.assertEqual(tb[0]['exit']['reason'],'INTRABAR_TARGET_LIMIT');self.assertGreater(D(tb[0]['net_pnl']),D(ta[0]['net_pnl']));self.assertGreater(a.counts['ambiguous'],0)
 def test_open_gap_stop_is_not_a_guaranteed_five_percent_loss(self):
  r=candles();r[52].update(open='80',low='79',close='80',high='81');b,t=self.runbook(r,'LONG_ONLY');self.assertEqual(t[0]['exit']['reason'],'OPEN_GAP_STOP');self.assertLess(D(t[0]['net_pnl']),-D(t[0]['entry']['price'])*t[0]['quantity']*D('.05'))
 def test_target_exact_touch_does_not_assume_limit_fill(self):
  r=candles();r[52]['high']='110.15';b,t=self.runbook(r,'LONG_ONLY');self.assertNotEqual(t[0]['exit']['reason'],'INTRABAR_TARGET_LIMIT')
 def test_no_fill_from_zero_or_flat_bars_and_unresolved_account_locks(self):
  r=candles();r[71].update(open='100',high='100',low='100',close='100',volume='0');b,trades=self.runbook(r,'LONG_ONLY');self.assertIsNotNone(b.locked);self.assertEqual(trades,[]);cash=b.cash
  other=parse_session(candles(day='2026-12-02'));b.run_day(other,crossover_actions(other,b.c),trades.append);self.assertEqual(b.cash,cash);self.assertEqual(trades,[]);self.assertIsNone(b.stats()['ending_equity'])
 def test_short_proceeds_do_not_increase_spendable_cash(self):
  r=candles('SHORT');r[71].update(open='80',high='80',low='80',close='80',volume='0');b,trades=self.runbook(r,'SHORT_ONLY');self.assertIsNotNone(b.locked)
  e=b.locked['entry'];self.assertEqual(b.cash,D('100000')-D(e['price'])*e['quantity']-D(e['costs']['total']));self.assertLess(b.cash,D('100000'));self.assertEqual(trades,[])
 def test_unfilled_stop_remains_pending_before_later_target(self):
  r=candles();r[52].update(open='90',high='90',low='90',close='90',volume='0');r[53].update(open='115',high='116',low='114',close='115');b,t=self.runbook(r,'LONG_ONLY');self.assertEqual(t[0]['exit']['reason'],'PENDING_OPEN_GAP_STOP');self.assertEqual(t[0]['exit']['quote'],'115')
 def test_previous_volume_only_and_budget_gap_rejection(self):
  r=candles();r[50]['volume']='1';b,t=self.runbook(r,'LONG_ONLY');self.assertEqual(t,[]);self.assertGreater(b.rejections['PRIOR_BAR_VOLUME_CAP'],0)
  r=candles();r[51].update(open='200',high='201',low='199',close='200');b,t=self.runbook(r,'LONG_ONLY');self.assertEqual(t,[]);self.assertGreater(b.rejections['ENTRY_GAP_AND_FEES_EXCEED_BUDGET'],0)
 def test_signal_prefix_and_daily_reset(self):
  c=normalize({});r=candles();a=crossover_actions(parse_session(r),c);changed=deepcopy(r);changed[60]['close']='10000';changed[60]['high']='10001';other=crossover_actions(parse_session(changed),c);self.assertEqual(a[:61],other[:61]);self.assertEqual(a[:51],[None]*51)
  flat=candles()
  for row in flat:row.update(close='100',high='100.5',low='99.5')
  self.assertEqual(crossover_actions(parse_session(flat),c),[None]*75)
 def test_bad_template_and_basis_no_rescaling(self):
  r=candles();bars=parse_session(r);raw=dict(native_values=dict(open='100',high='120.5',low='89.5'))
  self.assertTrue(basis_gate(bars,raw).startswith('CONDITIONAL'));raw['native_values']['high']='241';self.assertEqual(basis_gate(bars,raw),'RAW_NSE_OHL_BASIS_UNRECONCILED');self.assertEqual(basis_gate(bars,None),'NO_PREPARED_RAW_NSE_SESSION');self.assertEqual(basis_gate(bars,raw,True),'KNOWN_DAILY_INTRADAY_BASIS_DISCREPANCY')
  for broken in [r[:-1],r[:25]+r[26:],r[:25]+[r[24]]+r[26:]]:
   with self.assertRaises(ValueError):parse_session(broken)
 def test_cost_known_answer_and_cap(self):
  buy=fill_cost(100,D('100'),'buy',ANCHOR);sell=fill_cost(100,D('100'),'sell',ANCHOR)
  self.assertEqual(buy['components'],dict(brokerage='3.00',exchange='0.31',sebi='0.01',stt='0',stamp='0.30',gst='0.60'));self.assertEqual(buy['total'],'4.22');self.assertEqual(sell['total'],'6.42');self.assertEqual(fill_cost(1000,D('1000'),'sell',ANCHOR)['components']['brokerage'],'20.00')
 def test_no_same_bar_reversal_or_overnight(self):
  b,t=self.runbook(candles());self.assertTrue(all(x['entry']['timestamp'][:10]==x['exit']['timestamp'][:10] and x['exit']['timestamp'][11:16]<='15:10' for x in t));self.assertIsNone(b.locked)
 def test_unknown_config_and_immutable_defaults(self):
  with self.assertRaises(ValueError):normalize({'mode':'SHARED'})
  for change in [{'slippage_fraction':'NaN'},{'stop_fraction':'1'},{'last_entry':'15:20'},{'books':['OPTIONS']},{'symbols':['A;B']},{'initial_cash':True}]:
   with self.assertRaises((ValueError,ArithmeticError)):normalize(change)
  c=normalize({});c['books'].clear();self.assertEqual(normalize({})['books'],['LONG_ONLY','SHORT_ONLY','LONG_SHORT'])
