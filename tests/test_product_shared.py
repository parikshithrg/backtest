from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import unittest
from test_shared_capital import instrument
from backtests.shared_capital import simulate_instruments as legacy
from backtests.product_shared import simulate_instruments,run_shared

def config(**changes):
 return dict(initial_cash='100000',allocation_notional='25000',fast=20,slow=50,stop_fraction='.05',target_fraction='.10',start='2016-01-01',end='2026-11-30',max_positions=4,regime='NIFTY50_SMA200',priority='SYMBOL_ASC',costs=['CENTRAL'],branches=['STOP_FIRST'])|changes

class ProductSharedTests(unittest.TestCase):
 def test_default_numeric_parity(self):
  stocks={s:instrument(exit_index=55) for s in 'ABCDE'}
  a=legacy(stocks,'filtered','CENTRAL','STOP_FIRST','ALPHABETICAL');b=simulate_instruments(stocks,'filtered','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=config())
  for key in ['fills','trades','marks','ending_equity','cash_release_history','rejections']:self.assertEqual(a[key],b[key])
 def test_concurrent_parameter_isolation(self):
  stocks={s:instrument() for s in 'ABCDE'}
  def go(c):return simulate_instruments(stocks,'filtered','CENTRAL','STOP_FIRST','SYMBOL_ASC',config=c)
  configs=[config(initial_cash='50000',allocation_notional='10000',max_positions=1),config(initial_cash='200000',allocation_notional='30000',max_positions=3)]
  with ThreadPoolExecutor(2) as pool:actual=list(pool.map(go,configs))
  self.assertEqual(actual,[go(c) for c in configs]);self.assertEqual(actual[0]['max_positions'],1);self.assertEqual(actual[1]['max_positions'],3)
  self.assertTrue(all(x['occupied_slots']<=1 for x in actual[0]['marks']))
 def test_none_regime_does_not_require_benchmark(self):
  v=instrument();
  for r in v['observations'].values():r['gate']=dict(state='UNKNOWN',source_session=None)
  result=simulate_instruments({'X':v},'control','LIGHT','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE'))
  self.assertEqual(len(result['fills']),1)
 def test_custom_brackets_and_window(self):
  v=instrument();days=sorted(v['observations']);v['observations'][days[52]]['values']=dict(open='100',high='104',low='99',close='100',volume='1000000')
  r=simulate_instruments({'X':v},'control','LIGHT','STOP_FIRST','SYMBOL_ASC',config=config(regime='NONE',stop_fraction='.02',target_fraction='.03',start=days[51],end=days[52]))
  self.assertEqual(len(r['marks']),2);self.assertEqual(r['trades'][0]['exit']['reason'],'intraday_target_limit')
 def test_excluded_empty_packets(self):
  result=run_shared('.',{'TRUST':dict(status='UNSUPPORTED_ASSET_SCOPE',episodes=[],flags=['TRUST'])},config(regime='NONE'))
  self.assertFalse(result['results']);self.assertEqual(result['excluded'][0]['symbol'],'TRUST')
