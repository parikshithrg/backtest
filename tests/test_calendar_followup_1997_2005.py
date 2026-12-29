import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.collection_calendar import load_notices,request_candidates
ROOT=Path(__file__).resolve().parents[1];DIR=ROOT/'data/public_collection/calendar_evidence'
class CalendarFollowupTests(unittest.TestCase):
 def test_explicit_quarter_holidays_and_muhurat_open(self):
  e=load_notices(DIR/'nse_cm_1997.json')
  for d in ['1997-10-31','1997-11-14','1997-12-25']:self.assertEqual(e[d]['status'],'CLOSED');self.assertIn('NSE/CMTR/342',e[d]['source_references'])
  self.assertEqual(e['1997-10-30']['status'],'SPECIAL_OPEN');self.assertIn('NSE/CMTR/395',e['1997-10-30']['source_references'])
 def test_broad_press_release_closes_2005_date(self):
  e=load_notices(DIR/'nse_cm_2005.json');self.assertEqual(e['2005-07-28']['status'],'CLOSED');self.assertIn('NSE_PRESS_2005_07_27',e['2005-07-28']['source_references'])
 def test_telecom_and_other_segment_context_does_not_close_uncertain_dates(self):
  for d in ['1997-10-03','1997-10-06','1997-10-07','1997-10-08','1998-02-16','1999-04-14','2008-11-27']:
   year=d[:4];days,_=request_candidates({d},year+'-01-01',year+'-12-31',DIR);self.assertIn(d,days)
