"""Known-answer checks for source parsing and action arithmetic, not a backtest."""
import importlib.util
import tempfile
import unittest
import zipfile
from decimal import Decimal
from pathlib import Path

MODULE=Path(__file__).resolve().parents[1]/'scripts/audit_reliance_post2000.py'
spec=importlib.util.spec_from_file_location('reliance_audit',MODULE)
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

class VerificationTests(unittest.TestCase):
 def test_nse_rights_circular_known_answer(self):
  factor=audit.rights_factor('1479.25','1257',1,15)
  # Values printed independently in NSE FAOP44356, Annexure 1.
  self.assertEqual(factor*Decimal('1479.25'),Decimal('1465.359375'))
  self.assertEqual(factor.quantize(Decimal('.000001')),Decimal('.990610'))

 def test_bonus_preserves_value_with_quantity_change(self):
  factor=audit.bonus_price_factor(1,1)
  self.assertEqual(factor,Decimal('.5'))
  self.assertEqual(Decimal(100)*Decimal(250),Decimal(200)*Decimal(250)*factor)
  self.assertEqual(audit.bonus_price_factor(6,10),Decimal('.625'))

 def test_invalid_action_inputs_are_rejected(self):
  for args in [(0,1257,1,15),(1479.25,-1,1,15),(1479.25,1257,1,0)]:
   with self.assertRaises(ValueError):audit.rights_factor(*args)
  with self.assertRaises(ValueError):audit.bonus_price_factor(-1,1)

 def test_legacy_two_digit_year_is_parsed_without_shifting_session(self):
  self.assertEqual(audit.archive_session_date('13-Jul-20'),'2020-07-13')
  self.assertEqual(audit.archive_session_date('13-JUL-2020'),'2020-07-13')
  with self.assertRaises(ValueError):audit.archive_session_date('not-a-date')

 def test_legacy_archive_isolates_equity_from_other_series(self):
  content='SYMBOL,SERIES,OPEN,HIGH,LOW,CLOSE,LAST,PREVCLOSE,TOTTRDQTY,TOTTRDVAL,TIMESTAMP\nRELIANCE,N1,8,9,7,8,8,8,10,80,3-JAN-2000\nRELIANCE,EQ,100,105,99,103,104,101,1000,102000,3-JAN-2000\n'
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'fixture.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('fixture.csv',content)
   rows=audit.extract_archive(p)
  self.assertEqual(len(rows),1)
  self.assertEqual(rows[0]['session_date'],'2000-01-03')
  self.assertEqual(rows[0]['close'],Decimal('103'))
  self.assertEqual(rows[0]['volume'],1000)

 def test_udiff_archive_close_is_not_last_or_settlement(self):
  content='TradDt,TckrSymb,SctySrs,OpnPric,HghPric,LwPric,ClsPric,LastPric,SttlmPric,PrvsClsgPric,TtlTradgVol,TtlTrfVal\n2026-11-20,RELIANCE,EQ,1369,1383,1356.10,1377.50,1377.60,1377.47,1375.60,13167730,17998974119.90\n'
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'fixture.zip'
   with zipfile.ZipFile(p,'w') as z:z.writestr('fixture.csv',content)
   rows=audit.extract_archive(p)
  self.assertEqual(rows[0]['close'],Decimal('1377.50'))
  self.assertEqual(rows[0]['turnover_inr'],Decimal('17998974119.90'))

if __name__=='__main__':unittest.main()
