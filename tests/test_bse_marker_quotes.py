import csv,io,unittest
from backtests.bse_marker_quotes import marker_rows,HEADER

def fixture(markers=('@','')):
 out=io.StringIO();w=csv.writer(out);w.writerow(HEADER)
 for i,m in enumerate(markers):w.writerow(['5-November-2001','18.00','18.00','17.55','17.55','17.69','465','10','8228.00','','','0.45','-0.45',m])
 return out.getvalue().encode()
class MarkerQuoteTests(unittest.TestCase):
 def test_forms_separate_and_native_cells_retained(self):
  rows=marker_rows(fixture(),'532400',['2001-11-05'],'a'*64)
  self.assertEqual([r[0] for r in rows],['BSE_MARKER:532400:AT','BSE_MARKER:532400:UNMARKED'])
  self.assertEqual(rows[0][3]['source_csv_line'],2);self.assertEqual(rows[0][3]['raw_row_cells'][13],'@');self.assertEqual(rows[1][3]['marker_interpretation'],'unmarked_form_unverified')
  self.assertTrue(all(not r[3]['ordinary_bse_admitted'] and not r[3]['preferred_quote'] and not r[3]['marker_historical_definition_certified'] and r[3]['raw_isin'] is None for r in rows))
 def test_ambiguous_duplicate_marker_or_unknown_marker_rejected(self):
  for markers in [('@','@'),('*','')]:
   with self.assertRaises(ValueError):marker_rows(fixture(markers),'532400',['2001-11-05'],'a'*64)
 def test_schema_and_working_scope_checked(self):
  with self.assertRaises(ValueError):marker_rows(fixture().replace(b'Close Price',b'Unknown Close'),'532400',['2001-11-05'],'a'*64)
  with self.assertRaises(ValueError):marker_rows(fixture(),'532400',['1999-11-05'],'a'*64)
