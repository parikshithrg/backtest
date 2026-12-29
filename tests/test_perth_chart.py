import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.perth_chart import rows,chart_url
class PerthChartTests(unittest.TestCase):
 def test_timestamp_side_mid_are_source_values_not_average_close(self):
  b=b'DateTime,Offer,Mid,Bid\r\n11/27/2021 13:59:59,12,10.1,9\r\n'
  r=list(rows(b,'Gold','USD','2021-11-27'));self.assertEqual(len(r),3);self.assertEqual(r[1][2],'10.1');self.assertIn(':PERTH_CHART:',r[0][0]);self.assertNotIn('close',r[0][3]);self.assertEqual(r[0][3]['source_timestamp'],'11/27/2021 13:59:59')
 def test_blank_mid_is_not_computed_and_weekend_not_filtered(self):
  r=list(rows(b'DateTime,Offer,Mid,Bid\n11/27/2021 13:59:59,12,,9\n','Silver','AUD','2021-11-27'));self.assertEqual(len(r),2);self.assertTrue(all(x[1]=='2021-11-27' for x in r))
 def test_cutoff_duplicate_schema_and_instrument_guards(self):
  b=b'DateTime,Offer,Mid,Bid\n11/27/2021 13:59:59,12,10,9\n'
  self.assertEqual(list(rows(b,'Gold','USD','2021-11-26')),[])
  for bad in [b+b.splitlines()[-1]+b'\n',b.replace(b'DateTime',b'Date'),b.replace(b',12,',b',NaN,')]:
   with self.assertRaises(ValueError):list(rows(bad,'Gold','USD','2021-11-27'))
  with self.assertRaises(ValueError):chart_url('Copper','USD')
 def test_crossed_quotes_retained_flagged_no_repair(self):
  r=list(rows(b'DateTime,Offer,Mid,Bid\n11/27/2021 13:59:59,9,10,12\n','Gold','USD','2021-11-27'));self.assertEqual(r[0][2],'9');self.assertIn('SOURCE_CHART_QUOTE_ORDER_INCONSISTENT',r[0][3]['quality_flags'])
if __name__=='__main__':unittest.main()

class ChartExportTests(unittest.TestCase):
 def test_csv_retains_raw_timestamp_and_aggregation_limit(self):
  import tempfile,csv,io
  from backtests.public_collection import Warehouse
  from backtests.collection_reader import export_csv
  with tempfile.TemporaryDirectory() as directory:
   w=Warehouse(Path(directory));b=b'DateTime,Offer,Mid,Bid\n11/27/2021 13:59:59,12,10,9\n'
   cap=w.sources.capture('https://example.invalid/chart.csv',b);w.source(cap,body=b)
   r=list(rows(b,'Gold','USD','2021-11-27'))[0];sid,day,value,payload=r
   w.register(sid,asset_class='commodity');w.add(sid,day,cap['sha256'],value,**payload);w.db.commit();w.db.close()
   result=list(csv.DictReader(io.StringIO(export_csv(directory,sid).decode('utf-8-sig'))))[0]
   self.assertEqual(result['source_timestamp'],'11/27/2021 13:59:59');self.assertIn('not established',result['aggregation_status']);self.assertEqual(result['close'],'')
