"""Known notice fixtures: suppress holidays, retain special opens, fail conflicts."""
from pathlib import Path
import csv,hashlib,io,json,sys,tempfile,unittest,zipfile
from datetime import date,timedelta
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.collection_calendar import load_notices,request_candidates

class CollectionCalendarTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        p=self.root/'source.pdf';p.write_bytes(b'%PDF-fixture')
        self.record=dict(schema='collection-calendar-notices-v1',exchange='NSE',segment='CM',year=2026,
            source_documents={'notice':dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),issued_on='2025-12-12')},
            events=[dict(date='2026-11-24',status='CLOSED',source_references=['notice']),dict(date='2026-11-08',status='SPECIAL_OPEN',source_references=['notice'])])
        self.path=self.root/'nse_cm_2026.json';self.save()
    def save(self):self.path.write_text(json.dumps(self.record))
    def test_holiday_suppressed_sunday_added_and_other_year_preserved(self):
        rows,review=request_candidates({'2026-11-24','2026-11-09','2025-11-24'},'2025-01-01','2026-11-27',self.root)
        self.assertEqual(rows,{'2026-11-08','2026-11-09','2025-11-24'})
        self.assertEqual(review['suppressed_confirmed_closures'],['2026-11-24'])
    def test_cutoff_and_empty_registry_preserve_candidates(self):
        rows,_=request_candidates({'2026-01-02'},'2026-01-01','2026-02-01',self.root)
        self.assertEqual(rows,{'2026-01-02'})
        rows,_=request_candidates({'1995-01-02'},'1995-01-01','1995-02-01',self.root/'absent')
        self.assertEqual(rows,{'1995-01-02'})
    def test_observed_closure_stops_instead_of_deleting_evidence(self):
        with self.assertRaisesRegex(ValueError,'Observed archive conflicts'):
            request_candidates({'2026-11-24'},'2026-01-01','2026-12-31',self.root,observed={'2026-11-24'})
    def test_checksum_wrong_scope_and_missing_provenance_rejected(self):
        original=json.loads(json.dumps(self.record))
        for mutation in ('checksum','scope','reference','year'):
            self.record=json.loads(json.dumps(original))
            if mutation=='checksum':self.record['source_documents']['notice']['sha256']='0'*64
            if mutation=='scope':self.record['segment']='FO'
            if mutation=='reference':self.record['events'][0]['source_references']=['unknown']
            if mutation=='year':self.record['events'][0]['date']='2025-11-24'
            self.save()
            with self.assertRaises(ValueError):load_notices(self.path)
    def test_duplicate_dates_fail_within_and_across_files(self):
        self.record['events'].append(self.record['events'][0]);self.save()
        with self.assertRaises(ValueError):load_notices(self.path)
        self.record['events'].pop();self.save();(self.root/'nse_cm_duplicate.json').write_text(self.path.read_text())
        with self.assertRaises(ValueError):request_candidates(set(),'2026-01-01','2026-12-31',self.root)
    def test_explicit_html_notice_preserves_source_hash_checks(self):
        document=self.record['source_documents']['notice'];p=self.root/'notice.html'
        p.write_bytes(b'<html><body>Original dated notice</body></html>')
        document.update(path=str(p),format='html',sha256=hashlib.sha256(p.read_bytes()).hexdigest());self.save()
        self.assertEqual(len(load_notices(self.path)),2)
        p.write_bytes(b'<html><body>Changed content</body></html>')
        with self.assertRaisesRegex(ValueError,'checksum'):load_notices(self.path)
    def test_undeclared_html_and_invalid_source_formats_are_rejected(self):
        document=self.record['source_documents']['notice'];p=Path(document['path'])
        for body,kind in [(b'<html>notice</html>','pdf'),(b'not HTML','html'),(b'%PDF-fixture','unknown')]:
            p.write_bytes(body);document.update(format=kind,sha256=hashlib.sha256(body).hexdigest());self.save()
            with self.assertRaises(ValueError):load_notices(self.path)
    def test_declared_legacy_originals_require_signature_and_hash(self):
        document=self.record['source_documents']['notice'];p=Path(document['path'])
        for kind,body in [('mswrite',b'\x31\xbe\x00\x00legacy notice'),('word_ole',b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'+'WordDocument'.encode('utf-16le'))]:
            p.write_bytes(body);document.update(format=kind,sha256=hashlib.sha256(body).hexdigest());self.save()
            self.assertEqual(len(load_notices(self.path)),2)
            p.write_bytes(body+b'changed')
            with self.assertRaises(ValueError):load_notices(self.path)
    def test_non_word_compound_file_is_not_a_word_notice(self):
        document=self.record['source_documents']['notice'];p=Path(document['path']);body=b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1unrelated stream'
        p.write_bytes(body);document.update(format='word_ole',sha256=hashlib.sha256(body).hexdigest());self.save()
        with self.assertRaises(ValueError):load_notices(self.path)
    def test_collector_requests_special_sunday_and_preserves_holiday_failure(self):
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
        import collect_public_data as module
        prices=self.root/'data/processed/RELIANCE/daily_prices_nse.csv'
        prices.parent.mkdir(parents=True);prices.write_text('session_date\n2026-11-06\n')
        collector=module.Collector(self.root/'warehouse','2026-11-27')
        registry=collector.w.root/'calendar_evidence';registry.mkdir()
        (registry/'nse_cm_2026.json').write_text(json.dumps(self.record))
        original='{"error":"HTTP 404 original evidence"}'
        collector.w.db.execute('INSERT INTO archive_requests VALUES(?,?,?)',('2026-11-24','UNAVAILABLE',original));collector.w.db.commit()
        available=set();day=date(1994,11,3)
        while day<=date(2026,11,27):
            if day.isoformat() not in ('2026-11-08','2026-11-24'):available.add(day.isoformat())
            day+=timedelta(days=1)
        calls=[]
        def get(url,**kwargs):
            calls.append(url)
            self.assertIn('20261108',url)
            body=io.BytesIO()
            with zipfile.ZipFile(body,'w') as archive:
                archive.writestr('prices.csv','TckrSymb,SctySrs,TradDt,OpnPric,HghPric,LwPric,ClsPric,TtlTradgVol,PrvsClsgPric,ISIN\nTEST,EQ,2026-11-08,10,12,9,11,100,10,INE123\n')
            return collector.w.sources.capture(url,body.getvalue())
        try:
            with patch.object(module,'ROOT',self.root),patch.object(module.PublicHTTP,'get',side_effect=get):
                collector.missing_archives([dict(symbol='TEST',isin='INE123')],'snapshot',available,workers=1)
            self.assertEqual(len(calls),1)
            self.assertEqual(collector.w.db.execute('SELECT session,value FROM observations').fetchall(),[('2026-11-08','11')])
            self.assertEqual(collector.w.db.execute('SELECT status,detail FROM archive_requests WHERE session=?',('2026-11-24',)).fetchone(),('UNAVAILABLE',original))
        finally:collector.w.db.close()
