import importlib.util
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('release_backup',Path(__file__).resolve().parents[1]/'scripts/release_backup.py')
backup=importlib.util.module_from_spec(spec);spec.loader.exec_module(backup)

class ReleaseBackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name);self.root=self.base/'project';self.root.mkdir()
        (self.root/'data.txt').write_text('immutable source\n');self.bundle=self.base/'backup'
    def test_snapshot_restore_includes_committed_wal_data_and_excludes_runtime(self):
        db=sqlite3.connect(self.root/'market.sqlite3');self.addCleanup(db.close)
        db.execute('PRAGMA journal_mode=WAL');db.execute('CREATE TABLE observations(value)');db.execute('INSERT INTO observations VALUES(42)');db.commit()
        (self.root/'worker.json').write_text('{}');(self.root/'server.log').write_text('runtime')
        result=backup.backup(self.root,self.bundle);self.assertEqual(result['sqlite_snapshots'],1)
        target=self.base/'restored';backup.restore(self.bundle,target)
        with sqlite3.connect(target/'market.sqlite3') as restored:self.assertEqual(restored.execute('SELECT value FROM observations').fetchone()[0],42)
        self.assertFalse((target/'worker.json').exists());self.assertFalse((target/'server.log').exists());self.assertEqual((target/'data.txt').read_text(),'immutable source\n')
    def test_artifact_tamper_blocks_restore_without_creating_target(self):
        backup.backup(self.root,self.bundle);(self.bundle/'project/data.txt').write_text('changed')
        with self.assertRaises(ValueError):backup.restore(self.bundle,self.base/'restored')
        self.assertFalse((self.base/'restored').exists())
    def test_manifest_tamper_is_rejected(self):
        backup.backup(self.root,self.bundle);(self.bundle/'manifest.json').write_text('{}')
        with self.assertRaises(ValueError):backup.verify(self.bundle)
    def test_no_existing_target_overwrite_and_no_recursive_backup(self):
        with self.assertRaises(ValueError):backup.backup(self.root,self.root/'backup')
        backup.backup(self.root,self.bundle)
        with self.assertRaises(ValueError):backup.backup(self.root,self.bundle)
        with self.assertRaises(ValueError):backup.restore(self.bundle,self.root)
        self.assertEqual((self.root/'data.txt').read_text(),'immutable source\n')
    def test_nonquiescent_queue_is_refused(self):
        p=self.root/'data/backtest_jobs';p.mkdir(parents=True)
        with sqlite3.connect(p/'queue.sqlite3') as c:
            c.execute('CREATE TABLE jobs(id,state,payload,result_path)');c.execute("INSERT INTO jobs VALUES('x','RUNNING','{}',NULL)")
        with self.assertRaises(ValueError):backup.backup(self.root,self.bundle)
        self.assertFalse(self.bundle.exists())
    def test_relative_and_absolute_escape_paths_are_refused_even_with_valid_checksum(self):
        backup.backup(self.root,self.bundle)
        for rel in ['../outside',str(self.bundle/'project/data.txt')]:
            m=json.loads((self.bundle/'manifest.json').read_text());m['files']={rel:dict(sha256='0'*64,bytes=0,method='BYTE_COPY')}
            (self.bundle/'manifest.json').write_text(json.dumps(m));(self.bundle/'manifest.sha256').write_text(backup.sha(self.bundle/'manifest.json'))
            with self.assertRaises(ValueError):backup.verify(self.bundle)
    def test_symlink_source_is_not_followed(self):
        (self.root/'link').symlink_to(self.root/'data.txt')
        with self.assertRaises(ValueError):backup.backup(self.root,self.bundle)

