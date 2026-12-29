#!/usr/bin/env python3
"""Verified local project snapshot/restore. Never overwrites an existing target."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3

EXCLUDED_DIRS = {'.git', '__pycache__', '.venv', 'venv'}
RELEASE_WORK = 'outputs/release-verification-20261228'

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''): h.update(block)
    return h.hexdigest()

def excluded(rel):
    return (any(p in EXCLUDED_DIRS for p in rel.parts)
            or rel.as_posix() == RELEASE_WORK
            or rel.as_posix().startswith(RELEASE_WORK + '/')
            or rel.name.endswith(('.log', '.lock', '.pyc', '-wal', '-shm'))
            or rel.name in ('worker.json', 'site_process.json'))

def inventory(root):
    paths = []
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not excluded((Path(base)/d).relative_to(root)))
        for name in sorted(files):
            p = Path(base)/name; rel = p.relative_to(root)
            if excluded(rel): continue
            if p.is_symlink(): raise ValueError('Snapshot does not follow symlinks: ' + str(rel))
            paths.append(rel)
    return sorted(paths)

def queue_state(root):
    path = root/'data/backtest_jobs/queue.sqlite3'
    if not path.exists(): return []
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as c:
        rows = c.execute('SELECT id,state,payload,result_path FROM jobs ORDER BY id').fetchall()
        if any(r[1] in ('QUEUED','RUNNING','CANCEL_REQUESTED','INTERRUPTED') for r in rows):
            raise ValueError('Finish or cancel active backtests before backup')
        return rows

def copy_one(source, target, rel):
    p = source/rel; dest = target/rel; dest.parent.mkdir(parents=True, exist_ok=True)
    before = p.stat()
    with p.open('rb') as f: database = f.read(16) == b'SQLite format 3\0'
    # Frozen historical SQLite snapshots in outputs have source-byte hashes.
    # Preserve those bytes; live operational databases require the backup API.
    if database and rel.parts[0] != 'outputs':
        with closing(sqlite3.connect(p.as_uri()+'?mode=ro', uri=True)) as src:
            with closing(sqlite3.connect(dest)) as dst:
                src.backup(dst)
                if dst.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                    raise ValueError('SQLite integrity failed: ' + str(rel))
        method = 'SQLITE_ONLINE_BACKUP'
    else:
        shutil.copyfile(p, dest)
        after = p.stat()
        if (before.st_size,before.st_mtime_ns,before.st_ctime_ns) != (after.st_size,after.st_mtime_ns,after.st_ctime_ns):
            raise ValueError('Source changed during snapshot: ' + str(rel))
        if sha(p) != sha(dest): raise ValueError('Copy checksum mismatch: ' + str(rel))
        method = 'BYTE_COPY'
    with dest.open('rb') as f: os.fsync(f.fileno())
    return str(rel), dict(sha256=sha(dest), bytes=dest.stat().st_size, method=method)

def backup(root, destination, workers=4):
    root = Path(root).resolve(); destination = Path(destination).resolve()
    if destination.is_relative_to(root) or root.is_relative_to(destination):
        raise ValueError('Backup must be outside the source project tree')
    if destination.exists(): raise ValueError('Backup destination already exists')
    before = queue_state(root); files = inventory(root)
    destination.mkdir(parents=True)
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            entries = dict(pool.map(lambda p: copy_one(root,destination/'project',p), files))
        if before != queue_state(root) or files != inventory(root):
            raise ValueError('Project inventory or queue changed during backup; retry while idle')
        manifest = dict(schema='LOCAL_BACKTEST_RELEASE_BACKUP_V1', source_root=str(root),
            created_at=datetime.now(timezone.utc).isoformat(), files=entries,
            exclusions=sorted(EXCLUDED_DIRS)+['*.log','*.lock','*.pyc','*-wal','*-shm','worker.json','site_process.json',RELEASE_WORK],
            scope='LOCAL_SAME_DISK_COPY_NOT_OFF_DEVICE_DISASTER_RECOVERY',
            restore_path_requirement='Original project path for unchanged frozen absolute identities')
        text=json.dumps(manifest,indent=2)+'\n'; (destination/'manifest.json').write_text(text)
        (destination/'manifest.sha256').write_text(sha(destination/'manifest.json')+'\n')
        return verify(destination,workers)
    except BaseException:
        (destination/'INCOMPLETE').write_text('Snapshot did not finish; do not restore.\n')
        raise

def verify(bundle, workers=4):
    bundle=Path(bundle).resolve()
    if (bundle/'INCOMPLETE').exists(): raise ValueError('Incomplete backup')
    if sha(bundle/'manifest.json') != (bundle/'manifest.sha256').read_text().strip():
        raise ValueError('Backup manifest checksum mismatch')
    m=json.loads((bundle/'manifest.json').read_text()); base=(bundle/'project').resolve()
    if m.get('schema')!='LOCAL_BACKTEST_RELEASE_BACKUP_V1': raise ValueError('Unknown backup schema')
    def check(item):
        rel, entry=item
        if Path(rel).is_absolute() or '..' in Path(rel).parts: raise ValueError('Unsafe backup path')
        p=(base/rel).resolve()
        if not p.is_relative_to(base) or p.is_symlink() or p.stat().st_size!=entry['bytes'] or sha(p)!=entry['sha256']:
            raise ValueError('Backup artifact changed: '+rel)
    with ThreadPoolExecutor(max_workers=workers) as pool: list(pool.map(check,m['files'].items()))
    return dict(status='PASS',bundle=str(bundle),files=len(m['files']),bytes=sum(e['bytes'] for e in m['files'].values()),
                sqlite_snapshots=sum(e['method']=='SQLITE_ONLINE_BACKUP' for e in m['files'].values()),
                manifest_sha256=sha(bundle/'manifest.json'))

def restore(bundle, destination, workers=4):
    bundle=Path(bundle).resolve(); destination=Path(destination).resolve(); verify(bundle,workers)
    if destination.exists(): raise ValueError('Restore target already exists; no overwrite allowed')
    if destination.is_relative_to(bundle) or bundle.is_relative_to(destination): raise ValueError('Restore must be outside backup tree')
    m=json.loads((bundle/'manifest.json').read_text()); destination.mkdir(parents=True)
    def copy(item):
        rel,e=item; target=destination/rel;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(bundle/'project'/rel,target)
        if sha(target)!=e['sha256']: raise ValueError('Restored artifact mismatch: '+rel)
    with ThreadPoolExecutor(max_workers=workers) as pool:list(pool.map(copy,m['files'].items()))
    return dict(status='PASS',destination=str(destination),files=len(m['files']),
                original_root=m['source_root'],original_absolute_job_identities_preserved=True,
                relocated_execution_requires_new_path_bound_run=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['backup','verify','restore']);p.add_argument('--root',default=str(Path(__file__).resolve().parents[1]));p.add_argument('--bundle',required=True);p.add_argument('--destination');p.add_argument('--workers',type=int,choices=range(1,7),default=4);a=p.parse_args()
    try:
        if a.command=='backup': r=backup(a.root,a.bundle,a.workers)
        elif a.command=='verify':r=verify(a.bundle,a.workers)
        else:
            if not a.destination:raise ValueError('--destination required')
            r=restore(a.bundle,a.destination,a.workers)
        print(json.dumps(r,indent=2))
    except (OSError,ValueError,sqlite3.Error) as exc:p.exit(1,str(exc)+'\n')
