import unittest
from backtests.admission_evidence import extract_admission
BODY=b'''<html><style>January 01, 1900</style>October 08, 2008
Press Release no.1 Security listed and admitted to dealings SUJANATOW
w.e.f. October 13, 2008 SUJANATOW INE333I01010
Press Release no.2 Security listed and admitted to dealings NEULANDLAB
w.e.f. October 13, 2008 Normal Market segment Compulsory Demat
NEULANDLAB Neuland Laboratories Limited INE794A01010
Press Release no.3 Settlement statistics</html>'''
class AdmissionTests(unittest.TestCase):
 def test_release_identifier_binding_and_limited_claim(self):
  r=extract_admission(BODY,symbol='NEULANDLAB',isin='INE794A01010');self.assertEqual(r['document_date'],'2008-10-08');self.assertEqual(r['admission_effective_date'],'2008-10-13');self.assertTrue(r['normal_market_compulsory_demat']);self.assertFalse(r['earlier_trading_status_certified']);self.assertFalse(r['original_ipo_date_certified']);self.assertFalse(r['actual_daily_trade_presence_implied'])
 def test_identifiers_cannot_be_borrowed_from_other_release(self):
  with self.assertRaises(ValueError):extract_admission(BODY,symbol='NEULANDLAB',isin='INE333I01010')
 def test_ambiguous_or_reversed_declarations_rejected(self):
  for body in [BODY+BODY,BODY.replace(b'October 13, 2008',b'October 07, 2008')]:
   with self.assertRaises(ValueError):extract_admission(body,symbol='NEULANDLAB',isin='INE794A01010')
