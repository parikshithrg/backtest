"""Small known-answer quality fixtures, separate from historical edge evidence."""
from datetime import datetime,timedelta,timezone
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

from backtests import kite_quality as q


class KiteQualityTests(unittest.TestCase):
    def test_structural_rejections_and_no_mutation(self):
        task=dict(interval='5minute',start='2024-06-03',end='2024-06-03',id=1)
        raw=['2024-06-03T09:15:00+0530',100,102,99,101,10]
        original=list(raw);self.assertIsNone(q.valid_candle(raw,task)[1]);self.assertEqual(raw,original)
        for row in [raw[:1]+[0,*raw[2:]],raw[:5]+[-1],raw[:5]+[1.5],raw[:2]+[90,*raw[3:]],['2024-06-03T09:16:00+0530',*raw[1:]],['2024-06-03T09:15:00+0000',*raw[1:]],['2024-06-04T09:15:00+0530',*raw[1:]]]:
            self.assertIsNotNone(q.valid_candle(row,task)[1])

    def test_identical_daily_duplicates_are_traceable(self):
        base=dict(day='2024-06-03',time='2024-06-03T00:00:00+05:30',task=1,row=0,values=[100,102,99,101,10])
        other={**base,'time':'2024-06-03T09:15:00+05:30','row':1}
        observed,removed,conflict=q.normalize_day([other,base],'day')
        self.assertEqual(len(observed),1);self.assertEqual(len(removed),1);self.assertFalse(conflict)
        observed,removed,conflict=q.normalize_day([base,{**other,'values':[100,103,99,102,10]}],'day')
        self.assertEqual(len(observed),2);self.assertTrue(conflict)

    def fixture(self,home,work):
        (work/'stocks').mkdir(parents=True)
        (work/'policy.json').write_text(q.POLICY.read_text())
        (work/'plan.json').write_text(json.dumps({'constituents':[dict(Symbol='FIXTURE',Series='EQ')]}))
        snapshot=work/'collection.sqlite3';c=sqlite3.connect(snapshot)
        c.executescript('CREATE TABLE tasks(id INTEGER, symbol TEXT,interval TEXT,start TEXT,end TEXT,status TEXT,token TEXT,sha TEXT,rows INTEGER);CREATE TABLE receipts(task_id INTEGER,url TEXT,sha TEXT,status INTEGER);CREATE TABLE issues(task_id INTEGER,symbol TEXT,session TEXT,code TEXT,detail TEXT);')
        minute=[]
        for day in ['2024-06-03','2024-06-04','2024-06-05']:
            start=datetime.fromisoformat(day+'T09:15:00+05:30')
            minute.extend([[(start+timedelta(minutes=5*i)).isoformat(),100,102,99,101,10] for i in range(75) if not(day=='2024-06-04' and i==10)])
        daily=[['2024-06-03T00:00:00+0530',100,102,99,101,10],['2024-06-03T09:15:00+0530',100,102,99,101,10],['2024-06-04T00:00:00+0530',100,105,99,101,10],['2024-06-05T00:00:00+0530',100,90,99,101,10]]
        for i,(interval,rows) in enumerate([('day',daily),('5minute',minute)],1):
            body=json.dumps({'status':'success','data':{'candles':rows}}).encode();h=hashlib.sha256(body).hexdigest()
            path=home/'objects'/h[:2]/(h+'.json.gz');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(gzip.compress(body))
            c.execute('INSERT INTO tasks VALUES(?,?,?,?,?,?,?,?,?)',(i,'FIXTURE',interval,'2024-06-03','2024-06-05','COMPLETE','1',h,len(rows)))
            url='https://api.kite.trade/instruments/historical/1/'+interval+'?'+urlencode({'from':'2024-06-03 00:00:00','to':'2024-06-05 23:59:59'})
            c.execute('INSERT INTO receipts VALUES(?,?,?,200)',(i,url,h))
        c.commit();c.close()
        native=work/'raw.sqlite3';c=sqlite3.connect(native);c.execute('CREATE TABLE observations(series_id TEXT,session TEXT,sha TEXT)')
        for day in ['2024-06-03','2024-06-04','2024-06-05']:c.execute('INSERT INTO observations VALUES(?,?,?)',('NSE:FIXTURE',day,'fixture-source'))
        c.commit();c.close();return snapshot,native

    def test_full_stock_source_quarantine_and_window_segmentation(self):
        with tempfile.TemporaryDirectory() as folder:
            home=Path(folder)/'home';work=Path(folder)/'work';work.mkdir();snapshot,native=self.fixture(home,work)
            with patch.object(q,'HOME',home),patch.object(q,'RAW_NSE',native):
                result=q.assess_stock(('FIXTURE',work,snapshot,{}))
            self.assertEqual(result['source_objects_verified'],2)
            daily=result['intervals']['day'];five=result['intervals']['5minute']
            self.assertEqual((daily['source_rows'],daily['observed_rows'],daily['usable_rows'],daily['invalid_source_rows'],daily['identical_duplicates_removed']),(4,2,2,1,1))
            self.assertEqual((five['source_rows'],five['usable_rows'],five['usable_sessions'],five['windows']),(224,150,2,2))
            self.assertEqual(daily['mixed_timeframe_blocked_sessions'],1)
            self.assertFalse(daily['execution_ready'])
            windows=json.loads((work/'stocks/FIXTURE/5minute_windows.json').read_text())
            self.assertEqual([(w['start'],w['end']) for w in windows],[('2024-06-03','2024-06-03'),('2024-06-05','2024-06-05')])

    def test_source_hash_mismatch_blocks_assessment(self):
        with tempfile.TemporaryDirectory() as folder:
            home=Path(folder)/'home';work=Path(folder)/'work';work.mkdir();snapshot,native=self.fixture(home,work)
            path=next((home/'objects').glob('*/*'));path.write_bytes(gzip.compress(b'{}'))
            with patch.object(q,'HOME',home),patch.object(q,'RAW_NSE',native),self.assertRaises(ValueError):
                q.assess_stock(('FIXTURE',work,snapshot,{}))


if __name__=='__main__':unittest.main()
