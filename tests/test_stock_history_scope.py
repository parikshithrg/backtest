"""Working views retain raw history and leave non-stock series unchanged."""
import csv,io,json,tempfile,unittest
from pathlib import Path
from backtests.public_collection import Warehouse
from backtests.collection_reader import read_report,series_page,export_csv
from backtests.stock_history_scope import STOCK_START

class StockScopeTests(unittest.TestCase):
 def test_boundary_later_listing_archive_and_macro_preservation(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);w=Warehouse(root);cap=w.sources.capture('https://example.test/source',b'raw');w.source(cap,body=b'raw')
   for sid,kind in [('NSE:OLD','equity'),('NSE:NEW','equity'),('BSE:1','equity_alternate_exchange'),('HIST:1','equity_historical_security'),('AE:1','equity_alternate_market_segment'),('RAW:1','historical_market_segment_security'),('FX:1','forex'),('COM:1','commodity'),('INDEX:1','index')]:
    w.register(sid,asset_class=kind)
    for day in (['2020-01-01'] if sid=='NSE:NEW' else ['1999-12-31','2000-01-01','2000-01-03']):w.add(sid,day,cap['sha256'],'10')
   w.db.commit();before=list(w.db.execute('SELECT * FROM observations ORDER BY series_id,session'))
   (root/'coverage.json').write_text(json.dumps(w.summary()));(root/'stock_history_scope.json').write_text(json.dumps(dict(stock_start=STOCK_START,preserve_archived_observations=True)))
   rows={s['series_id']:s for s in read_report(root)['series']}
   for sid in ['NSE:OLD','BSE:1','HIST:1','AE:1','RAW:1']:
    self.assertEqual(rows[sid]['first'],'2000-01-01');self.assertEqual(rows[sid]['archived_first'],'1999-12-31')
    self.assertEqual(series_page(root,sid)['total_versions'],2)
    records=list(csv.DictReader(io.StringIO(export_csv(root,sid).decode('utf-8-sig'))))
    self.assertEqual([r['session'] for r in records],['2000-01-01','2000-01-03'])
    self.assertEqual(series_page(root,sid,include_archived=True)['total_versions'],3);self.assertIn(b'1999-12-31',export_csv(root,sid,include_archived=True))
   self.assertEqual(rows['NSE:NEW']['first'],'2020-01-01')
   for sid in ['FX:1','COM:1','INDEX:1']:
    self.assertEqual(rows[sid]['first'],'1999-12-31');self.assertEqual(series_page(root,sid)['total_versions'],3)
   self.assertEqual(before,list(w.db.execute('SELECT * FROM observations ORDER BY series_id,session')));w.db.close()
