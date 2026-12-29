import unittest,json,sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.merger_securities import rows,validate_policy
from test_legacy_securities import archive
ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'data/public_collection/identity_evidence/merger_predecessors_20261202.json').read_text())
class MergerTests(unittest.TestCase):
 def test_three_cash_market_boundaries(self):
  for s,last,nextday in [('ICICI','30-MAY-2002','31-MAY-2002'),('RELPETRO','09-OCT-2002','10-OCT-2002'),('IPCL','04-OCT-2007','05-OCT-2007')]:
   from datetime import datetime
   day=lambda d:datetime.strptime(d,'%d-%b-%Y').date().isoformat()
   self.assertEqual(len(list(rows(archive(symbol=s,day=last),policy(),{day(last)}))),1)
   self.assertEqual(list(rows(archive(symbol=s,day=nextday),policy(),{day(nextday)})),[])
 def test_predecessor_keeps_raw_price_and_separate_security(self):
  sid,d,v,p=list(rows(archive(symbol='ICICI',day='30-MAY-2002'),policy(),{'2002-05-30'}))[0]
  self.assertEqual(sid,'NSE_LEGACY:ICICI:EQ');self.assertEqual(v,'501');self.assertEqual(p['related_nse_series'],'NSE:ICICIBANK');self.assertEqual(p['relationship_type'],'merged_predecessor_not_current_security_price_continuity');self.assertNotIn('isin',p);self.assertEqual(p['raw_isin'],'')
 def test_successors_and_later_petroleum_symbol_not_accepted(self):
  for s in ['RELIANCE','ICICIBANK','RPL']:
   self.assertEqual(list(rows(archive(symbol=s,day='10-OCT-2002'),policy(),{'2002-10-10'})),[])
 def test_ae_scope_still_bounded(self):
  self.assertEqual(len(list(rows(archive(symbol='IPCL',series='AE',day='15-JAN-1998'),policy(),{'1998-01-15'}))),1)
  self.assertEqual(list(rows(archive(symbol='IPCL',series='AE',day='01-JAN-1999'),policy(),{'1999-01-01'})),[])
 def test_unreviewed_boundary_or_continuity_rejected(self):
  p=policy();validate_policy(p);p['profiles']['IPCL']['last_old_eq_date']='2007-10-05'
  with self.assertRaises(ValueError):validate_policy(p)
  p=policy();p['profiles']['ICICI']['new_listing_isin']='invented'
  with self.assertRaises(ValueError):validate_policy(p)
 def test_tampered_source_rejected(self):
  p=policy();p['sources'][0]['capture']['sha256']='0'*64
  with self.assertRaises(ValueError):validate_policy(p)
