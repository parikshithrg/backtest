import unittest
from backtests.backtest_contract import normalize_spec,spec_hash,validate_workers,strategy_registry
class ContractTests(unittest.TestCase):
 def test_defaults_idempotent(self):
  s=normalize_spec({});self.assertEqual(s,normalize_spec(s));self.assertEqual(s['fast'],20);self.assertEqual(s['stop_fraction'],'0.05')
 def test_equivalent_configs_same_hash(self):
  a=dict(symbols=['tcs','RELIANCE','TCS'],costs=['HEAVY','CENTRAL'],initial_cash=100000.0)
  b=dict(symbols=['RELIANCE','TCS'],costs=['central','heavy'],initial_cash='100000.00')
  self.assertEqual(spec_hash(a),spec_hash(b))
 def test_changed_economic_parameter_changes_hash(self):
  self.assertNotEqual(spec_hash({}),spec_hash({'stop_fraction':'.06'}))
 def test_invalid_numbers(self):
  for key,value in [('fast',True),('slow',20),('initial_cash','NaN'),('allocation_notional','Infinity'),('stop_fraction',1),('target_fraction',0),('max_positions',0),('initial_cash','0.001'),('initial_cash',False)]:
   with self.subTest(key=key,value=value),self.assertRaises(ValueError):normalize_spec({key:value})
 def test_dates_and_unknown_settings(self):
  for x in [{'start':'2000-1-01'},{'end':'2026-12-01'},{'start':'2020-01-01','end':'2019-01-01'},{'start':'2020-01-01','end':'2020-01-01'},{'workers':2},{'cash_dividends':True},{'strategy':'MAGIC'}]:
   with self.assertRaises(ValueError):normalize_spec(x)
 def test_symbol_scope(self):
  for x in [{'symbols':[]},{'symbols':['../x']},{'symbols':['TCS'],'universe':'NIFTY500'},{'universe':'ALL'},{'universe':''}]:
   with self.assertRaises(ValueError):normalize_spec(x)
 def test_workers_separate(self):
  self.assertEqual(validate_workers(4),4)
  for x in [0,5,True,1.0]:
   with self.assertRaises(ValueError):validate_workers(x)
 def test_no_unsupported_priority_or_cost(self):
  for x in [{'priority':'TRAINING_PF_DESC'},{'costs':['ZERO']},{'branches':[]}]:
   with self.assertRaises(ValueError):normalize_spec(x)
  self.assertFalse(strategy_registry()['live_orders'])
