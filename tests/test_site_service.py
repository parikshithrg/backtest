"""Dedicated site's data/admission integration and request boundary checks."""
from datetime import date
from email.message import Message
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('backtests_site', ROOT/'site/server.py')
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)
from backtests.data_pipeline import DataPipeline, PullRequest
from backtests.local_market_provider import LocalCSVProvider
from backtests.data_store import atomic_json


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.service = site.SiteService(self.root/'store', self.root/'runs')
        (self.root/'master.csv').write_text('SYMBOL,NAME OF COMPANY,SERIES,DATE OF LISTING,ISIN NUMBER\nTEST,Test Limited,EQ,01-JAN-2020,INE000000001\n')
        (self.root/'prices.csv').write_text('symbol,series,session,open,high,low,close,volume,previous_close\nTEST,EQ,2020-01-02,100,105,99,103,1000,100\nTEST,EQ,2020-01-03,103,110,102,108,2000,103\n')
        provider = LocalCSVProvider(self.service.store, self.root/'master.csv', self.root/'prices.csv')
        self.dataset = DataPipeline(self.service.store,provider).pull(PullRequest('TEST',date(2020,1,3),date(2020,1,3),date(2020,1,1)))

    def handler(self, path='/', method='GET', body=None, headers=None):
        handler = object.__new__(site.Handler)
        handler.server = SimpleNamespace(service=self.service,server_port=8521)
        handler.path = path
        handler.headers = Message()
        handler.headers['Host'] = '127.0.0.1:8521'
        handler.headers['Content-Type'] = 'application/json'
        raw = json.dumps(body or {}).encode()
        handler.headers['Content-Length'] = str(len(raw)); handler.rfile = io.BytesIO(raw)
        for key,value in (headers or {}).items():
            if key in handler.headers:handler.headers.replace_header(key,value)
            else:handler.headers[key]=value
        result = {}
        handler.send = lambda status, payload, *args, **kwargs: result.update(status=status,payload=payload,extra=kwargs)
        getattr(handler,'do_'+method)()
        return result

    def test_catalog_is_live_and_deduplicates_stock_counts(self):
        result=self.service.catalog()
        self.assertEqual(result['summary']['stocks'],1)
        self.assertEqual(result['summary']['bars'],2)
        self.assertEqual(result['summary']['historical_runs'],0)
        self.assertFalse(result['admission']['historical_execution'])
        self.assertNotIn('captures',result['tasks'][0])

    def test_valid_preparation_persists_immutable_packet(self):
        result=self.service.prepare({'dataset_id':self.dataset,'min_bars':2})
        self.assertEqual(result['status'],'PASSED')
        stored=self.service.load_run(result['run_id'])
        self.assertEqual(len(stored['packet']['records']),2)
        self.assertEqual(stored['packet']['data_origin'],'historical')
        self.assertNotIn('packet',self.service.runs()[0])
        self.assertFalse(any(k in result for k in ('profit_factor','net_profit')))

    def test_insufficient_history_and_calendar_fail_with_saved_reason(self):
        for options in ({'min_bars':252},{'min_bars':2,'strict_calendar':True}):
            result=self.service.prepare(dict(dataset_id=self.dataset,**options))
            self.assertEqual(result['status'],'BLOCKED')
            self.assertTrue(result['error']);self.assertNotIn('packet',self.service.load_run(result['run_id']))

    def test_strategy_execution_cannot_be_requested(self):
        with self.assertRaisesRegex(ValueError,'not admitted'):
            self.service.prepare({'dataset_id':self.dataset,'profile':'sma-crossover'})

    def test_data_tampering_blocks_checks_and_exposes_integrity_error(self):
        path=self.service.store.root/'datasets'/self.dataset/'bars.jsonl'
        path.write_text('tampered')
        self.assertEqual(len(self.service.catalog()['integrity_errors']),1)
        result=self.service.prepare({'dataset_id':self.dataset,'min_bars':1})
        self.assertEqual(result['status'],'BLOCKED');self.assertIn('integrity',result['error'])

    def test_download_revalidates_underlying_dataset(self):
        run=self.service.prepare({'dataset_id':self.dataset,'min_bars':2})
        url=f'/api/runs/{run["run_id"]}/packet'
        self.assertEqual(self.handler(url)['status'],200)
        (self.service.store.root/'datasets'/self.dataset/'bars.jsonl').write_text('tampered')
        self.assertEqual(self.handler(url)['status'],400)

    def test_paging_and_paths_are_bounded(self):
        result=self.handler(f'/api/datasets/{self.dataset}?limit=1')
        self.assertEqual(result['status'],200)
        self.assertEqual(result['payload']['bars'][0]['session'],'2020-01-03')
        for path in ('/../../MEMORY.md','/api/runs/../../MEMORY.md',f'/api/datasets/{self.dataset}?limit=5000'):
            self.assertIn(self.handler(path)['status'],(400,404))

    def test_cross_origin_and_missing_token_fail(self):
        body=dict(dataset_id=self.dataset,min_bars=2)
        self.assertEqual(self.handler('/api/studies','POST',body)['status'],403)
        headers={'X-Backtests-Token':self.service.token,'Origin':'https://example.com'}
        self.assertEqual(self.handler('/api/studies','POST',body,headers)['status'],403)
        headers['Origin']='http://127.0.0.1:8521'
        self.assertEqual(self.handler('/api/studies','POST',body,headers)['status'],200)
        self.assertEqual(self.handler('/api/overview',headers={'Host':'evil.example'})['status'],403)

    def test_nonobject_and_oversized_requests_rejected(self):
        headers={'X-Backtests-Token':self.service.token}
        self.assertEqual(self.handler('/api/studies','POST',[1],headers)['status'],400)
        headers['Content-Length']='100000'
        self.assertEqual(self.handler('/api/studies','POST',{},headers)['status'],400)

    def test_future_cutoff_and_invalid_input_rejected_before_job(self):
        for values in ({'symbol':'TEST','end':'2999-01-01'}, {'symbol':''},
                       {'symbol':'TEST','refresh':'yes'}, {'symbol':'TEST','extra':1},
                       {'symbol':'TEST','start':'2020-01-01T12:00:00'}):
            with self.assertRaises((ValueError,TypeError)):self.service.pull(values)
        self.assertFalse((self.service.store.root/'site-tasks').exists())

    def test_background_pull_is_nonblocking_and_serialized(self):
        entered=threading.Event();release=threading.Event();dataset=self.dataset
        class Pipeline:
            def __init__(self,*args,progress,**kw):self.progress=progress
            def pull(self,request):
                self.progress(dict(status='RUNNING',phase='prices',steps_done=1,steps_total=4))
                entered.set();release.wait(timeout=2)
                self.progress(dict(status='COMPLETE',phase='complete',steps_done=4,steps_total=4))
                return dataset
        with patch.object(site,'DataPipeline',Pipeline):
            task=self.service.pull({'symbol':'TEST','start':'2020-01-01','end':'2020-01-03'})
            self.assertTrue(entered.wait(timeout=1));self.assertIn('task_id',task)
            with self.assertRaises(RuntimeError):self.service.pull({'symbol':'TEST'})
            release.set()
            self.assertTrue(self.service.pull_lock.acquire(timeout=2));self.service.pull_lock.release()
        self.assertTrue(any(r['status']=='COMPLETE' and r.get('task_id')==task['task_id'] for r in self.service.tasks()))

    def test_restart_marks_unfinished_site_tasks_interrupted(self):
        task=dict(task_id='old',status='RUNNING',started_at_utc=site.utc_now())
        path=self.service.store.root/'site-tasks/old.json';atomic_json(path,task)
        restarted=site.SiteService(self.service.store.root,self.root/'runs')
        record=next(r for r in restarted.tasks() if r.get('task_id')=='old')
        self.assertEqual(record['status'],'INTERRUPTED');self.assertIn('resume',record['error'])


if __name__=='__main__':unittest.main()
