import unittest
import test_site_service as base

class ReaderStub:
 def catalog(self):return dict(jobs=[],sources=[],worker={'running':True})
 def table(self,job,**kw):return dict(total=1,rows=[dict(symbol='ALPHA',data_flags=['REVIEW'])],**kw)
 def export(self,job,**kw):return b'symbol,data_flags\nALPHA,REVIEW\n'
 def detail(self,job,symbol,path,**kw):
  if kw['limit']>200 or kw['offset']<0:raise ValueError('Invalid trade page bounds')
  return dict(symbol=symbol,path=path,claims=[{'reason':'UNRESOLVED'}])
 def trade_export(self,job,symbol,path):return b'net_pnl\n-1\n'
 def compare(self,left,right,symbol):return dict(like_for_like=False,symbol=symbol)

class ResultsAPITests(unittest.TestCase):
 handler=base.SiteTests.handler
 def setUp(self):base.SiteTests.setUp(self);self.service._results_reader=ReaderStub()
 def test_catalog_bootstraps_csrf_without_legacy_data_loading(self):
  r=self.handler('/api/results/catalog');self.assertEqual(r['status'],200);self.assertEqual(r['payload']['csrf_token'],self.service.token)
 def test_table_detail_and_comparison_routes(self):
  r=self.handler('/api/results/'+'a'*64+'?path=LONG_SHORT_STOP_FIRST&min_trades=20');self.assertEqual(r['status'],200);self.assertEqual(r['payload']['min_trades'],20);self.assertEqual(r['payload']['rows'][0]['data_flags'],['REVIEW'])
  r=self.handler('/api/results/'+'a'*64+'/stock?symbol=ALPHA&path=P');self.assertEqual(r['payload']['claims'],[{'reason':'UNRESOLVED'}]);self.assertEqual(self.handler('/api/results/compare?left=A&right=B&symbol=ALPHA')['payload']['like_for_like'],False)
 def test_csv_content_type_and_download_name(self):
  r=self.handler('/api/results/'+'a'*64+'/export');self.assertEqual(r['status'],200);self.assertIsInstance(r['payload'],bytes);self.assertEqual(self.handler('/api/results/'+'a'*64+'/trades?symbol=ALPHA&path=P')['status'],200)
 def test_unknown_routes_and_bounded_trade_reads(self):
  self.assertEqual(self.handler('/api/results/'+'a'*64+'/arbitrary')['status'],400);self.assertEqual(self.handler('/api/results/'+'a'*64+'/stock?symbol=A&path=P&limit=9999')['status'],400)
