import unittest,json,sys,hashlib,tempfile
from pathlib import Path
from datetime import datetime
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.historical_symbol_slices import rows,validate_policy,RENAME,MERGER
from backtests.legacy_securities import anchored_source_date
from test_legacy_securities import archive
ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'data/public_collection/identity_evidence/parallel_symbol_slices_b2_20261202.json').read_text())
def parse(sym,day,iso=None):return list(rows(archive(symbol=sym,day=day),policy(),{iso or datetime.strptime(day,'%d-%b-%Y').date().isoformat()}))
class SliceBatchTwoTests(unittest.TestCase):
 def test_exact_cash_market_cutoffs(self):
  for s,last,after in [('BSES','11-MAR-2004','12-MAR-2004'),('HDFC','12-JUL-2023','13-JUL-2023'),('ORIENTBANK','20-MAR-2020','23-MAR-2020')]:
   self.assertEqual(len(parse(s,last)),1);self.assertEqual(parse(s,after),[])
 def test_orientbank_does_not_inherit_corporation_bank_cutoff(self):self.assertEqual(len(parse('ORIENTBANK','20-MAR-2020')),1)
 def test_short_year_requires_unambiguous_archive_anchor(self):
  self.assertEqual(anchored_source_date('13-Jul-20',{'2020-07-13'}),'2020-07-13')
  with self.assertRaises(ValueError):anchored_source_date('13-Jul-20',{'1920-07-13','2020-07-13'})
  with self.assertRaises(ValueError):anchored_source_date('13-Jul-20',{'2020-07-14'})
 def test_short_year_preserves_source_timestamp_and_numeric_values(self):
  _,d,v,p=parse('HDFC','13-Jul-20','2020-07-13')[0];self.assertEqual(d,'2020-07-13');self.assertEqual(v,'501');self.assertEqual(p['source_timestamp'],'13-Jul-20');self.assertEqual(p['date_resolution_basis'],'explicit_archive_session_anchor')
 def test_dated_ticker_chain_not_assumed_continuous_security(self):
  p=policy();validate_policy(p);self.assertEqual(parse('BSES','11-MAR-2004')[0][3]['relationship_type'],RENAME);self.assertEqual(parse('HDFC','12-JUL-2023')[0][3]['relationship_type'],MERGER);p['profiles']['BSES']['registered_ticker_chain'][1]['new']='invented'
  with self.assertRaises(ValueError):validate_policy(p)
 def test_wrong_native_csv_header_rejected_even_with_matching_digest(self):
  p=policy();r=next(r for r in p['sources'] if r['format']=='csv')
  with tempfile.TemporaryDirectory() as t:
   b=b'wrong,headers\n';path=Path(t)/'source.csv';path.write_bytes(b);r['path']=str(path);r['capture']['sha256']=hashlib.sha256(b).hexdigest()
   with self.assertRaises(ValueError):validate_policy(p)
 def test_unreviewed_batch_cannot_bypass_boundaries(self):
  p=policy();p['review_batch']='unreviewed'
  with self.assertRaises(ValueError):validate_policy(p)
