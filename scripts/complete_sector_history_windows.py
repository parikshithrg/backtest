from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import date,timedelta
import json
from collect_nse_sector_history import fetch,OUT
if __name__=='__main__':
 manifest=json.loads((OUT/'history_manifest.json').read_text());bad=[r for r in manifest['results'] if r['status']=='UNAVAILABLE'];jobs=[]
 for r in bad:
  start=date.fromisoformat(r['start']);end=date.fromisoformat(r['end'])
  while start<=end:
   last=min(start+timedelta(days=29),end);jobs.append((r['index'],start,last));start=last+timedelta(days=1)
 with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,jobs))
 (OUT/'supplemental_history_manifest.json').write_text(json.dumps(dict(replaces_failed_parent_queries=bad,results=results),indent=2)+'\n');print('Supplemental',len(results),'unavailable',sum(r['status']=='UNAVAILABLE' for r in results))
