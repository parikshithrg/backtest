import unittest,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.usmint_copper_ranges import reviewed_rows,LOWER,UPPER
from backtests.usmint_copper import SERIES,UNIT,DEFINITION

def fixture(status='VERIFIED_RANGE',lower='31.00',upper='32.00'):
 return dict(schema='reviewed-usmint-copper-table-v2',source_sha256='a'*64,unit=UNIT,definition=DEFINITION,source_capture=dict(url='https://example.org/report.pdf'),cells=[dict(session='1964-03-13',year=1964,month=3,day=13,source_pdf_page=50,source_printed_page=39,source_table='c',source_row=13,status=status,lower=lower,upper=upper,source_cell_text='31.00–32.00',review_method='Synthetic fixture',quality_flags=[])])
def parse(m,end='1966-12-31'):return list(reviewed_rows(json.dumps(m).encode(),'a'*64,end))
class MintRangeTests(unittest.TestCase):
 def test_range_yields_exact_endpoints_without_midpoint_or_ohlc(self):
  r=parse(fixture());self.assertEqual([(s,v) for s,d,v,p in r],[(LOWER,'31.00'),(UPPER,'32.00')])
  for s,d,v,p in r:
   self.assertEqual(p['quoted_range_lower'],'31.00');self.assertEqual(p['quoted_range_upper'],'32.00');self.assertEqual(p['quotation_type'],'published_range');self.assertFalse({'open','high','low','close'}&set(p));self.assertEqual(p['unit'],UNIT)
 def test_point_stays_one_literal_quote(self):
  r=parse(fixture('VERIFIED_POINT','35.00','35.00'));self.assertEqual(len(r),1);self.assertEqual((r[0][0],r[0][2]),(SERIES,'35.00'));self.assertNotIn('quoted_range_lower',r[0][3])
 def test_reversed_equal_range_and_unequal_point_fail(self):
  for m in (fixture(lower='32',upper='31'),fixture(lower='31',upper='31'),fixture('VERIFIED_POINT')):
   with self.assertRaises(ValueError):parse(m)
 def test_blank_or_nonprice_never_filled(self):
  self.assertEqual(parse(fixture('SOURCE_NO_QUOTE',None,None)),[])
  for m in (fixture('SOURCE_NO_QUOTE'),fixture(lower=None),fixture(lower='NaN')):
   with self.assertRaises(ValueError):parse(m)
 def test_scope_source_date_page_and_duplicate_fail(self):
  for key,value in (('year',1967),('day',12),('source_table','f'),('source_printed_page',40)):
   m=fixture();m['cells'][0][key]=value
   with self.assertRaises(ValueError):parse(m)
  m=fixture();m['cells'].append(dict(m['cells'][0]))
  with self.assertRaises(ValueError):parse(m)
  m=fixture();m['source_sha256']='b'*64
  with self.assertRaises(ValueError):parse(m)
 def test_cutoff_does_not_create_earlier_quotes(self):
  self.assertEqual(parse(fixture(),end='1964-03-12'),[])
if __name__=='__main__':unittest.main()
