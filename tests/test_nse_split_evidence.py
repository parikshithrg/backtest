import unittest
from backtests.nse_split_evidence import split_evidence

def row():return dict(symbol='HSCL',series='EQ',isin='INE019C01026',subject='Face Value Split From Rs.10/- To Re.1/-',exDate='08-Nov-2010',recDate='09-Nov-2010',caBroadcastDate=None)
class SplitEvidenceTests(unittest.TestCase):
 def test_ex_record_and_unknown_publication_are_distinct(self):
  r=split_evidence(row(),symbol='HSCL',isin='INE019C01026');self.assertEqual(r['ex_date'],'2010-11-08');self.assertEqual(r['record_date'],'2010-11-09');self.assertEqual(r['new_shares_per_old_share'],'10');self.assertIsNone(r['historical_known_on']);self.assertFalse(r['execution_admitted']);self.assertFalse(r['price_adjustments_applied'])
 def test_wrong_security_or_non_equity_rejected(self):
  for key,value in [('symbol','OTHER'),('isin','INE019C01018'),('series','N1')]:
   x=row();x[key]=value
   with self.assertRaises(ValueError):split_evidence(x,symbol='HSCL',isin='INE019C01026')
 def test_absent_reversed_or_unsupported_dates_and_ratios_rejected(self):
  for key,value in [('recDate','-'),('recDate','05-Nov-2010'),('exDate','-'),('subject','Dividend'),('subject','Face Value Split From Rs.1/- To Re.10/-'),('subject','Face Value Split From Rs.10/- To Re.0/-')]:
   x=row();x[key]=value
   with self.assertRaises(ValueError):split_evidence(x,symbol='HSCL',isin='INE019C01026')

class RevisedSplitSubjectTests(unittest.TestCase):
 def test_historical_face_value_comes_from_declaration_not_current_field(self):
  for subject in ['Fv Split Rs.10/- To Rs.2/','Fv Split Rs.10/- To Rs.2/Rd Date Revised']:
   x=row();x.update(subject=subject,faceVal='1');r=split_evidence(x,symbol='HSCL',isin='INE019C01026');self.assertEqual(r['new_face_value_inr'],'2');self.assertEqual(r['new_shares_per_old_share'],'5');self.assertEqual(r['raw_api_row']['faceVal'],'1');self.assertIsNone(r['historical_known_on'])
 def test_unreviewed_suffix_not_silently_accepted(self):
  x=row();x['subject']='Fv Split Rs.10/- To Rs.2/Bonus'
  with self.assertRaises(ValueError):split_evidence(x,symbol='HSCL',isin='INE019C01026')
