import unittest,sqlite3,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.collection_receipts import policy_source_counts
class ReceiptCountsTests(unittest.TestCase):
 def test_replay_counts_stored_rows_not_zero_new_inserts(self):
  c=sqlite3.connect(':memory:');c.execute('create table observations(series_id text,sha text,payload text)');c.executemany('insert into observations values(?,?,?)',[('OLD:A','source1',json.dumps({'legacy_policy_sha256':'policy'})),('OLD:B','source1',json.dumps({'legacy_policy_sha256':'policy'})),('OLD:B','source2',json.dumps({'legacy_policy_sha256':'other'})),('CURRENT','source3',json.dumps({'legacy_policy_sha256':'policy'}))])
  self.assertEqual(dict(policy_source_counts(c,['OLD:A','OLD:B','OLD:A'],'policy')),{'source1':2});self.assertEqual(dict(policy_source_counts(c,['OLD:A','OLD:B'],'policy')),{'source1':2})
 def test_only_requested_series_are_scanned(self):
  c=sqlite3.connect(':memory:');c.execute('create table observations(series_id text,sha text,payload text)');c.executemany('insert into observations values(?,?,?)',[('selected','a',json.dumps({'legacy_policy_sha256':'policy'})),('unrelated','b','not parsed outside requested series')]);self.assertEqual(dict(policy_source_counts(c,['selected'],'policy')),{'a':1})
