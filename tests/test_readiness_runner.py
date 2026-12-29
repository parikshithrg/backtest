import json,tempfile,unittest
from pathlib import Path
from backtests.readiness_runner import copy_verified,dependency_key,freeze_snapshot
from backtests.data_store import digest,encoded,atomic_json
from backtests.public_collection import Warehouse

class ReadinessRunnerTests(unittest.TestCase):
 def test_freeze_copy_rejects_changed_native_bytes_without_publishing(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);(p/'source').write_bytes(b'wrong')
   with self.assertRaises(ValueError):copy_verified(p/'source',p/'frozen',digest(b'right'),5)
   self.assertFalse((p/'frozen').exists());self.assertFalse((p/'frozen.copying').exists())
 def test_cache_invalidates_only_relevant_sources_and_context(self):
  s=dict(source_hashes=['a']);p={'a':dict(passed=True,bytes=3),'b':dict(passed=True,bytes=4)};base=dependency_key(s,{},p,{},'code')
  p['b']['passed']=False;self.assertEqual(base,dependency_key(s,{},p,{},'code'))
  p['a']['passed']=False;self.assertNotEqual(base,dependency_key(s,{},p,{},'code'))
  self.assertNotEqual(base,dependency_key(s,{'identity_verified':True},p,{},'code'))
  self.assertNotEqual(base,dependency_key(s,{},p,{},'different-code'))
 def test_scoped_freeze_preserves_source_versions_and_does_not_admit(self):
  root=Path(__file__).resolve().parents[1];policy=json.loads((root/'config/universe_readiness_v2.json').read_text())
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);w=Warehouse(p/'warehouse');raw=b'fixture native';cap=w.sources.capture('fixture://source',raw)
   with w.db:
    w.source(cap,body=raw);w.register('NSE:TEST',asset_class='equity');w.add('NSE:TEST','2020-01-02',cap['sha256'],'10',open='10',high='11',low='9',close='10',volume='20')
   w.db.close();atomic_json(p/'warehouse/collection_progress.json',dict(milestones=[dict(id=i,status='complete') for i in range(1,5)],remaining_collection_milestones=0,completed_collection_milestones=4))
   m=freeze_snapshot(p/'warehouse',p/'run',policy,dict(contexts={'TEST':{}},files=[]),expected_stocks=1)
   self.assertEqual(m['stock_count'],1);self.assertFalse(m['backtesting_admitted']);self.assertEqual((p/'run/snapshot/sources'/cap['sha256'][:2]/cap['sha256']).read_bytes(),raw)
   # Later mutations of the original source cannot change the independently copied snapshot.
   w=Warehouse(p/'warehouse');w.sources.object_path(cap['sha256']).write_bytes(b'changed');w.db.close();self.assertEqual((p/'run/snapshot/sources'/cap['sha256'][:2]/cap['sha256']).read_bytes(),raw)
   with self.assertRaises(ValueError):freeze_snapshot(p/'warehouse',p/'run',policy,dict(contexts={},files=[]),expected_stocks=1)
 def test_unsigned_collection_cannot_freeze(self):
  root=Path(__file__).resolve().parents[1];policy=json.loads((root/'config/universe_readiness_v2.json').read_text())
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);atomic_json(p/'collection_progress.json',{})
   with self.assertRaises(ValueError):freeze_snapshot(p,p/'run',policy,dict(contexts={},files=[]),expected_stocks=1)

class FrozenReverificationTests(unittest.TestCase):
 def test_modified_frozen_native_source_fails_closed_on_reuse(self):
  from backtests.readiness_runner import verify_frozen_source
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/'source';p.write_bytes(b'original');sha=digest(b'original');record=dict(passed=True,frozen_path=str(p))
   self.assertTrue(verify_frozen_source((sha,record))[1]['passed'])
   p.write_bytes(b'changed');self.assertFalse(verify_frozen_source((sha,record))[1]['passed']);self.assertTrue(record['passed'])
