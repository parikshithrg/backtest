from pathlib import Path
from decimal import Decimal as D
import importlib.util,unittest
path=Path(__file__).resolve().parents[1]/'scripts/split_top10_yearly.py'
spec=importlib.util.spec_from_file_location('annual_top10',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class AnnualAccounting(unittest.TestCase):
 def test_pf_net_arithmetic(self):
  r=m.metrics([{'net_pnl':'100'},{'net_pnl':'-40'},{'net_pnl':'-10'}]);self.assertEqual(D(r['profit_factor']),D(2));self.assertEqual(D(r['net_profit_INR']),D(50));self.assertEqual(r['closed_trades'],3)
 def test_no_losses_not_certain_pf(self):
  self.assertEqual(m.metrics([{'net_pnl':'10'}])['profit_factor'],'INF')
 def test_empty_pf_undefined(self):
  r=m.metrics([]);self.assertEqual(r['profit_factor'],'');self.assertEqual(r['closed_trades'],0)
 def test_all_loss_pf_zero(self):
  self.assertEqual(D(m.metrics([{'net_pnl':'-1'}])['profit_factor']),0)
 def test_crossyear_trade_is_still_open(self):
  ts=[dict(entry_date='2024-12-30',exit_date='2025-01-02')];self.assertEqual(m.position_state(ts,[],'2024-12-31')['open_positions_at_period_end'],1);self.assertEqual(m.position_state(ts,[],'2025-12-31')['open_positions_at_period_end'],0)
 def test_unresolved_clock_not_early(self):
  p=[dict(entry_date='2024-12-20',kind='UNRESOLVED_BOUNDARY',known_on='2025-01-02')];a=m.position_state([],p,'2024-12-31');b=m.position_state([],p,'2025-12-31');self.assertEqual((a['open_positions_at_period_end'],a['unresolved_positions_at_period_end']),(1,0));self.assertEqual((b['open_positions_at_period_end'],b['unresolved_positions_at_period_end']),(0,1))
 def test_future_entry_not_historical_holding(self):
  p=[dict(entry_date='2026-01-01',kind='TERMINAL_OPEN',known_on='')];self.assertEqual(m.position_state([],p,'2025-12-31'),dict(open_positions_at_period_end=0,unresolved_positions_at_period_end=0))
 def test_missing_coverage_not_zero_performance(self):
  self.assertFalse(m.eligible_metrics('NO_RETAINED_SOURCE_OBSERVATIONS',[],dict(open_positions_at_period_end=0,unresolved_positions_at_period_end=0)))
 def test_existing_exit_kept_without_new_entry_coverage(self):
  self.assertTrue(m.eligible_metrics('NO_KNOWN_SECTOR_CROSSOVER_EVIDENCE',[{'net_pnl':'10'}],dict(open_positions_at_period_end=0,unresolved_positions_at_period_end=0)))
 def test_no_unresolved_value_in_closed_profit(self):
  ts=[dict(net_pnl='50',entry_date='2024-01-01',exit_date='2024-01-02')];p=[dict(entry_date='2024-01-03',kind='UNRESOLVED_BOUNDARY',known_on='2024-01-10')];self.assertEqual(m.metrics(ts)['net_profit_INR'],'50');self.assertEqual(m.position_state(ts,p,'2024-12-31')['unresolved_positions_at_period_end'],1)
 def test_paired_costs_are_not_averaged(self):
  base=dict(symbol='TEST',rank=1,universe_scope='PRIMARY_NSE_TOP10',timeframe='DAILY',strategy='SMA20_50',book='LONG_ONLY',year=2025,basis='EXIT_YEAR',period_end='2025-12-31');rs=[dict(base,cost='CENTRAL',profit_factor='2',closed_trades=3),dict(base,cost='HEAVY',profit_factor='1',closed_trades=2)];r=m.paired(rs)[0];self.assertEqual(r['central_profit_factor'],'2');self.assertEqual(r['heavy_closed_trades'],2)

if __name__=='__main__':unittest.main()
