import csv,io,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.perth_metals import rows,source_date

def fixture(day='2/01/75',bid='3',ask='4'):
 data=[['Market'],['Metal/Currency'],['Priced In'],['Price Type'],['Summary']];values=[day]
 for summary in ('High','Low','Average'):
  for curr in ('USD','AUD'):
   for side in ('Bid','Ask'):
    for i,x in enumerate(('Perth Mint Spot','Gold',curr,side,summary)):data[i].append(x)
    values.append('6' if summary=='High' else '1' if summary=='Low' else bid if side=='Bid' else ask)
 out=io.StringIO();csv.writer(out).writerows(data+[values]);return out.getvalue().encode()
class PerthTests(unittest.TestCase):
 def test_two_digit_century_and_no_monthly_promotion(self):
  self.assertEqual(source_date('1/01/68'),'1968-01-01');self.assertEqual(source_date('1/01/22'),'2022-01-01')
  with self.assertRaises(ValueError):source_date('Jan 68')
 def test_currency_side_average_and_raw_high_low_are_separate(self):
  r=list(rows(fixture(),'GOLD','2015-12-31'));self.assertEqual(len(r),4)
  self.assertEqual(r[0][2],'3');self.assertEqual(r[0][3]['source_daily_high'],'6');self.assertNotIn('close',r[0][3]);self.assertIn(':USD:BID:DAILY_AVERAGE',r[0][0])
 def test_blank_averages_not_filled_from_high_low(self):
  self.assertEqual(list(rows(fixture(bid='',ask=''),'GOLD','2015-12-31')),[])
 def test_source_anomaly_retained_with_flags(self):
  r=list(rows(fixture(bid='8',ask='2'),'GOLD','2015-12-31'))
  self.assertIn('SOURCE_AVERAGE_OUTSIDE_REPORTED_RANGE',r[0][3]['quality_flags']);self.assertIn('SOURCE_AVERAGE_BID_ABOVE_ASK',r[0][3]['quality_flags']);self.assertEqual(r[0][2],'8')
 def test_cutoff_wrong_metal_and_duplicate_fail(self):
  self.assertEqual(list(rows(fixture(),'GOLD','1974-12-31')),[])
  with self.assertRaises(ValueError):list(rows(fixture(),'SILVER','2015-12-31'))
  b=fixture();duplicate=b+b.splitlines()[-1]+b'\n'
  with self.assertRaises(ValueError):list(rows(duplicate,'GOLD','2015-12-31'))
class SilverHeaderTests(unittest.TestCase):
 def test_only_documented_silver_abbreviation_accepted(self):
  data=fixture().replace(b'Gold',b'Silv')
  result=list(rows(data,'SILVER','2015-12-31'))
  self.assertEqual(len(result),4);self.assertEqual(result[0][3]['raw_metal_header'],'Silv')
  with self.assertRaises(ValueError):list(rows(fixture().replace(b'Gold',b'Si'),'SILVER','2015-12-31'))

class QuoteExportTests(unittest.TestCase):
 def test_export_preserves_quote_definition_and_unit_limit(self):
  import tempfile
  from backtests.public_collection import Warehouse
  from backtests.collection_reader import export_csv
  with tempfile.TemporaryDirectory() as directory:
   w=Warehouse(Path(directory));body=b'fixture';cap=w.sources.capture('fixture://quote',body);w.source(cap,body=body)
   sid,day,value,payload=list(rows(fixture(),'GOLD','2015-12-31'))[0]
   w.register(sid,currency='USD',frequency='daily');w.add(sid,day,cap['sha256'],value,**payload);w.db.commit();w.db.close()
   record=list(csv.DictReader(io.StringIO(export_csv(directory,sid).decode('utf-8-sig'))))[0]
   self.assertEqual(record['source_daily_high'],'6');self.assertEqual(record['source_daily_low'],'1');self.assertEqual(record['quote_side'],'bid');self.assertEqual(record['close'],'');self.assertIn('not explicitly stated',record['unit_status'])

if __name__=='__main__':unittest.main()
