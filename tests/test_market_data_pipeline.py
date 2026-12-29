"""Foundation checks: identity, provenance, quarantine and study admission."""
from datetime import date
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import DatasetStore,encoded
from backtests.market_provider import resolve_master,windows,PublicHTTP,NSEProvider,SourceError
from backtests.local_market_provider import LocalCSVProvider
from backtests.data_pipeline import DataPipeline,PullRequest,inspect_dataset,compare_datasets
from backtests.data_validation import validate,as_market_bar
from backtests.study_inputs import StudySpec,StudyRegistry,prepare_study
from backtests.execution import Config,run

MASTER=b'SYMBOL,NAME OF COMPANY,SERIES,DATE OF LISTING,ISIN NUMBER\nTEST,Test Industries Limited,EQ,01-JAN-2020,INE000000001\n'
PRICES='symbol,series,session,open,high,low,close,volume,previous_close\nTEST,EQ,2020-01-02,100,105,99,103,1000,100\nTEST,EQ,2020-01-03,103,110,102,108,2000,103\n'
dt=date.fromisoformat


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name);self.store=DatasetStore(self.folder/'store')
        (self.folder/'master.csv').write_bytes(MASTER)
        (self.folder/'prices.csv').write_text(PRICES)
    def provider(self):
        return LocalCSVProvider(self.store,self.folder/'master.csv',self.folder/'prices.csv')
    def pull(self,provider=None):
        return DataPipeline(self.store,provider or self.provider()).pull(
            PullRequest('NSE:TEST',dt('2020-01-03'),dt('2020-01-03'),dt('2020-01-01')))
    def test_exact_identity_resolution(self):
        for query in ('test','NSE:TEST','Test Industries Limited'):
            self.assertEqual(resolve_master(MASTER,query)['isin'],'INE000000001')
        for query in ('BSE:TEST','Tes','unknown'):
            with self.assertRaises(SourceError):resolve_master(MASTER,query)
        with self.assertRaises(SourceError):resolve_master(MASTER+MASTER.splitlines()[1]+b'\n','TEST')
        with self.assertRaises(SourceError):resolve_master(b'<html>Denied</html>','TEST')
    def test_window_coverage_and_cutoff(self):
        chunks=list(windows(dt('2020-01-01'),dt('2020-05-31')))
        self.assertEqual(sum((b-a).days+1 for a,b in chunks),152)
        self.assertTrue(all((b-a).days<75 for a,b in chunks))
        self.assertEqual(chunks[1][0].toordinal(),chunks[0][1].toordinal()+1)
        with self.assertRaises(ValueError):PullRequest('TEST',dt('2020-01-04'),dt('2020-01-03'))
    def test_offline_pull_and_immutable_study_handoff(self):
        dataset=self.pull();report=inspect_dataset(self.store,dataset)['validation']
        self.assertEqual(report['rows_stored'],2)
        self.assertFalse(report['capabilities']['verified_calendar'])
        self.assertEqual(report['extra_sessions'],[])
        prepared=prepare_study(self.store,dataset,StudySpec('close-only',2))
        self.assertEqual(str(prepared.records[-1]['close']),'108')
        self.assertEqual(set(prepared.records[0]),{'session','close'})
        with self.assertRaises(TypeError):prepared.records[0]['close']=0
        registry=StudyRegistry();registry.register(StudySpec('count',2),lambda p:len(p.records),version='1')
        self.assertEqual(registry.run(self.store,dataset,'count')['result'],2)
    def test_corruption_and_path_traversal_fail(self):
        dataset=self.pull()
        with self.assertRaises(ValueError):self.store.load('../dataset')
        (self.store.root/'datasets'/dataset/'bars.jsonl').write_text('corrupt')
        with self.assertRaisesRegex(ValueError,'integrity'):prepare_study(self.store,dataset,StudySpec('test'))
    def test_raw_capture_corruption_also_blocks(self):
        dataset=self.pull();info=inspect_dataset(self.store,dataset)
        capture=info['metadata']['captures'][0]
        self.store.object_path(capture['sha256']).write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError,'integrity'):self.store.load(dataset)
    def test_bad_ohlc_quarantines_and_never_calls_runner(self):
        (self.folder/'prices.csv').write_text(PRICES.replace('100,105,99,103','100,101,99,103'))
        dataset=self.pull();self.assertEqual(inspect_dataset(self.store,dataset)['validation']['status'],'REJECTED')
        called=[];registry=StudyRegistry()
        registry.register(StudySpec('test'),lambda p:called.append(p),version='1')
        with self.assertRaisesRegex(ValueError,'quarantined'):registry.run(self.store,dataset,'test')
        self.assertFalse(called)
    def test_failed_source_records_job_without_dataset(self):
        class Failed(LocalCSVProvider):
            def actions(self,*args,**kwargs):raise SourceError('source unavailable')
        provider=Failed(self.store,self.folder/'master.csv',self.folder/'prices.csv')
        with self.assertRaises(SourceError):self.pull(provider)
        job=json.loads(next((self.store.root/'jobs').glob('*.json')).read_text())
        self.assertEqual(job['status'],'FAILED');self.assertNotIn('dataset_id',job)
        self.assertFalse((self.store.root/'datasets').exists())
    def test_revised_data_new_version_and_semantic_diff(self):
        before=self.pull()
        (self.folder/'prices.csv').write_text(PRICES.replace('102,108,2000','102,109,2000'))
        after=self.pull();diff=compare_datasets(self.store,before,after)
        self.assertNotEqual(before,after)
        self.assertEqual(diff['changed'][0]['fields'],['close'])
        self.assertFalse(diff['actions_changed']);self.store.load(before)
    def test_history_and_strict_study_requirements_block(self):
        dataset=self.pull()
        for spec in (StudySpec('x',3),StudySpec('x',required_capabilities=('verified_calendar',)),
                     StudySpec('x',reject_warning_codes=('CALENDAR_NOT_AUTHORITATIVELY_VERIFIED',)),
                     StudySpec('x',kind='historical_execution')):
            with self.assertRaises(ValueError):prepare_study(self.store,dataset,spec)
        with self.assertRaises(ValueError):StudySpec('x',required_fields='close')
    def test_real_bars_cannot_enter_synthetic_execution(self):
        dataset=self.pull();_,files=self.store.load(dataset)
        bars=[as_market_bar(json.loads(line)) for line in files['bars.jsonl'].splitlines()]
        with self.assertRaisesRegex(ValueError,'historical data'):
            run(bars,[b.session for b in bars],[],Config(1000,0,0,'0.05',0))
    def test_duplicate_conflicts_nonfinite_identity_and_calendar(self):
        instrument=resolve_master(MASTER,'TEST');provider=self.provider()
        rows,_=provider.prices(instrument,dt('2020-01-01'),dt('2020-01-03'))
        args=(instrument,dt('2020-01-01'),dt('2020-01-03'),dt('2020-01-03'),
              {'basis':'verified_exchange_calendar','sessions':['2020-01-02','2020-01-03']})
        bars,report=validate(rows+[dict(rows[0])],*args)
        self.assertEqual(len(bars),2);self.assertFalse(report['errors']);self.assertTrue(report['capabilities']['verified_calendar'])
        for change in ({'close':'104'},{'close':'NaN'},{'symbol':'OTHER'},{'volume':'1.5'}):
            _,report=validate(rows+[dict(rows[0],**change)],*args)
            self.assertTrue(report['errors'])
    def test_known_conflict_is_field_scoped(self):
        provider=self.provider();issue=dict(symbol='TEST',exchange='NSE',session='2020-01-02',fields=['low'])
        dataset=DataPipeline(self.store,provider,[issue]).pull(PullRequest('TEST',dt('2020-01-03'),dt('2020-01-03'),dt('2020-01-01')))
        prepare_study(self.store,dataset,StudySpec('close'))
        with self.assertRaisesRegex(ValueError,'source conflict'):
            prepare_study(self.store,dataset,StudySpec('range',required_fields=('low',)))
    def test_http_cache_refresh_and_refusal(self):
        http=PublicHTTP(self.store)
        with patch.object(http,'_request',return_value=(b'one',200,'text/plain','https://example.test')),patch('backtests.market_provider.time.sleep'):
            first=http.get('https://example.test')
        with patch.object(http,'_request',side_effect=AssertionError('should reuse cache')):
            self.assertEqual(http.get('https://example.test'),first)
        with patch.object(http,'_request',return_value=(b'two',200,'text/plain','https://example.test')),patch('backtests.market_provider.time.sleep'):
            second=http.get('https://example.test',refresh=True)
        self.assertNotEqual(first['sha256'],second['sha256']);self.assertEqual(self.store.read_capture(first),b'one')
        with patch.object(http,'_request',side_effect=HTTPError('https://example.test',403,'Forbidden',{},io.BytesIO())) as request:
            with self.assertRaisesRegex(SourceError,'HTTP 403'):http.get('https://example.test',refresh=True)
            self.assertEqual(request.call_count,1)
    def test_resume_uses_verified_completed_request_cache(self):
        http=PublicHTTP(self.store);calls=[];failed=[False]
        row=dict(CH_SYMBOL='TEST',CH_SERIES='EQ',mTIMESTAMP='02-Jan-2020',CH_OPENING_PRICE=100,
                 CH_TRADE_HIGH_PRICE=105,CH_TRADE_LOW_PRICE=99,CH_CLOSING_PRICE=103,
                 CH_PREVIOUS_CLS_PRICE=100,CH_TOT_TRADED_QTY=1000)
        def request(url):
            calls.append(url)
            if 'EQUITY_L' in url:body=MASTER
            elif 'generateSecurity' in url:body=encoded({'data':[row]})
            elif 'corporates' in url:
                if not failed[0]:
                    failed[0]=True;raise OSError('interrupted source')
                body=encoded([])
            else:body=encoded({'data':[{'EOD_TIMESTAMP':'02-Jan-2020'}]})
            return body,200,'application/json',url
        with patch.object(http,'_request',side_effect=request),patch('backtests.market_provider.time.sleep'):
            pipeline=DataPipeline(self.store,NSEProvider(http,self.store))
            args=PullRequest('TEST',dt('2020-01-03'),dt('2020-01-03'),dt('2020-01-01'))
            with self.assertRaises(SourceError):pipeline.pull(args)
            dataset=pipeline.pull(args)
        self.store.load(dataset)
        self.assertEqual(sum('generateSecurity' in u for u in calls),1)
        self.assertEqual(sum('EQUITY_L' in u for u in calls),1)
        self.assertEqual(sum('corporates' in u for u in calls),2)
        self.assertEqual(sorted(json.loads(p.read_text())['status'] for p in (self.store.root/'jobs').glob('*.json')),
                         ['COMPLETE','FAILED'])

    def test_nse_close_field_schema_and_truncation(self):
        store=self.store
        class HTTP:
            body=b'{}'
            def get(self,url,**kw):return store.capture(url,self.body)
        http=HTTP();provider=NSEProvider(http,store);instrument=resolve_master(MASTER,'TEST')
        row=dict(CH_SYMBOL='TEST',CH_SERIES='EQ',mTIMESTAMP='02-Jan-2020',CH_OPENING_PRICE=100,
                 CH_TRADE_HIGH_PRICE=105,CH_TRADE_LOW_PRICE=99,CH_CLOSING_PRICE=103,
                 CH_LAST_TRADED_PRICE=104,CH_PREVIOUS_CLS_PRICE=100,CH_TOT_TRADED_QTY=1000)
        http.body=encoded({'data':[row]});bars,_=provider.prices(instrument,dt('2020-01-01'),dt('2020-01-03'))
        self.assertEqual(bars[0]['close'],103)
        for body in (b'<html>challenge</html>',b'{}',encoded({'data':[row],'totalRecords':2})):
            http.body=body
            with self.assertRaises(SourceError):provider.prices(instrument,dt('2020-01-01'),dt('2020-01-03'))


if __name__=='__main__':unittest.main()
