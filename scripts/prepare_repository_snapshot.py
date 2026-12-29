#!/usr/bin/env python3
"""Inventory local-only data and select reproducible public research details."""
from pathlib import Path
from collections import defaultdict
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def main():
 report_paths=set(ROOT.glob('outputs/*/*.md'))
 for publication in ROOT.glob('outputs/*/publication.json'):
  d=json.loads(publication.read_text())
  if d.get('status')=='COMPLETE_CONDITIONAL_RESEARCH':
   report_paths.add(publication)
   for n,h in d['files'].items():
    p=publication.parent/n
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h,n
    report_paths.add(p)
 for folder in ['research-confirmation-20261228','mean-reversion-20261228','four-arm-trend-20261228','release-verification-20261228','robustness-shared-20261222']:
  p=ROOT/'outputs'/folder
  for n in ['manifest.json','receipt.json','summary.json','execution_summary.json','book_summary.json','experiment_index.json','independent_verification.json','preservation_check.json','site_verification.json','browser_verification.json']:
   if (p/n).exists():report_paths.add(p/n)
 for folder in ['chance','costs','shared']:
  p=ROOT/'outputs/research-confirmation-20261228'/folder
  for f in p.iterdir():
   if f.is_file() and f.suffix in {'.md','.csv','.json'}:report_paths.add(f)
 lines=['__pycache__/','*.py[cod]','.venv/','.env','.env.*','!.env.example','.pytest_cache/','*.log','*.sqlite3','*.sqlite3-*','*.db','*.db-*','/data/**','!/data/fixtures/','!/data/fixtures/**','!/data/reference/','!/data/reference/**','!/data/research_trials/','!/data/research_trials/**','/outputs/**','!/outputs/*/']
 for p in sorted(report_paths):
  rel=p.relative_to(ROOT)
  for d in reversed(rel.parents):
   if str(d) not in ['.','outputs']:lines.append('!/'+d.as_posix()+'/')
  lines.append('!/'+rel.as_posix())
 (ROOT/'.gitignore').write_text('\n'.join(dict.fromkeys(lines))+'\n')
 dest=ROOT/'docs/repository';dest.mkdir(exist_ok=True)
 groups=defaultdict(lambda:[0,0]);count=total=0
 with (dest/'local_data_inventory.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['local_relative_path','bytes','github_scope'])
  for base in ['data','outputs']:
   for p in sorted((ROOT/base).rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:continue
    rel=p.relative_to(ROOT);n=p.stat().st_size
    included=p in report_paths or rel.parts[:2] in [('data','fixtures'),('data','reference'),('data','research_trials')]
    scope='TRACKED_REPORT_OR_FIXTURE' if included else 'LOCAL_ONLY_BULK_DATA_OR_RUNTIME'
    w.writerow([rel.as_posix(),n,scope]);g='/'.join(rel.parts[:2]);groups[g][0]+=1;groups[g][1]+=n;count+=1;total+=n
 (dest/'snapshot_summary.json').write_text(json.dumps({'scope':'CODE_DOCUMENTATION_CONFIG_TESTS_REPORTS_AND_RESULT_EXPORTS','local_inventory_files':count,'local_inventory_bytes':total,'selected_report_files':len(report_paths),'selected_report_bytes':sum(p.stat().st_size for p in report_paths),'groups':dict(sorted(groups.items())),'inventory_hashes':'Existing research/source manifests retain original hashes. This packaging inventory records paths and sizes, not a new full warehouse checksum.','credentials_included':False,'bulk_data_included':False},indent=2)+'\n')
 print('Selected',len(report_paths),'reports/evidence files; inventoried',count,'local data/result files.')
if __name__=='__main__':main()
