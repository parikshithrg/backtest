from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip,json,unittest
from backtests.individual_pf import trade_stats,is_screen_candidate,period_trades,comparison_rows,selection_rows,compare_directories,PRIMARY

def trade(pnl,entry='2010-01-01',exit='2010-02-01'):
 return dict(net_pnl=str(pnl),entry=dict(session=entry),exit=dict(session=exit))
def stock(symbol,trades):
 return dict(symbol=symbol,episodes=[dict(paths={PRIMARY:dict(trades=trades)})],metadata=dict(status='RESEARCH',flags=['SOURCE_REVIEW']))
class IndividualPFTests(unittest.TestCase):
 def test_known_net_pf_and_zero_states(self):
  s=trade_stats([trade(200),trade(-100),trade(0)]);self.assertEqual(s['individual_stock_profit_factor'],'2');self.assertEqual(s['closed_trades'],3);self.assertEqual(s['closed_net_pnl'],'100')
  self.assertEqual(trade_stats([])['pf_state'],'NO_TRADES');self.assertEqual(trade_stats([trade(1)])['individual_stock_profit_factor'],'INF');self.assertEqual(trade_stats([trade(0)])['pf_state'],'ALL_ZERO')
  with self.assertRaises(ValueError):trade_stats([trade('NaN')])
 def test_threshold_is_strict_and_sample_floor_fixed(self):
  self.assertFalse(is_screen_candidate(trade_stats([trade(1)]*19)))
  self.assertTrue(is_screen_candidate(trade_stats([trade(1)]*20)))
  self.assertFalse(is_screen_candidate(trade_stats([trade(1)]*10+[trade(-1)]*10)))
 def test_period_crossing_entries_are_not_selected(self):
  a=trade(100,'2015-12-31','2016-01-02');b=trade(1,'2016-01-01','2016-02-01')
  self.assertEqual(period_trades([a,b],'2016-01-01','2019-12-31'),[b])
 def test_future_outcomes_cannot_change_development_selection(self):
  early=[trade(2)]*10+[trade(-1)]*10;a=stock('A',early);b=stock('A',early+[trade(-999,'2021-01-01','2021-02-01')]);c=stock('A',early+[trade(999,'2021-01-01','2021-02-01')])
  x=selection_rows(a,b)[1];y=selection_rows(a,c)[1]
  self.assertTrue(x['selected_using_development_only']);self.assertEqual(x['development_individual_stock_profit_factor'],y['development_individual_stock_profit_factor']);self.assertEqual(x['selected_using_development_only'],y['selected_using_development_only']);self.assertNotEqual(x['2020_2026_individual_stock_profit_factor'],y['2020_2026_individual_stock_profit_factor'])
 def test_paired_pf_is_per_stock_and_labels_are_checked(self):
  rows=comparison_rows(stock('A',[trade(2),trade(-1)]),stock('A',[trade(4),trade(-1)]));self.assertEqual(rows[0]['pf_change'],'2');self.assertEqual(rows[0]['baseline_individual_stock_profit_factor'],'2')
  with self.assertRaises(ValueError):comparison_rows(stock('A',[]),stock('B',[]))
 def test_empty_unsupported_labels_remain_visible(self):
  s=dict(symbol='TRUST',episodes=[],metadata=dict(status='UNSUPPORTED_ASSET_SCOPE'));r=comparison_rows(s,s)[0];self.assertEqual(r['regime_pf_state'],'NO_TRADES');self.assertEqual(r['data_status'],'UNSUPPORTED_ASSET_SCOPE')
 def test_directory_outputs_selection_and_no_pooled_pf(self):
  with TemporaryDirectory() as tmp:
   p=Path(tmp);a=p/'a';b=p/'b';a.mkdir();b.mkdir();v=stock('A',[trade(2)]*10+[trade(-1)]*10)
   for d in [a,b]:(d/'A.json.gz').write_bytes(gzip.compress(json.dumps(v).encode()))
   r=compare_directories(a,b,p/'out');self.assertEqual(r['labels'],1);self.assertEqual(r['development_selection']['REGIME']['selected_count'],1);self.assertEqual(r['primary_counts']['REGIME']['stocks_passing_pf_and_20_trade_screen'],1);self.assertNotIn('pooled_profit_factor',r)
   self.assertTrue((p/'out/individual_stock_comparison.csv').exists());(b/'A.json.gz').unlink()
   with self.assertRaises(ValueError):compare_directories(a,b,p/'out')
if __name__=='__main__':unittest.main()
