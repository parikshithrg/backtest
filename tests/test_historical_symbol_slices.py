import unittest,json,sys
from pathlib import Path
from datetime import datetime
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.historical_symbol_slices import rows,validate_policy,RENAME,MERGER
from test_legacy_securities import archive
ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'data/public_collection/identity_evidence/parallel_symbol_slices_20261202.json').read_text())
def parse(symbol,day,**kw):return list(rows(archive(symbol=symbol,day=day,**kw),policy(),{datetime.strptime(day,'%d-%b-%Y').date().isoformat()}))
class SymbolSliceTests(unittest.TestCase):
 def test_three_different_boundary_dates(self):
  for s,last,after in [('ARVINDMILL','04-JUL-2008','07-JUL-2008'),('RANBAXY','01-APR-2015','06-APR-2015'),('CORPBANK','19-MAR-2020','20-MAR-2020')]:
   self.assertEqual(len(parse(s,last)),1);self.assertEqual(parse(s,after),[])
 def test_rename_and_merger_are_not_confused(self):
  a=parse('ARVINDMILL','04-JUL-2008')[0];r=parse('RANBAXY','01-APR-2015')[0]
  self.assertEqual(a[3]['relationship_type'],RENAME);self.assertEqual(r[3]['relationship_type'],MERGER);self.assertEqual(a[0],'NSE_LEGACY:ARVINDMILL:EQ');self.assertEqual(a[2],'501')
 def test_source_isin_retained_not_filled_backward(self):
  self.assertEqual(parse('CORPBANK','19-MAR-2020',isin='INE112A01023')[0][3]['raw_isin'],'INE112A01023');self.assertEqual(parse('CORPBANK','01-JAN-1998')[0][3]['raw_isin'],'');self.assertNotIn('isin',parse('CORPBANK','01-JAN-1998')[0][3])
 def test_ae_period_and_other_series_exclusions(self):
  self.assertEqual(len(parse('ARVINDMILL','15-JAN-1998',series='AE')),1);self.assertEqual(parse('ARVINDMILL','01-JAN-1999',series='AE'),[])
  for seg in ['BL','W1','N2']:self.assertEqual(parse('CORPBANK','19-MAR-2020',series=seg),[])
 def test_successor_symbols_not_accepted(self):
  for s in ['ARVIND','SUNPHARMA','UNIONBANK']:self.assertEqual(parse(s,'01-JAN-1998'),[])
 def test_policy_rejects_wrong_boundary_relationship_or_source(self):
  p=policy();validate_policy(p);p['profiles']['ARVINDMILL']['relationship_type']=MERGER
  with self.assertRaises(ValueError):validate_policy(p)
  p=policy();p['profiles']['CORPBANK']['last_old_eq_date']='2020-02-01'
  with self.assertRaises(ValueError):validate_policy(p)
  p=policy();p['sources'][1]['capture']['sha256']='0'*64
  with self.assertRaises(ValueError):validate_policy(p)
