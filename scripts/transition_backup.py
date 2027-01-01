#!/usr/bin/env python3
"""Verify or restore a complete OS-transition bundle without overwriting a project."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def safe_file(base, relative):
    rel = Path(relative)
    if rel.is_absolute() or '..' in rel.parts:
        raise ValueError('Unsafe manifest path: ' + relative)
    path = base / rel
    if any(p.is_symlink() for p in [path, *path.parents]):
        raise ValueError('Symlinks are not permitted: ' + relative)
    if not path.resolve().is_relative_to(base.resolve()):
        raise ValueError('Path escapes bundle: ' + relative)
    return path


def release_module(bundle):
    script = bundle / 'snapshot/project/scripts/release_backup.py'
    spec = importlib.util.spec_from_file_location('transition_release_backup', script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify(bundle):
    # Bundles are trusted local backups, not a format for executing third-party uploads.
    if (bundle / 'INCOMPLETE').exists():
        raise ValueError('Transition packaging is incomplete')
    manifest_path = bundle / 'extras_manifest.json'
    if sha(manifest_path) != (bundle / 'extras_manifest.sha256').read_text().strip():
        raise ValueError('Extra manifest checksum mismatch')
    extras = json.loads(manifest_path.read_text())
    if extras['schema'] != 'BACKTESTS_OS_TRANSITION_EXTRAS_V1':
        raise ValueError('Unsupported transition format')

    def check(item):
        relative, entry = item
        p = safe_file(bundle, relative)
        if p.stat().st_size != entry['bytes'] or sha(p) != entry['sha256']:
            raise ValueError('Extra file mismatch: ' + relative)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(check, extras['files'].items()))
    # Confirm the script to be imported matches its snapshot manifest before import.
    mpath = bundle / 'snapshot/manifest.json'
    if sha(mpath) != (bundle / 'snapshot/manifest.sha256').read_text().strip():
        raise ValueError('Snapshot manifest checksum mismatch')
    main = json.loads(mpath.read_text())
    script = safe_file(bundle / 'snapshot/project', 'scripts/release_backup.py')
    if sha(script) != main['files']['scripts/release_backup.py']['sha256']:
        raise ValueError('Snapshot verifier differs from manifest')
    result = release_module(bundle).verify(bundle / 'snapshot', 4)
    return dict(status='PASS', checked_at=datetime.now(timezone.utc).isoformat(),
                snapshot=result, extra_files=len(extras['files']),
                extra_bytes=sum(e['bytes'] for e in extras['files'].values()),
                git_commit=(bundle / 'GIT_COMMIT.txt').read_text().strip(),
                scope='Same-disk staging unless independently copied off-device')


def restore(bundle, destination):
    if destination.exists():
        raise ValueError('Destination already exists; no overwrite allowed')
    manifest = json.loads((bundle / 'snapshot/manifest.json').read_text())
    if destination != Path(manifest['source_root']):
        raise ValueError('Restore to the original absolute path to preserve frozen identities')
    result = verify(bundle)
    release_module(bundle).restore(bundle / 'snapshot', destination, 4)
    extras = json.loads((bundle / 'extras_manifest.json').read_text())
    prefix = 'addendum/release-verification-20261228/'
    for relative, entry in extras['files'].items():
        if relative.startswith(prefix):
            suffix = relative[len(prefix):]
            dest = destination / 'outputs/release-verification-20261228' / suffix
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(safe_file(bundle, relative), dest)
            if sha(dest) != entry['sha256']:
                raise ValueError('Restored extra mismatch: ' + relative)
    def git(*args):
        return subprocess.run(['git', '-C', str(destination), *args], check=True,
                              text=True, capture_output=True).stdout.strip()
    git('init', '-b', 'main')
    git('fetch', str(bundle / 'addendum/repository.bundle'), 'refs/heads/main')
    git('reset', '--mixed', 'FETCH_HEAD')
    # The byte-oriented snapshot deliberately does not transfer OS mode bits.
    # Reapply executable bits recorded by Git (not old OS ownership/ACLs).
    for record in git('ls-files', '--stage', '-z').split('\0'):
        if record.startswith('100755 '):
            executable = destination / record.split('\t', 1)[1]
            executable.chmod(executable.stat().st_mode | 0o111)
    git('remote', 'add', 'origin', 'https://github.com/parikshithrg/backtest.git')
    if git('rev-parse', 'HEAD') != result['git_commit']:
        raise ValueError('Restored Git revision mismatch')
    return dict(status='PASS', destination=str(destination), git_commit=result['git_commit'],
                git_status=git('status', '--short'),
                next_step='Read OS_TRANSITION_PLAN.md and run new-machine verification')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['verify', 'restore'])
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--destination', type=Path)
    args = parser.parse_args()
    bundle = args.bundle.resolve()
    if args.command == 'restore' and args.destination is None:
        parser.error('restore requires --destination')
    receipt = (verify(bundle) if args.command == 'verify'
               else restore(bundle, args.destination.resolve()))
    print(json.dumps(receipt, indent=2))
