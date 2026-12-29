import io,json,unittest,zipfile,tempfile
from pathlib import Path
from unittest.mock import patch
from backtests.refresh_sources import archive_url,parse_benchmark,parse_prices,collect
class RefreshSourcesTests(unittest.TestCase):
 def test_modern_archive_and_identity(self):
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w') as z:z.writestr('a.csv','TckrSymb,TradDt,OpnPric,HghPric,LwPric,ClsPric,TtlTradgVol,ISIN,SctySrs\nTCS,2026-12-01,1,2,1,2,100,INE467B01029,EQ\n')
  r=parse_prices(b.getvalue(),'a'*64,[dict(symbol='TCS',isin='INE467B01029')],'2026-12-01');self.assertEqual(r[0]['symbol'],'TCS');self.assertEqual(r[0]['native_values']['close'],'2')
  with self.assertRaises(ValueError):parse_prices(b.getvalue(),'a'*64,[dict(symbol='TCS',isin='INE467B01029')],'2026-12-02')
 def test_index_identity_conflicts_empty(self):
  row=dict(EOD_INDEX_NAME='NIFTY 50',EOD_TIMESTAMP='01-DEC-2026',EOD_CLOSE_INDEX_VAL=100)
  self.assertEqual(len(parse_benchmark(json.dumps(dict(data=[row])).encode(),'a'*64,'2026-12-01','2026-12-02')),1)
  for data in [dict(data=[row|dict(EOD_INDEX_NAME='NIFTY 500')]),dict(data=[row,row|dict(EOD_CLOSE_INDEX_VAL=101)]),dict(data=[],totalRecords=1),[]]:
   with self.assertRaises(ValueError):parse_benchmark(json.dumps(data).encode(),'a'*64,'2026-12-01','2026-12-02')
  self.assertEqual(parse_benchmark(b'{"data":[]}','a'*64,'2026-12-01','2026-12-02'),[])
 def test_url_formats(self):
  self.assertIn('BhavCopy_NSE_CM',archive_url('2026-12-01'));self.assertIn('cm01JAN2020',archive_url('2020-01-01'))
 def test_source_refusals_are_records_not_empty_success(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'config/research').mkdir(parents=True);(root/'outputs/universe-readiness-20261215/snapshot').mkdir(parents=True)
   (root/'outputs/universe-readiness-20261215/snapshot/stocks.json').write_text(json.dumps([dict(metadata=dict(symbol='TCS',isin='X'))]))
   (root/'config/research/benchmark_nifty50_v1.json').write_text(json.dumps(dict(observed_to='2026-11-30')))
   p=root/'profile.json';p.write_text(json.dumps(dict(symbols={'TCS':dict(source_end='2026-11-30')})))
   with patch('backtests.refresh_sources.PublicHTTP.get',side_effect=ValueError('HTTP403')):r=collect(root,p,'2026-12-01',workers=2)
   self.assertEqual(r['requests'],3);self.assertTrue(all(x['status']=='UNAVAILABLE' for x in r['receipts']));self.assertEqual(r['stock_rows'],[])
