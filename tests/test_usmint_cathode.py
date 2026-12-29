import unittest,json,sys
from pathlib import Path
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.usmint_cathode import reviewed_rows,DEFINITIONS,expected_definition,BASES
from backtests.usmint_copper import SERIES,UNIT

def fixture(day='1968-04-01',lo='41.85',hi='41.875',status='VERIFIED_RANGE'):
 d=date.fromisoformat(day);page=(51 if d.day<=16 else 52) if d.year==1967 else (52 if d.day<=16 else 53)
 return dict(schema='reviewed-usmint-copper-table-v3',source_sha256='a'*64,unit=UNIT,definitions=DEFINITIONS,cells=[dict(session=day,year=d.year,month=d.month,day=d.day,source_pdf_page=page,source_printed_page=page-11,source_table='f' if d.year==1967 else 'g',source_row=d.day,definition_id=expected_definition(day),lower=lo,upper=hi,status=status,source_cell_text=None if lo is None else lo+'–'+hi,review_method='Synthetic fixture')],source_capture=dict(url='https://example.org/report.pdf'))
def parse(m,end='1968-12-31'):return list(reviewed_rows(json.dumps(m).encode(),'a'*64,end))
class CathodeTests(unittest.TestCase):
 def test_caption_boundary_uses_separate_series_and_literal_bounds(self):
  a=parse(fixture());b=parse(fixture('1968-04-02','41.00','41.875'))
  self.assertNotEqual(a[0][0],b[0][0]);self.assertEqual([r[2] for r in a],['41.85','41.875']);self.assertEqual([r[2] for r in b],['41.00','41.875']);self.assertIn('full-plated',a[0][3]['rate_definition']);self.assertTrue(b[0][3]['rate_definition'].endswith('full-plate'))
 def test_printed_march_point_is_not_reconstructed_as_a_range(self):
  r=parse(fixture('1968-03-27','41.85','41.85','VERIFIED_POINT'));self.assertEqual(len(r),1);self.assertEqual(r[0][0],BASES['delivered_cathode_full_plated']);self.assertNotIn('quoted_range_upper',r[0][3]);self.assertNotIn('close',r[0][3])
 def test_january1967_old_point_and_new_cathode_differ(self):
  old=parse(fixture('1967-01-03','36','36','VERIFIED_POINT'));new=parse(fixture('1967-01-09','37','37.875'));self.assertEqual(old[0][0],SERIES);self.assertNotEqual(old[0][0],new[0][0])
 def test_definition_drift_date_and_page_mismatch_rejected(self):
  for key,value in (('definition_id','cathode_full_plated'),('source_pdf_page',53),('day',2)):
   m=fixture();m['cells'][0][key]=value
   with self.assertRaises(ValueError):parse(m)
  m=fixture();m['definitions']=dict(DEFINITIONS,extra='Not reviewed')
  with self.assertRaises(ValueError):parse(m)
 def test_nonprice_and_invalid_interval(self):
  self.assertEqual(parse(fixture(lo=None,hi=None,status='SOURCE_NO_QUOTE')),[])
  with self.assertRaises(ValueError):parse(fixture(lo='42',hi='41'))
  m=fixture();m['cells'].append(dict(m['cells'][0]))
  with self.assertRaises(ValueError):parse(m)
 def test_cutoff_keeps_later_caption_out(self):
  self.assertEqual(parse(fixture(),end='1968-03-31'),[])
if __name__=='__main__':unittest.main()
