"""Synthetic adversarial native-evidence checks, not historical evidence."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from backtests.daily_close_evidence import verify_close_rows,encoded

class DailyCloseEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.proof={};self.records=[]
        self.add('2007-01-02','10','')
        self.add('2007-01-03','12','OLDISIN')
    def add(self,session,close,isin,native_close=None,extra=''):
        stamp=__import__('datetime').date.fromisoformat(session).strftime('%d-%b-%Y')
        csv='SYMBOL,SERIES,TIMESTAMP,ISIN,OPEN,HIGH,LOW,CLOSE,TOTTRDQTY,PREVCLOSE\n'+f'X,EQ,{stamp},{isin},9,13,8,{native_close or close},100,9\n'+extra
        body=io.BytesIO()
        with zipfile.ZipFile(body,'w') as archive:archive.writestr('quote.csv',csv)
        body=body.getvalue();sha=hashlib.sha256(body).hexdigest();path=Path(self.tmp.name)/sha;path.write_bytes(body)
        cap=dict(sha256=sha,bytes=len(body),status_code=200,success=True)
        self.proof[sha]=dict(sha256=sha,bytes=len(body),frozen_path=str(path),capture_metadata=cap)
        p=dict(close=close,value=close,raw_symbol='X',trading_series='EQ',raw_isin=isin,price_basis='exchange_reported_unadjusted',open='9',high='13',low='8',volume='100',previous_close='9')
        payload=json.dumps(p,sort_keys=True,separators=(',',':'))
        self.records.append(dict(series_id='NSE:X',session=session,sha=sha,value=close,payload=payload,payload_hash=hashlib.sha256(payload.encode()).hexdigest()))
    def run_case(self,**kw):
        return verify_close_rows(self.records,self.proof,series_id='NSE:X',requested_from='2007-01-01',requested_through='2007-12-31',**kw)
    def test_complete_native_check_and_blank(self):
        rows,s,p=self.run_case();self.assertEqual(s['state'],'VERIFIED');self.assertEqual(s['native_verified_count'],2);self.assertEqual(rows[0]['raw_isin'],'');self.assertEqual(s['blank_native_isin_count'],1)
    def test_parallel_deterministic_replay(self):
        self.assertEqual(encoded(self.run_case(workers=1)),encoded(self.run_case(workers=4)))
    def test_source_tamper_blocks(self):
        Path(next(iter(self.proof.values()))['frozen_path']).write_bytes(b'changed');self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_payload_hash_tamper_blocks(self):
        self.records[0]['payload']+=' ';self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_close_mismatch_blocks(self):
        self.records=[];self.add('2007-01-02','10','',native_close='11');self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_unresolved_internal_close_blocks(self):
        c=dict(symbol='X',session='2007-01-03',fields=['close'],status='unresolved');self.assertEqual(self.run_case(conflicts=[c])[1]['state'],'BLOCKED')
    def test_low_conflict_globally_unresolved(self):
        c=dict(symbol='X',session='2007-01-03',fields=['low'],status='unresolved');s=self.run_case(conflicts=[c])[1];self.assertEqual(s['state'],'VERIFIED');self.assertFalse(s['ohlc_conflicts_cleared']);self.assertEqual(s['retained_nonblocking_conflicts'][0]['status'],'unresolved')
    def test_conflicting_versions_never_latest_selected(self):
        self.add('2007-01-02','11','');rows,s,p=self.run_case();self.assertEqual(len(rows),3);self.assertEqual(s['state'],'BLOCKED');self.assertEqual(len(s['conflicting_close_versions']),1)
    def test_equal_versions_review(self):
        self.add('2007-01-02','10.0','');self.assertEqual(self.run_case()[1]['state'],'REVIEW')
    def test_duplicate_keys_block(self):
        self.records.append(copy.deepcopy(self.records[0]));self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_positive_finite_close(self):
        for value in ['0','-1','NaN','Infinity']:
            with self.subTest(value=value):
                self.records=[];self.add('2007-01-02',value,'');self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_wrong_native_label_blocks(self):
        p=json.loads(self.records[0]['payload']);p['raw_symbol']='Y';self.records[0]['payload']=json.dumps(p);self.records[0]['payload_hash']=hashlib.sha256(self.records[0]['payload'].encode()).hexdigest();self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_native_duplicate_rows_block(self):
        self.records=[];self.add('2007-01-02','10','',extra='X,EQ,02-Jan-2007,,9,13,8,10,100,9\n');self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_capture_attribution_blocks(self):
        next(iter(self.proof.values()))['capture_metadata']['sha256']='0'*64;self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_date_scope_no_silent_filter(self):
        self.records[0]['session']='2006-12-31';rows,s,p=self.run_case();self.assertEqual(len(rows),2);self.assertEqual(s['state'],'BLOCKED')
    def test_wrong_native_date_blocks(self):
        self.records[0]['session']='2007-01-04';self.assertEqual(self.run_case()[1]['state'],'BLOCKED')
    def test_filled_blank_isin_blocks(self):
        p=json.loads(self.records[0]['payload']);p['raw_isin']='CURRENT';self.records[0]['payload']=json.dumps(p);self.records[0]['payload_hash']=hashlib.sha256(self.records[0]['payload'].encode()).hexdigest();self.assertEqual(self.run_case()[1]['state'],'BLOCKED')

    def test_conflict_field_names_case_insensitive(self):
        for field in ['CLOSE','Close','UNIT_BASIS','ECONOMIC_IDENTITY']:
            with self.subTest(field=field):
                c=dict(symbol='X',session='2007-01-03',fields=[field],status='unresolved')
                self.assertEqual(self.run_case(conflicts=[c])[1]['state'],'BLOCKED')

if __name__=='__main__':unittest.main()
