import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.collection_calendar import load_notices,request_candidates
ROOT=Path(__file__).resolve().parents[1];DIR=ROOT/'data/public_collection/calendar_evidence'
class Calendar1999FinalTests(unittest.TestCase):
 def test_explicit_budget_open_and_y2k_closure(self):
  e=load_notices(DIR/'nse_cm_1999.json');self.assertEqual(e['1999-02-27']['status'],'SPECIAL_OPEN');self.assertIn('NSE/CMTR/813',e['1999-02-27']['source_references']);self.assertEqual(e['1999-12-31']['status'],'CLOSED');self.assertIn('NSE/CMTR/1249',e['1999-12-31']['source_references'])
 def test_uncertified_april_date_not_silently_closed(self):
  days,_=request_candidates({'1999-04-14','1999-12-31'},'1999-01-01','1999-12-31',DIR);self.assertIn('1999-02-27',days);self.assertIn('1999-04-14',days);self.assertNotIn('1999-12-31',days)
