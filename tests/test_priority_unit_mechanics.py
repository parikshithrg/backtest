"""Manual synthetic economic-unit fixtures; no historical strategy signals."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from decimal import Decimal as D
import unittest
from test_universe_runner import packet_fixture
from backtests.universe_inputs import run_packet

class PriorityUnitMechanicsTests(unittest.TestCase):
 def packet(self,factors):
  with TemporaryDirectory() as tmp:p=packet_fixture(Path(tmp))
  p=deepcopy(p);p['rows'][51]['native_values'].update(open='100',high='101',low='99',close='100');factor=1
  for x in factors:factor*=x
  p['events']=[dict(event_id='UNIT'+str(i),effective_on=p['rows'][52]['session'],kind='SPLIT' if i else 'BONUS',multiplier=x) for i,x in enumerate(factors)]
  # Only event-day raw quotes change in a synthetic fixture; unit-aware history stays causal.
  p['rows'][52]['native_values'].update(open=str(D(100)/factor),high='50',low=str(D(99)/factor),close=str(D(100)/factor))
  return p
 def test_triple_units_manual_accounting(self):
  r=run_packet(self.packet([3]))['results']['LIGHT_STOP_FIRST_NATIVE'];t=r['trades'][0]
  self.assertEqual(t['entry']['quantity'],249);self.assertEqual(t['exit']['quantity'],747);self.assertEqual(t['exit']['price'],'36.70');self.assertEqual(t['entry_notional'],'24912.45');self.assertEqual(t['net_pnl'],'2319.31')
 def test_five_units_tick_rebase_manual_accounting(self):
  r=run_packet(self.packet([5]))['results']['LIGHT_STOP_FIRST_NATIVE'];t=r['trades'][0]
  self.assertEqual(t['exit']['quantity'],1245);self.assertEqual(t['exit']['price'],'22.05');self.assertEqual(t['gross_pnl'],'2539.80');self.assertEqual(t['net_pnl'],'2356.53')
 def test_compound_integer_events_same_economic_outcome(self):
  a=run_packet(self.packet([2,5]))['results']['LIGHT_STOP_FIRST_NATIVE'];b=run_packet(self.packet([10]))['results']['LIGHT_STOP_FIRST_NATIVE'];c=run_packet(self.packet([5,2]))['results']['LIGHT_STOP_FIRST_NATIVE']
  for r in [a,b,c]:
   t=r['trades'][0];self.assertEqual(t['exit']['quantity'],2490);self.assertEqual(t['exit']['price'],'11.05');self.assertEqual(t['entry_notional'],'24912.45');self.assertEqual(t['net_pnl'],'2418.56')
 def test_event_does_not_rewrite_prior_feature_or_entry(self):
  a=self.packet([3]);b=self.packet([5]);x=run_packet(a)['results']['LIGHT_STOP_FIRST_NATIVE'];y=run_packet(b)['results']['LIGHT_STOP_FIRST_NATIVE'];self.assertEqual(x['fills'][0],y['fills'][0]);self.assertEqual(x['marks'][:52],y['marks'][:52])
if __name__=='__main__':unittest.main()
