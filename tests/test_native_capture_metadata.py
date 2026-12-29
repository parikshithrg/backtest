import unittest
from backtests.data_store import encoded,digest
from backtests.native_capture_metadata import verified_capture_view
class NativeCaptureMetadataTests(unittest.TestCase):
 def modern(self):
  v=dict(sha256='a'*64,bytes=100,status=200,url='https://nsearchives.nseindia.com/file.zip',final_url='https://nsearchives.nseindia.com/file.zip');v['capture_id']=digest(encoded(v));return v
 def test_modern_view_preserves_original(self):
  v=self.modern();copy=dict(v);out=verified_capture_view(v,source_sha256='a'*64,byte_count=100);self.assertTrue(out['success']);self.assertEqual(out['status_code'],200);self.assertEqual(v,copy)
 def test_legacy_format(self):
  v=dict(sha256='a'*64,bytes=100,success=True,status_code=200);self.assertEqual(verified_capture_view(v,source_sha256='a'*64,byte_count=100),v)
 def test_conflicts_missing_proof_origin_and_identity_refused(self):
  for change in [dict(status=403),dict(success=False),dict(capture_id='0'*64),dict(url='https://example.com/file.zip'),dict(bytes=99),dict(status_code=403)]:
   v=self.modern();v.update(change)
   if 'url' in change:v['capture_id']=digest(encoded({k:x for k,x in v.items() if k!='capture_id'}))
   with self.assertRaises(ValueError):verified_capture_view(v,source_sha256='a'*64,byte_count=100)
 def test_status_alone_not_sufficient(self):
  v=self.modern();v.pop('capture_id')
  with self.assertRaises(ValueError):verified_capture_view(v,source_sha256='a'*64,byte_count=100)
