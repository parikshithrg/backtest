import unittest,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.usmint_copper import reviewed_rows,UNIT,DEFINITION,SERIES

def fixture():
 return dict(schema='reviewed-usmint-copper-table-v1',source_sha256='a'*64,unit=UNIT,definition=DEFINITION,source_capture=dict(url='https://example.org/public.pdf'),cells=[dict(session='1962-01-02',year=1962,month=1,day=2,source_table='a',source_pdf_page=49,status='VERIFIED_QUOTE',value='31.00',cell_bbox=[1,2,3,4],raw_cell_text='31.00',review_method='Synthetic fixture')])
def encode(m):return json.dumps(m).encode()
class MintCopperTests(unittest.TestCase):
 def test_literal_cents_quote_not_futures_or_close(self):
  rows=list(reviewed_rows(encode(fixture()),'a'*64,'1963-12-31'));self.assertEqual(len(rows),1);sid,day,value,p=rows[0]
  self.assertEqual((sid,day,value),(SERIES,'1962-01-02','31.00'));self.assertEqual(p['unit'],UNIT);self.assertNotIn('close',p);self.assertNotIn('open',p);self.assertEqual(p['original_source_sha256'],'a'*64)
 def test_nonprice_marker_not_filled(self):
  m=fixture();m['cells'][0].update(status='SOURCE_NO_QUOTE',value=None,raw_cell_text='(**)');self.assertEqual(list(reviewed_rows(encode(m),'a'*64,'1963-12-31')),[])
  m['cells'][0]['value']='31.00'
  with self.assertRaises(ValueError):list(reviewed_rows(encode(m),'a'*64,'1963-12-31'))
 def test_reject_ocr_candidate_wrong_date_and_duplicate(self):
  for kind in ('status','day','duplicate'):
   m=fixture()
   if kind=='status':m['cells'][0]['status']='ACCEPTED_EXACT_OCR'
   elif kind=='day':m['cells'][0]['day']=3
   else:m['cells'].append(dict(m['cells'][0]))
   with self.assertRaises(ValueError):list(reviewed_rows(encode(m),'a'*64,'1963-12-31'))
 def test_unreviewed_scope_and_source_fail(self):
  m=fixture();m['cells'][0].update(session='1964-01-02',year=1964)
  with self.assertRaises(ValueError):list(reviewed_rows(encode(m),'a'*64,'1965-12-31'))
  with self.assertRaises(ValueError):list(reviewed_rows(encode(fixture()),'b'*64,'1963-12-31'))
 def test_unit_and_nonfinite_values_fail(self):
  for change in ('unit','value'):
   m=fixture()
   if change=='unit':m['unit']='USD per troy ounce'
   else:m['cells'][0]['value']='NaN'
   with self.assertRaises(ValueError):list(reviewed_rows(encode(m),'a'*64,'1963-12-31'))
 def test_no_quotes_beyond_cutoff(self):
  self.assertEqual(list(reviewed_rows(encode(fixture()),'a'*64,'1962-01-01')),[])
if __name__=='__main__':unittest.main()
