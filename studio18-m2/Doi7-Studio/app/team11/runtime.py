"""Use the machine's available CPU budget without hard-coded laptop or cloud profiles."""
import math,os,sys,json,subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
def workers():
 n=getattr(os,'process_cpu_count',os.cpu_count)() or 1
 if hasattr(os,'sched_getaffinity'):n=min(n,len(os.sched_getaffinity(0)))
 p=Path('/sys/fs/cgroup/cpu.max')
 if p.is_file():
  a,b=p.read_text().split()
  if a!='max':n=min(n,math.ceil(int(a)/int(b)))
 return max(1,n)
def tree(tr,x):
 while isinstance(tr,list):
  f,k,a,b=tr
  tr=a if x[f]<=k else b
 return tr
from contextlib import contextmanager
import time
@contextmanager
def reserve(path):
 # The OS releases the advisory lock even if the process exits abnormally.
 if path.is_symlink():raise ValueError('Invalid lock file')
 with path.open('a+b') as lock:
  if not lock.tell():lock.write(b'0');lock.flush()
  lock.seek(0)
  if os.name=='nt':
   import msvcrt
   printed=False
   while True:
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1);break
    except OSError as error:
     if error.errno not in (11,13,35,36):raise
     if not printed:print('Đang chờ tác vụ mô hình trước kết thúc. Ctrl+C để hủy.',flush=True);printed=True
     time.sleep(.5)
  else:
   import fcntl
   fcntl.flock(lock,fcntl.LOCK_EX)
  try:yield
  finally:
   if os.name=='nt':msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
   else:fcntl.flock(lock,fcntl.LOCK_UN)
