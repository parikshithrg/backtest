"""Linux-only owned process isolation; never signals an unverified process group."""
from pathlib import Path
import ctypes,os,signal

def process_info(pid):
 try:
  raw=Path(f'/proc/{pid}/stat').read_text();parts=raw[raw.rfind(')')+2:].split();args=Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
  return dict(pid=int(pid),state=parts[0],group=int(parts[2]),session=int(parts[3]),start=parts[19],args=args,uid=Path(f'/proc/{pid}').stat().st_uid)
 except (OSError,ValueError,IndexError):return None

def owned_alive(pid,start,marker):
 p=process_info(pid)
 return bool(p and p['state']!='Z' and p['uid']==os.getuid() and p['start']==str(start) and any(str(marker).encode()==a for a in p['args']))

def kill_job_group(pid,job_id):
 if not pid or pid<=1 or pid==os.getpgrp():return False
 # A dead leader may still have forked task workers. Identify members by both
 # original isolated session/group and the exact job argument before signaling.
 found=False
 for path in Path('/proc').iterdir():
  if not path.name.isdigit():continue
  p=process_info(path.name)
  if p and p['uid']==os.getuid() and p['group']==pid and p['session']==pid and job_id.encode() in p['args'] and b'_run' in p['args']:found=True;break
 if found:
  try:os.killpg(pid,signal.SIGKILL)
  except ProcessLookupError:pass
 return found

def isolate_runner(parent_pid,parent_start):
 # Popen(start_new_session=True) is mandatory. Parent death must terminate its
 # entire pool, not leave detached computations able to publish stale results.
 if os.getpid()!=os.getpgrp():raise RuntimeError('Runner is not in an isolated process group')
 def terminate(_sig,_frame):os.killpg(os.getpgrp(),signal.SIGKILL)
 signal.signal(signal.SIGTERM,terminate);signal.signal(signal.SIGINT,terminate)
 libc=ctypes.CDLL(None,use_errno=True)
 if libc.prctl(1,signal.SIGTERM,0,0,0)!=0:raise OSError(ctypes.get_errno(),'Cannot arm parent-death signal')
 p=process_info(parent_pid)
 if os.getppid()!=parent_pid or not p or p['start']!=str(parent_start):terminate(None,None)
