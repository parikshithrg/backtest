import unittest,io,csv,zipfile,tempfile,hashlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.historical_ae import rows,validate_definition

def archive(symbol='OLD',series='AE',day='10-JUN-1998',isin='',duplicate=False):
 f=io.StringIO();w=csv.writer(f);w.writerow(['SYMBOL','SERIES','OPEN','HIGH','LOW','CLOSE','PREVCLOSE','TOTTRDQTY','TIMESTAMP','ISIN']);row=[symbol,series,'850','851','849','850','825','30200',day,isin];w.writerow(row)
 if duplicate:w.writerow(row)
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w') as z:z.writestr('bhav.csv',f.getvalue())
 return b.getvalue()
def bindings():return dict(parent_metadata={'NEW':dict(isin='INE000000001')},dated_alias_links=[dict(old='OLD',current='NEW',valid_from=None,valid_before='2008-02-25',change_ids=['fixture'])])
def definition():return dict(raw_series='AE',collection_start='1998-01-15',collection_end='1998-12-31',source_sha256='a'*64)
def parse(body,**kw):return list(rows(body,kw.get('bind',bindings()),kw.get('defn',definition()),kw.get('sessions',{'1998-06-10'}),kw.get('reviews')))
class HistoricalAETests(unittest.TestCase):
 def test_exact_alias_prices_in_separate_segment_no_invented_isin(self):
  sid,day,value,p=parse(archive())[0];self.assertEqual((sid,day,value),('NSE_SEGMENT:NEW:AE','1998-06-10','850'));self.assertEqual(p['raw_symbol'],'OLD');self.assertEqual(p['raw_isin'],'');self.assertEqual(p['volume'],'30200');self.assertEqual(p['related_nse_series'],'NSE:NEW');self.assertEqual(p['settlement_basis'],'rolling_T_plus_5');self.assertNotIn('isin',p)
 def test_other_series_and_dates_are_not_admitted(self):
  for series in ('EQ','W1','N2','BE'):self.assertEqual(parse(archive(series=series)),[])
  self.assertEqual(parse(archive(day='14-JAN-1998'),sessions={'1998-01-14'}),[])
  self.assertEqual(parse(archive(day='01-JAN-1999'),sessions={'1999-01-01'}),[])
 def test_alias_effective_date_does_not_project_forward(self):
  b=bindings();b['dated_alias_links'][0]['valid_before']='1998-06-10';self.assertEqual(parse(archive(),bind=b),[])
 def test_ambiguity_and_isin_conflict_held_for_review(self):
  b=bindings();b['parent_metadata']['OTHER']=dict(isin='DIFFERENT');b['dated_alias_links'].append(dict(old='OLD',current='OTHER',change_ids=[]));reviews=[]
  self.assertEqual(parse(archive(),bind=b,reviews=reviews),[]);self.assertEqual(reviews[0]['status'],'AMBIGUOUS_PARENT')
  reviews=[];self.assertEqual(parse(archive(isin='OTHER'),reviews=reviews),[]);self.assertEqual(reviews[0]['status'],'CURRENT_ISIN_CONTRADICTION')
 def test_archive_date_mismatch_and_duplicate_fail(self):
  with self.assertRaises(ValueError):parse(archive(),sessions={'1998-06-11'})
  with self.assertRaises(ValueError):parse(archive(duplicate=True))
 def test_unreviewed_definition_period_fails(self):
  d=definition();d['collection_start']='1997-01-01'
  with self.assertRaises(ValueError):parse(archive(),defn=d)
 def test_native_source_hash_and_signature_required(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'notice.wri';body=b'\x31\xbe\x00\x00fixture';p.write_bytes(body);d=dict(definition(),schema='historical-nse-series-definition-v1',exchange='NSE',issued_on='1998-01-12',source_path=str(p),native_format='mswrite',source_sha256=hashlib.sha256(body).hexdigest(),source_capture=dict(sha256=hashlib.sha256(body).hexdigest()))
   self.assertEqual(validate_definition(d),body);p.write_bytes(b'altered')
   with self.assertRaises(ValueError):validate_definition(d)
if __name__=='__main__':unittest.main()
