#!/usr/bin/env python3
"""Run every unittest module in a fresh process to isolate legacy global state."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import argparse,json,os,re,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workers',type=int,default=4);p.add_argument('--json-output',type=Path);args=p.parse_args()
 if not 1<=args.workers<=8:p.error('--workers must be between1and8')
 env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(ROOT/'src'),str(ROOT/'tests'),str(ROOT)]));modules=sorted(f.stem for f in (ROOT/'tests').glob('test_*.py'));start=time.monotonic()
 def run(module):
  result=subprocess.run([sys.executable,'-m','unittest',module],cwd=ROOT,env=env,capture_output=True,text=True);log=result.stdout+result.stderr;ran=re.search(r'Ran (\d+) tests?',log);skip=re.search(r'skipped=(\d+)',log)
  return dict(module=module,returncode=result.returncode,tests=int(ran[1]) if ran else 0,skipped=int(skip[1]) if skip else 0,failure_log=log if result.returncode else '')
 with ThreadPoolExecutor(max_workers=args.workers) as pool:results=[f.result() for f in as_completed([pool.submit(run,m) for m in modules])]
 summary=dict(status='PASS' if all(r['returncode']==0 for r in results) else 'FAIL',isolation='FRESH_PYTHON_PROCESS_PER_TEST_MODULE',modules=len(results),tests=sum(r['tests'] for r in results),skipped=sum(r['skipped'] for r in results),elapsed_seconds=round(time.monotonic()-start,1),module_results=sorted(results,key=lambda r:r['module']))
 if args.json_output:args.json_output.parent.mkdir(parents=True,exist_ok=True);args.json_output.write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps({k:v for k,v in summary.items() if k!='module_results'}))
 for r in results:
  if r['returncode']:print(r['module']+'\n'+r['failure_log'],file=sys.stderr)
 return 0 if summary['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
