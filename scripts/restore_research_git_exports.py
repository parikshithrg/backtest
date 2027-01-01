#!/usr/bin/env python3
"""Expand published derived exports, refusing to replace divergent local evidence."""
from pathlib import Path
import json,gzip,hashlib,shutil,tempfile,os
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 index=json.loads((ROOT/'docs/repository/research_update_index.json').read_text());restored=existing=0
 for r in index['files']:
  if r['storage']!='GZIP_DERIVED_EXPORT_RESTORE_TO_ORIGINAL_PATH':continue
  source=(ROOT/r['published_path']).resolve();target=(ROOT/r['source_path']).resolve()
  if not source.is_relative_to(ROOT/'docs/repository/research_exports') or not target.is_relative_to(ROOT/'outputs'):raise ValueError('Invalid publication path')
  if sha(source)!=r['published_sha256']:raise ValueError('Published gzip checksum mismatch')
  if target.exists():
   if sha(target)!=r['source_sha256']:raise ValueError('Refusing to overwrite divergent local evidence: '+r['source_path'])
   existing+=1;continue
  target.parent.mkdir(parents=True,exist_ok=True);fd,temp=tempfile.mkstemp(prefix='.research-restore-',dir=target.parent)
  try:
   with os.fdopen(fd,'wb') as out,gzip.open(source,'rb') as inp:shutil.copyfileobj(inp,out)
   if sha(temp)!=r['source_sha256']:raise ValueError('Expanded export checksum mismatch')
   # Linking is atomic and refuses an existing target, including races.
   os.link(temp,target);restored+=1
  finally:Path(temp).unlink(missing_ok=True)
 print(f'Restored {restored} derived exports; {existing} already matched. No raw warehouse or case shards restored.')
if __name__=='__main__':main()
