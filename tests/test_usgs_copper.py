import sys,unittest,tempfile,io,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.public_collection import Warehouse
from backtests.usgs_copper import rows

class AnnualPeriodTests(unittest.TestCase):
 def test_annual_period_retains_year_without_fabricated_date(self):
  with tempfile.TemporaryDirectory() as d:
   w=Warehouse(Path(d));w.register('ANNUAL',frequency='annual');w.register('DAILY',frequency='daily')
   cap=w.sources.capture('https://example.invalid/data',b'data');w.source(cap,body=b'data')
   w.add('ANNUAL','1900',cap['sha256'],'357',source_year='1900',source_cell='K6');self.assertEqual(w.db.execute('SELECT session FROM observations').fetchone()[0],'1900')
   for sid,year in [('DAILY','1900'),('ANNUAL','0000')]:
    with self.assertRaises(ValueError):w.add(sid,year,cap['sha256'],'357')
   w.db.commit()
   from backtests.collection_reader import export_csv
   import csv
   record=list(csv.DictReader(io.StringIO(export_csv(d,'ANNUAL').decode('utf-8-sig'))))[0]
   self.assertEqual(record['session'],'1900');self.assertEqual(record['frequency'],'annual');self.assertEqual(record['source_cell'],'K6')
   w.db.close()
 def test_actual_published_header_formula_and_duplicate_guards(self):
  # Minimal source-format fixture, not a copy of production source values.
  def fixture(duplicate=False,formula=False):
   sheet='<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
   for index,text in [(1,'COPPER STATISTICS1'),(2,'U.S. GEOLOGICAL SURVEY')]:sheet+=f'<row r="{index}"><c r="A{index}" t="inlineStr"><is><t>{text}</t></is></c></row>'
   sheet+='<row r="5"><c r="A5" t="inlineStr"><is><t>Year</t></is></c><c r="K5" t="inlineStr"><is><t>Unit value ($/t)</t></is></c><c r="L5" t="inlineStr"><is><t>Unit value (98$/t)</t></is></c></row>'
   for row in [6,7] if duplicate else [6]:
    sheet+=f'<row r="{row}"><c r="A{row}"><v>1900</v></c><c r="K{row}">'+('<f>1+1</f>' if formula else '')+f'<v>357</v></c><c r="L{row}"><v>7000</v></c></row>'
   sheet+='</sheetData></worksheet>';out=io.BytesIO()
   with zipfile.ZipFile(out,'w') as z:
    z.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Copper" sheetId="1" r:id="rId1"/></sheets></workbook>')
    z.writestr('xl/_rels/workbook.xml.rels','<Relationships><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>');z.writestr('xl/worksheets/sheet1.xml',sheet)
   return out.getvalue()
  result=list(rows(fixture(),'2026-11-26'));self.assertEqual([r[1] for r in result],['1900','1900']);self.assertEqual([r[2] for r in result],['357','7000'])
  self.assertEqual(list(rows(fixture(),'1899-12-31')),[])
  for body in [fixture(duplicate=True),fixture(formula=True)]:
   with self.assertRaises(ValueError):list(rows(body,'2026-11-26'))
if __name__=='__main__':unittest.main()

class AnnualExportTests(unittest.TestCase):
 def test_year_and_source_cell_export_preserves_annual_period(self):
  import csv,json
  from backtests.collection_reader import export_csv
  with tempfile.TemporaryDirectory() as d:
   w=Warehouse(Path(d));w.register('YEAR',frequency='annual');cap=w.sources.capture('https://example.invalid/data',b'data');w.source(cap,body=b'data')
   w.add('YEAR','1900',cap['sha256'],'357',frequency='annual',source_year='1900',source_sheet='Copper',source_cell='K6',period_definition='Calendar year',inflation_basis='Nominal')
   w.db.commit();w.db.close()
   r=list(csv.DictReader(io.StringIO(export_csv(d,'YEAR').decode('utf-8-sig'))))[0]
   self.assertEqual(r['session'],'1900');self.assertEqual(r['source_cell'],'K6');self.assertEqual(r['frequency'],'annual');self.assertEqual(r['close'],'')
