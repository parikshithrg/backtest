import unittest,io,csv,zipfile,json,tempfile,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.legacy_securities import rows,validate_policy

def policy():
 return dict(schema='legacy-nse-security-boundaries-v1',collection_start='1994-01-01',ae_scope_start='1998-01-15',ae_scope_end='1998-12-31',profiles={'L&T':dict(last_old_eq_date='2004-05-21',new_listing_date='2004-06-23',new_listing_isin='INE018A01030',related_current_series='NSE:LT'),'GESHIPPING':dict(last_old_eq_date='2006-11-07',new_listing_date='2006-11-27',new_listing_isin='INE017A01032',related_current_series='NSE:GESHIP')})
def archive(symbol='L&T',series='EQ',day='20-MAY-2004',isin='',duplicate=False):
 f=io.StringIO();w=csv.writer(f);w.writerow(['SYMBOL','SERIES','TIMESTAMP','OPEN','HIGH','LOW','CLOSE','PREVCLOSE','TOTTRDQTY','ISIN']);r=[symbol,series,day,'500','505','490','501','498','100',isin];w.writerow(r)
 if duplicate:w.writerow(r)
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w') as z:z.writestr('daily.csv',f.getvalue())
 return b.getvalue()
def parse(b,sessions):return list(rows(b,policy(),sessions))
class LegacyTests(unittest.TestCase):
 def test_raw_legacy_prices_never_adjusted_or_copied_to_current_security(self):
  sid,d,v,p=parse(archive(),{'2004-05-20'})[0];self.assertEqual((sid,v),('NSE_LEGACY:L&T:EQ','501'));self.assertEqual(p['open'],'500');self.assertEqual(p['raw_isin'],'');self.assertNotIn('isin',p);self.assertEqual(p['relationship_type'],'same_issuer_restructured_security_not_price_continuity')
 def test_revised_suspension_keeps_may20_but_excludes_may24(self):
  self.assertEqual(len(parse(archive(),{'2004-05-20'})),1);self.assertEqual(parse(archive(day='24-MAY-2004'),{'2004-05-24'}),[])
  self.assertEqual(len(parse(archive(symbol='GESHIPPING',day='07-NOV-2006'),{'2006-11-07'})),1);self.assertEqual(parse(archive(symbol='GESHIPPING',day='08-NOV-2006'),{'2006-11-08'}),[])
 def test_ae_limited_to_dated_definition_other_series_not_admitted(self):
  self.assertEqual(len(parse(archive(series='AE',day='15-JAN-1998'),{'1998-01-15'})),1)
  self.assertEqual(parse(archive(series='AE',day='14-JAN-1998'),{'1998-01-14'}),[])
  for s in ('BE','W1','N2'):self.assertEqual(parse(archive(series=s),{'2004-05-20'}),[])
 def test_literal_symbols_only_no_punctuation_or_current_ticker_alias(self):
  for s in ('L&T.','LT','GESHIP'):self.assertEqual(parse(archive(symbol=s),{'2004-05-20'}),[])
 def test_duplicate_and_mismatched_archive_dates_fail(self):
  with self.assertRaises(ValueError):parse(archive(duplicate=True),{'2004-05-20'})
  with self.assertRaises(ValueError):parse(archive(),{'2004-05-19'})
 def test_new_isin_before_relisting_is_not_silently_accepted(self):
  with self.assertRaises(ValueError):parse(archive(isin='INE018A01030'),{'2004-05-20'})
 def test_policy_requires_dated_boundaries_and_untampered_sources(self):
  with tempfile.TemporaryDirectory() as t:
   p=policy();p['sources']=[]
   for i,ref in enumerate(('NSE/CMTR/392','NSE/CMTR/446','NSE/CML/5096','NSE/CML/5175','NSE/CML/8034','NSE/CML/8128')):
    b=b'\x31\xbe\x00\x00fixture' if i<2 else b'<html>fixture</html>';path=Path(t)/str(i);path.write_bytes(b);p['sources'].append(dict(reference=ref,path=str(path),format='mswrite' if i<2 else 'html',capture=dict(sha256=hashlib.sha256(b).hexdigest())))
   validate_policy(p);Path(p['sources'][0]['path']).write_bytes(b'tampered')
   with self.assertRaises(ValueError):validate_policy(p)
if __name__=='__main__':unittest.main()
