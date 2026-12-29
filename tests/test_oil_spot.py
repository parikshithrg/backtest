import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.oil_spot import fred_spot_rows,eia_spot_rows
class OilSpotTests(unittest.TestCase):
 def test_negative_spot_preserved_flagged_not_ohlc(self):
  r=list(fred_spot_rows(b'observation_date,DCOILWTICO\n2020-04-20,-36.98\n','DCOILWTICO','2020-04-20'))[0]
  self.assertEqual(r[1],'-36.98');self.assertEqual(r[2]['quality_flags'],['NONPOSITIVE_SOURCE_SPOT_VALUE']);self.assertNotIn('close',r[2]);self.assertNotIn('rate_definition',r[2])
 def test_missing_values_and_cutoff(self):
  r=list(fred_spot_rows(b'observation_date,DCOILWTICO\n2020-01-01,.\n2020-01-02,61.17\n','DCOILWTICO','2020-01-01'))
  self.assertEqual([(x[0],x[1]) for x in r],[('2020-01-01',None)])
 def test_bad_schema_duplicate_nonfinite_and_empty_fail(self):
  for b in [b'date,DCOILWTICO\n2020-01-01,1\n',b'observation_date,DCOILWTICO\n',b'observation_date,DCOILWTICO\n2020-01-01,NaN\n',b'observation_date,DCOILWTICO\n2020-01-01,1\n2020-01-01,2\n']:
   with self.assertRaises(ValueError):list(fred_spot_rows(b,'DCOILWTICO','2020-01-01'))
 def test_year_boundary_and_missing_cells(self):
  b=b'<table><tr><td>1985 Dec-30 to Jan- 3</td><td></td><td></td><td></td><td>25.56</td><td>26.00</td></tr></table>'
  r=eia_spot_rows(b,'1986-01-02');self.assertEqual(r['1986-01-02'],'25.56');self.assertIsNone(r['1985-12-30']);self.assertNotIn('1986-01-03',r)
 def test_invalid_html_weekday_or_shape_fail(self):
  for b in [b'<html>Error</html>',b'<tr><td>2020 Jan- 7 to Jan-11</td><td>1</td><td>2</td><td>3</td><td>4</td><td>5</td></tr>',b'<tr><td>2020 Jan- 6 to Jan-10</td><td>1</td></tr>']:
   with self.assertRaises(ValueError):eia_spot_rows(b,'2020-01-10')
if __name__=='__main__':unittest.main()

class OilSpotImportGateTests(unittest.TestCase):
 def test_mismatch_does_not_import_and_matching_series_stays_idempotent(self):
  import tempfile,json
  from unittest.mock import patch
  sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
  from collect_public_data import Collector
  with tempfile.TemporaryDirectory() as directory:
   c=Collector(Path(directory),'2020-01-06')
   def fetch(url):
    if 'fredgraph' in url:
     code='DCOILWTICO' if 'DCOILWTICO' in url else 'DCOILBRENTEU'
     body=('observation_date,'+code+'\n2020-01-06,1\n').encode()
    else:
     first='2' if 'RWTCD' in url else '1'
     body=('<table><tr><td>2020 Jan- 6 to Jan-10</td><td>'+first+'</td><td></td><td></td><td></td><td></td></tr></table>').encode()
    cap=c.w.sources.capture(url,body);c.w.source(cap,body=body);return body,cap
   try:
    with patch.object(c,'fetch',side_effect=fetch),patch.object(c,'update'):
     results=c.oil_spot()
     self.assertEqual([r['status'] for r in results],['FAILED','PASSED'])
     self.assertEqual(c.w.db.execute("SELECT COUNT(*) FROM observations WHERE series_id='SPOT:WTI:EIA_FRED'").fetchone()[0],0)
     self.assertEqual(c.w.db.execute("SELECT value FROM observations WHERE series_id='SPOT:BRENT:EIA_FRED'").fetchone()[0],'1')
     replay=c.oil_spot();self.assertEqual(replay[1]['inserted'],0)
   finally:c.w.db.close()
