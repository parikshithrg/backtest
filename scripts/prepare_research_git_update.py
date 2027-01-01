#!/usr/bin/env python3
"""Publish root research reports/results without altering frozen originals."""
from pathlib import Path
import json,gzip,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
RELEASES=['delivery-leadership-v1','delivery-leadership-diagnostics-v1','delivery-leadership-cost-corrected-v1','delivery-corrected-robustness-v1','delivery-latest-losses-v1','delivery-year-regimes-v1','sector-index-sma200-v1','sector-year-relative-strength-v1','sector-positive-rs-backtest-v1','sector-nonpositive-rs-backtest-v1','nonpositive-rs-walkforward-v1','stock-selection-repeatability-v1','common-coverage-evidence-v1','top10-marketcap-strategies-v1','top10-yearly-results-v1','top10-multiyear-stability-v1','nonpositive-rs-shared-capital-v1','nonpositive-rs-shared-2024-v1','rs-priority-attribution-v1','zerodha-cash-availability-v1','zerodha-allin-yearly-v1','zerodha-allin-multiyear-v1','reliance-price-patterns-v1','reliance-price-patterns-v2']
LIMIT=5*1024*1024
START='# BEGIN additional research publications'
END='# END additional research publications'
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 dest=ROOT/'docs/repository';dest.mkdir(exist_ok=True);records=[];allow=[]
 for release in RELEASES:
  folder=ROOT/'outputs'/release;assert folder.is_dir(),release
  for p in sorted(folder.iterdir()):
   if not p.is_file() or p.suffix.lower() not in {'.md','.csv','.json','.html','.pdf'}:continue
   rel=p.relative_to(ROOT).as_posix();n=p.stat().st_size;original_hash=sha(p)
   if n>LIMIT:
    target=dest/'research_exports'/release/(p.name+'.gz');target.parent.mkdir(parents=True,exist_ok=True)
    with p.open('rb') as src,target.open('wb') as out:
     with gzip.GzipFile(fileobj=out,mode='wb',filename='',mtime=0,compresslevel=6) as gz:shutil.copyfileobj(src,gz)
    h=hashlib.sha256()
    with gzip.open(target,'rb') as f:
     for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    assert h.hexdigest()==original_hash;published=target;kind='GZIP_DERIVED_EXPORT_RESTORE_TO_ORIGINAL_PATH'
   else:published=p;kind='DIRECT_REPORT_OR_RESULT';allow.append('!/'+rel)
   assert sha(p)==original_hash
   records.append(dict(source_path=rel,source_bytes=n,source_sha256=original_hash,published_path=published.relative_to(ROOT).as_posix(),published_bytes=published.stat().st_size,published_sha256=sha(published),storage=kind))
 ignore=ROOT/'.gitignore';s=ignore.read_text()
 if START in s:s=s[:s.index(START)].rstrip()+'\n'
 ignore.write_text(s.rstrip()+'\n\n'+START+'\n'+'\n'.join(allow)+'\n'+END+'\n')
 index=dict(scope='ALL_UPDATED_SOURCE_DOCS_TESTS_CONFIGS_AND24ROOT_RESEARCH_RELEASE_REPORTS_RESULTS',releases=RELEASES,files=records,source_bytes=sum(r['source_bytes'] for r in records),published_bytes=sum(r['published_bytes'] for r in records),compressed_threshold_bytes=LIMIT,bulk_raw_market_data=False,raw_case_shards_and_input_capsules=False,credentials=False,restore_command='python3 scripts/restore_research_git_exports.py',original_files_modified=False)
 (dest/'research_update_index.json').write_text(json.dumps(index,indent=2)+'\n');print({k:v for k,v in index.items() if k not in ['files','releases']});print('Research exports',len(records),'compressed',sum(r['storage'].startswith('GZIP') for r in records))
if __name__=='__main__':main()
