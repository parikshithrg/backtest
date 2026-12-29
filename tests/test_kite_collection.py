"""Offline collection mechanics tests; no Kite session or historical claims."""
from datetime import date,timedelta
import hashlib
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest

from backtests.kite_collection import Collector,Limiter,HOME,bootstrap,connect,inspect_rows,object_write,status,windows,select_instrument


class CollectionTests(unittest.TestCase):
    def test_declared_series_suffix_not_guessed_alias(self):
        directory=[dict(tradingsymbol=s,exchange='NSE',instrument_type='EQ',instrument_token=str(i)) for i,s in enumerate(['X','X-BE','Y-RR'])]
        self.assertEqual(select_instrument(directory,dict(Symbol='X',Series='BE'))[0]['tradingsymbol'],'X-BE')
        self.assertEqual(select_instrument(directory,dict(Symbol='Y',Series='RR'))[0]['tradingsymbol'],'Y-RR')
        self.assertEqual(select_instrument(directory,dict(Symbol='Y',Series='EQ')),[])

    def test_windows_cover_once_and_respect_limits(self):
        for size in [100,2000]:
            chunks=windows('2000-01-01','2026-12-26',size)
            self.assertEqual(chunks[0][1],'2026-12-26');self.assertEqual(chunks[-1][0],'2000-01-01')
            for i,(a,b) in enumerate(chunks):
                self.assertLessEqual((date.fromisoformat(b)-date.fromisoformat(a)).days+1,size)
                if i:self.assertEqual(date.fromisoformat(b)+timedelta(days=1),date.fromisoformat(chunks[i-1][0]))

    def test_flags_do_not_repair_candles(self):
        rows=[['2019-09-23T15:25:00+0530',10,12,9,11,20],['2019-09-23T15:25:00+0530',10,12,9,11,20],
              ['2019-09-23T15:20:00+0530',10,8,9,11,20]]
        original=json.dumps(rows);sessions,issues=inspect_rows(rows,'5minute','2019-09-23','2019-09-23')
        self.assertEqual(json.dumps(rows),original)
        self.assertTrue({'DUPLICATE_TIMESTAMP','UNSORTED_TIMESTAMP','INVALID_BAR','MISSING_REGULAR_FIVE_MINUTE_CANDIDATE'}<=set(x[1] for x in issues))
        self.assertEqual(sessions[0][-1],1)

    def test_special_session_flag_not_regular_gap_verdict(self):
        rows=[['2024-11-01T18:00:00+0530',10,12,9,11,20]]
        _,issues=inspect_rows(rows,'5minute','2024-11-01','2024-11-01')
        self.assertIn('NONSTANDARD_SESSION_TEMPLATE',[x[1] for x in issues])
        self.assertNotIn('MISSING_REGULAR_FIVE_MINUTE_CANDIDATE',[x[1] for x in issues])

    def test_one_shared_limiter_spaces_parallel_starts(self):
        limiter=Limiter(rate=50);starts=[]
        ts=[threading.Thread(target=lambda:starts.append(limiter.acquire())) for _ in range(6)]
        for t in ts:t.start()
        for t in ts:t.join()
        ordered=sorted(starts)
        self.assertTrue(all(b-a>=.019 for a,b in zip(ordered,ordered[1:])))

    def test_receipt_commit_and_restart_preserve_completed_chunks(self):
        with tempfile.TemporaryDirectory() as folder:
            home=Path(folder);(home/'universe').mkdir()
            capture=json.loads((HOME/'universe/latest_capture.json').read_text())
            (home/'universe/latest_capture.json').write_text(json.dumps(capture))
            plan=bootstrap(home,through='2015-01-03');engine=Collector(home);c=connect(home)
            task=dict(c.execute("SELECT * FROM tasks WHERE interval='5minute' LIMIT 1").fetchone())
            body=json.dumps({'status':'success','data':{'candles':[['2015-01-02T09:15:00+0530',10,12,9,11,20]]}}).encode()
            engine.record(c,task,dict(url='https://example.invalid/test-fixture',status=200,body=body,retrieved='fixture',error=None))
            self.assertEqual(status(home)['completed_chunks'],1)
            self.assertEqual(bootstrap(home)['planned_chunks'],plan['planned_chunks'])
            self.assertEqual(c.execute('SELECT COUNT(*) FROM sessions').fetchone()[0],1)
            self.assertEqual(c.execute('SELECT status FROM tasks WHERE id=?',(task['id'],)).fetchone()[0],'COMPLETE')
            self.assertEqual(object_write(home,body),hashlib.sha256(body).hexdigest())
            c.close()

    def test_auth_error_preserves_pending_task(self):
        with tempfile.TemporaryDirectory() as folder:
            home=Path(folder);(home/'universe').mkdir();(home/'universe/latest_capture.json').write_text((HOME/'universe/latest_capture.json').read_text())
            bootstrap(home,through='2015-01-03');engine=Collector(home);c=connect(home)
            task=dict(c.execute('SELECT * FROM tasks LIMIT 1').fetchone())
            result=engine.record(c,task,dict(url='https://example.invalid/test-fixture',status=403,body=None,retrieved='fixture',error='HTTP_403'))
            self.assertEqual(result,'AUTH_REQUIRED');self.assertEqual(c.execute('SELECT status FROM tasks WHERE id=?',(task['id'],)).fetchone()[0],'PENDING')
            self.assertEqual(c.execute('SELECT COUNT(*) FROM sessions').fetchone()[0],0);c.close()


if __name__=='__main__':unittest.main()
