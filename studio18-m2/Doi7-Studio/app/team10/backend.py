"""One isolated loopback LLM per role. No generated commands, downloads, or external inference."""
from pathlib import Path
import sys, re, secrets, tempfile, platform
if sys.platform=='win32':import msvcrt
else:import fcntl
import os, time, json, hashlib, socket, subprocess, http.client, datetime, contextlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from team11.doi7_guard import atomic_write_json, read_json_safe, quarantine
ROOT=Path(__file__).resolve().parent.parent/'upgrade'
CONFIG=json.loads((ROOT/'models.json').read_text(encoding="utf-8"))
SERVER=Path(os.environ.get("TEAM_SERVER",ROOT.parent/'scratch/llama-b13504/llama-server')).resolve()
WEIGHTS=Path(os.environ.get("TEAM_WEIGHTS",ROOT.parent/'scratch/weights')).resolve()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def check(path,entry):
 if path.stat().st_size!=entry['size']: raise ValueError('Unexpected length for '+str(path))
 with path.open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=entry['sha256']:raise ValueError('Digest mismatch for '+str(path))
def resolve_files(model,folders):
 paths=[];missing=[]
 for entry in model['files']:
  names=list(dict.fromkeys([entry.get('local',entry['name']),entry['name']]))
  found=None
  for folder in folders:
   for name in names:
    p=Path(folder)/name
    if not p.is_file() or p.is_symlink():continue
    try:
     if sys.platform=='win32' and p.resolve().drive.upper()!='C:':continue
     check(p,entry)
    except (OSError,ValueError) as exc:
     print('Giữ nguyên mô hình sai:',name,str(exc),flush=True);continue
    found=p.resolve();break
   if found:break
  if found:paths.append(found)
  else:missing.append(entry['name'])
 if missing:raise FileNotFoundError('Thiếu mô hình đã xác minh: '+', '.join(missing))
 return paths

def locate(role,old=False):
 model=CONFIG[role] if not old else next(m for m in json.loads((ROOT/'sources/manifest.json').read_text()) if m['id']==role)
 roots=[ROOT/'models',ROOT.parent.parent/'models',ROOT.parent.parent/'models/verified',ROOT.parent/'models',WEIGHTS]
 roots.extend(Path(os.environ[k]) for k in ('TEAM_MODELS','DOI7_OLD') if k in os.environ)
 return model,resolve_files(model,roots)

def schema_valid(value,schema):
 if not isinstance(value,dict) or not value:return False
 props=schema.get('properties',{})
 if not set(schema.get('required',[]))<=set(value):return False
 if schema.get('additionalProperties') is False and set(value)-set(props):return False
 for k,v in value.items():
  spec=props.get(k,{})
  if spec.get('type')=='string' and not isinstance(v,str):return False
  if 'enum' in spec and v not in spec['enum']:return False
 return True

def request_config(role,prompt,limit,temp,seed,system=None,schema=None):
 msgs=[] if not system else [dict(role='system',content=system)]
 msgs.append(dict(role='user',content=prompt))
 cfg=dict(model=role,messages=msgs,max_tokens=limit,stream=False,temperature=temp,seed=seed)
 if schema is not None:cfg['response_format']=dict(type='json_schema',json_schema=dict(name='answer',strict=True,schema=schema))
 return cfg

def trace_issue(rec,role,key,cfg=None,model=None):
 if not isinstance(rec,dict):return 'malformed'
 model=model or CONFIG.get(role.split('-',1)[-1])
 if not model or rec.get('role')!=role or rec.get('key')!=key or rec.get('repo')!=model['repo'] or rec.get('sha256')!=model['files'][0]['sha256']:return 'wrong_model'
 req=rec.get('request')
 if not isinstance(req,dict) or req.get('model')!=role or (cfg is not None and req!=cfg):return 'wrong_request'
 if not rec.get('id') or rec.get('finish')!='stop':return 'not_stop'
 ans=rec.get('answer')
 if not isinstance(ans,str) or not ans.strip():return 'empty'
 fmt=req.get('response_format')
 if fmt is not None:
  try:
   schema=fmt['json_schema']['schema']
   value=json.loads(ans)
   if not schema_valid(value,schema):return 'schema'
  except (KeyError,TypeError,ValueError,AttributeError):return 'invalid_json'
 return None

def trace_ready(path,role,key,cfg=None,model=None,quarantine_bad=False):
 path=Path(path)
 if not path.exists():return False
 if path.is_symlink():raise ValueError('Không chấp nhận vết chuyển hướng.')
 rec,err=read_json_safe(path)
 issue=err or trace_issue(rec,role,key,cfg,model)
 if issue and quarantine_bad:quarantine(path,issue)
 return not issue

def request(port,path,data=None,timeout=4,key=None):
 c=http.client.HTTPConnection('127.0.0.1',port,timeout=timeout)
 try:
  headers={'Content-Type':'application/json'}
  if key:headers['Authorization']='Bearer '+key
  c.request('POST' if data is not None else 'GET',path,None if data is None else json.dumps(data).encode(),headers)
  r=c.getresponse()
  if r.status!=200: raise RuntimeError('HTTP '+str(r.status)+' '+r.read(300).decode(errors='replace'))
  return json.loads(r.read(2**21))
 finally:c.close()


WINDOWS=sys.platform=='win32'
GPU_SERVER=Path(os.environ.get('TEAM_SERVER_GPU',SERVER.parent.parent/'vulkan'/SERVER.name)).resolve()
RESERVE_MIB=512
DEVICE_ROW=re.compile(r'^\s*(Vulkan\d+):\s+(.+?)\s+\((\d+) MiB,\s*(\d+) MiB free\)',re.M|re.I)
OFFLOAD=re.compile(r'\boffloaded\s+(\d+)\s*/\s*(\d+)\s+layers?\s+to\s+GPU\b',re.I)
CHILD_FLAGS=getattr(subprocess,'CREATE_NO_WINDOW',0)
def available_threads():
 n=getattr(os,'process_cpu_count',os.cpu_count)() or 1
 if hasattr(os,'sched_getaffinity'):
  n=min(n,len(os.sched_getaffinity(0)))
  quota=Path('/sys/fs/cgroup/cpu.max')
  if quota.is_file():
   limit,period=quota.read_text().split()
   if limit!='max':n=min(n,(int(limit)+int(period)-1)//int(period))
 elif sys.platform=='win32' and n<=64:
  # Respect a process affinity assignment on single-group hosts.
  import ctypes as c
  mask,system=c.c_size_t(),c.c_size_t()
  if c.windll.kernel32.GetProcessAffinityMask(c.c_void_p(-1),c.byref(mask),c.byref(system)) and mask.value:
   n=min(n,mask.value.bit_count())
 return max(1,n)

def child_cpu_seconds(process):
 if sys.platform!='win32':return None
 import ctypes as c
 times=(c.c_uint64(),c.c_uint64(),c.c_uint64(),c.c_uint64())
 if c.windll.kernel32.GetProcessTimes(c.c_void_p(int(process._handle)),*(c.byref(t) for t in times)):
  return (times[2].value+times[3].value)/10_000_000
 return None

def child_env():
 # Local files only. Do not inherit llama.cpp options from another installation.
 return {k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_ARG_','LLAMA_API_KEY'))}

def probe_text(flag):
 r=subprocess.run([str(GPU_SERVER),flag],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                  stderr=subprocess.STDOUT,timeout=20,env=child_env(),creationflags=CHILD_FLAGS)
 if r.returncode:raise RuntimeError(flag+' returned '+str(r.returncode))
 return r.stdout.decode('utf-8','replace')

def gpu_options(report,files):
 if not GPU_SERVER.is_file():raise RuntimeError('Vulkan runtime unavailable')
 if sys.platform=='win32':
  import ctypes as c
  # Use the system loader, without installing or changing graphics drivers.
  c.WinDLL('vulkan-1.dll',winmode=0x800)
 listing=probe_text('--list-devices')
 cards=[]
 for identifier,name,total,free in DEVICE_ROW.findall(listing):
  emulated=bool(re.search(r'llvmpipe|swiftshader|lavapipe|basic render driver|software rasterizer',name,re.I))
  cards.append(dict(id=identifier,name=name,totalMiB=int(total),freeMiB=int(free),software=emulated))
 report['devices']=cards
 if not cards:raise RuntimeError('No Vulkan adapter listed')
 active=sorted((d for d in cards if not d['software'] and d['freeMiB']>RESERVE_MIB),
               key=lambda d:d['freeMiB'],reverse=True)
 if not active:raise RuntimeError('Only software devices or insufficient free VRAM')
 help_text=probe_text('--help')
 fit=bool(re.search(r'--fit(?:[ ,=\t\n]|$)',help_text))
 report['hasFit']=fit
 if fit:
  # Let llama.cpp estimate the graph, context and model before allocating layers.
  args=['--fit','on','-ngl','auto']
  if '--fit-target' in help_text:args+=['--fit-target',str(RESERVE_MIB)]
 else:
  # Older servers without the estimator only try cards large enough for the whole model.
  if active[0]['freeMiB']*1048576 < sum(p.stat().st_size for p in files)*1.5+1024**3:
   raise RuntimeError('Insufficient GPU memory without --fit')
  active=active[:1]
  args=['-ngl','999']
 report['selected']=[d['id'] for d in active]
 return ['--device',','.join(report['selected']),'--log-verbosity','4','--log-colors','off']+args

def hardware_record():
 return dict(runId=secrets.token_hex(8),time=now(),cpu=platform.processor() or platform.machine(),
             logicalCPUs=os.cpu_count(),threads=available_threads(),devices=[],selected=[])

def probe_hardware(out):
 # Device discovery is separate from evidence of model execution.
 entry=hardware_record()
 entry['type']='probe'
 try:
  if not WINDOWS:raise RuntimeError('Windows Vulkan runtime not active')
  gpu_options(entry,[])
 except (OSError,RuntimeError,ValueError,subprocess.SubprocessError) as exc:
  entry['fallback']=dict(phase='probe',reason=str(exc)[:320])
 write_report(Path(out)/'checks'/'Hardware.json',entry)
 return entry

def read_offload(logpath,offset,attempt):
 # Resume appends to the same log. Ignore any records from earlier invocations.
 with logpath.open('rb') as stream:
  stream.seek(offset)
  lines=stream.read().decode('utf-8','replace').splitlines()
 summaries=[(line,m) for line in lines if (m:=OFFLOAD.search(line))]
 if not summaries:raise RuntimeError('No offload count in this server log')
 line,count=summaries[-1]
 used,total=map(int,count.groups())
 attempt.update(layersOffloaded=used,layersTotal=total,evidence=line[:512])
 if not 0<used<=total:raise RuntimeError('No model layers confirmed on GPU')
 attempt['modelBuffersMiB']={name:float(amount) for name,amount in re.findall(
  r'(Vulkan\d+)\s+model buffer size\s*=\s*([0-9]+(?:\.[0-9]+)?) MiB','\n'.join(lines),re.I)}

def write_report(path,entry):
 # Called while holding the job inference lock. Publish a complete JSON file even on interruption.
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():doc=json.loads(path.read_text(encoding='utf-8'))
 else:doc=dict(schema='avalon-hardware-1',runs=[])
 if doc['runs'] and doc['runs'][-1]['runId']==entry['runId']:doc['runs'][-1]=entry
 else:doc['runs'].append(entry)
 doc['updated']=now()
 with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=path.parent,delete=False) as temp:
  json.dump(doc,temp,ensure_ascii=False,indent=2)
 try:os.replace(temp.name,path)
 finally:Path(temp.name).unlink(missing_ok=True)

class Agent:
 def __init__(self,role,folder,old=False,ctx=4096,threads=3):
  self.role=role;self.old=old;self.folder=Path(folder);self.folder.mkdir(exist_ok=True,parents=True)
  self.model,self.files=locate(role,old);self.ctx=ctx;self.threads=threads
 def __enter__(self):
  # Only one local model owns an inference context at a time.
  self.lock=(self.folder/'.inference.lock').open('a+')
  if os.name=="nt":
   self.lock.seek(0);msvcrt.locking(self.lock.fileno(),msvcrt.LK_NBLCK,1)
  else:fcntl.flock(self.lock,fcntl.LOCK_EX)
  try:return self.start()
  except BaseException:
   self.lock.close();raise
 def report(self):
  if not WINDOWS:return
  try:write_report(self.folder.parent/'checks'/'Hardware.json',self.info)
  except (OSError,ValueError,TypeError,KeyError) as exc:
   print('Hardware.json:',str(exc)[:200],flush=True)
 def start(self):
  # team10.Worker supplies its own constructor; initialize runtime state here.
  self.proc=None
  self.logpath=self.folder/(self.role+'.log')
  host=hardware_record()
  self.threads=max(1,min(host['threads'],int(self.threads)))
  self.info=dict(host,type='model',role=self.role,model=self.model['repo'],
                 threads=self.threads,attempts=[],completions=[])
  if WINDOWS:
   try:
    options=gpu_options(self.info,self.files)
    self.launch('vulkan',GPU_SERVER,options)
    return self
   except (OSError,ValueError,RuntimeError,subprocess.SubprocessError,http.client.HTTPException,KeyError,TypeError,AttributeError,IndexError) as exc:
    self.fallback('startup',exc)
  self.launch('cpu',SERVER,['-ngl','0'])
  return self
 def fallback(self,phase,exc):
  self.close()
  reason=type(exc).__name__+': '+str(exc)[:320]
  self.info['fallback']=dict(phase=phase,reason=reason)
  print(self.role,'Vulkan → CPU',phase,reason,flush=True)
  self.report()
 def launch(self,backend,binary,options):
  with socket.socket() as s:
   s.bind(('127.0.0.1',0));self.port=s.getsockname()[1]
  self.backend=backend
  self.key=secrets.token_hex(24)
  args=[str(binary),'--poll','0','--host','127.0.0.1','--port',str(self.port),
        '--parallel',str(getattr(self,'slots',1)),'-c',str(self.ctx),'-t',str(self.threads),
        '--threads-batch',str(self.threads),*options,'--no-webui','--reasoning','off',
        '--alias',self.role,'-m',str(self.files[0])]
  if len(self.files)>1:args.extend(['--mmproj',str(self.files[1])])
  attempt=dict(backend=backend,options=options,status='starting',time=now(),log=self.logpath.name)
  self.info['attempts'].append(attempt)
  self.report()
  started=time.monotonic()
  try:
   with self.logpath.open('ab') as log:
    log.write(('\n'+now()+' '+backend+' threads='+str(self.threads)+'\n').encode());log.flush()
    offset=log.tell()
    env=child_env()
    env.update(LLAMA_API_KEY=self.key,LLAMA_ARG_OFFLINE='1')
    self.proc=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=log,stderr=log,env=env,creationflags=CHILD_FLAGS)
   deadline=time.monotonic()+180
   while time.monotonic()<deadline:
    status=self.proc.poll()
    if status is not None:raise RuntimeError('Server exit '+str(status)+', see '+self.logpath.name)
    try:
     if request(self.port,'/health',timeout=1,key=self.key).get('status')=='ok':break
    except (ValueError,RuntimeError,OSError,http.client.HTTPException):pass
    time.sleep(.5)
   else:raise TimeoutError('Server not ready')
   models=request(self.port,'/v1/models',key=self.key)['data']
   if self.role not in [x['id'] for x in models]:raise RuntimeError('Wrong server model')
   if backend=='vulkan':read_offload(self.logpath,offset,attempt)
   attempt['status']='ready'
   self.info['activeBackend']=backend
   print(self.role,backend,'threads='+str(self.threads),'GPU layers='+str(attempt.get('layersOffloaded',0)),flush=True)
  except BaseException as exc:
   attempt.update(status='failed',error=type(exc).__name__+': '+str(exc)[:320])
   self.close()
   raise
  finally:
   attempt['startupSeconds']=round(time.monotonic()-started,3)
   self.report()
 def close(self):
  if self.proc is not None and self.proc.poll() is None:
   self.proc.terminate()
   try:self.proc.wait(timeout=10)
   except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait()
 def __exit__(self,*args):
  try:self.close()
  finally:self.lock.close()
 def complete(self,cfg):
  t=time.monotonic()
  before=child_cpu_seconds(self.proc)
  res=request(self.port,'/v1/chat/completions',cfg,timeout=max(650,cfg['max_tokens']*2),key=self.key)
  if res.get('model')!=self.role:raise RuntimeError('Unexpected completion model')
  choice=res['choices'][0]
  ans=choice['message']['content']
  if not isinstance(ans,str) or not ans.strip() or choice['finish_reason']=='error':
   raise RuntimeError('No valid completion')
  elapsed=time.monotonic()-t
  done=child_cpu_seconds(self.proc)
  usage=res['usage']
  sample=dict(backend=self.backend,elapsed=round(elapsed,3),completionTokens=usage.get('completion_tokens'),
              promptTokens=usage.get('prompt_tokens'),finish=choice['finish_reason'])
  if before is not None and done is not None:
   sample['serverCPUSeconds']=round(done-before,3)
   sample['meanCPUCores']=round((done-before)/max(.001,elapsed),2)
  timings=res.get('timings') or {}
  for field in ['prompt_per_second','predicted_per_second']:
   if isinstance(timings.get(field),(int,float)):sample[field]=timings[field]
  if not res.get('id'):raise RuntimeError('No response id')
  self.info['completions'].append(sample)
  self.report()
  return res

 def ask(self,key,prompt,limit=128,temp=0,seed=47,system=None,schema=None):
  outfile=self.folder/(self.role+'-'+key+'.json')
  cfg=request_config(self.role,prompt,limit,temp,seed,system,schema)
  if trace_ready(outfile,self.role,key,cfg,self.model,quarantine_bad=True):return json.loads(outfile.read_text(encoding='utf8'))['answer']
  t=time.monotonic()
  try:res=self.complete(cfg)
  except (OSError,ValueError,RuntimeError,http.client.HTTPException,KeyError,TypeError,IndexError,AttributeError) as exc:
   if self.backend!='vulkan':
    self.info['failure']=dict(phase='inference',message=str(exc)[:320])
    self.report()
    raise
   self.fallback('inference',exc)
   self.launch('cpu',SERVER,['-ngl','0'])
   try:res=self.complete(cfg)
   except Exception as retry:
    self.info['failure']=dict(phase='inference',message=str(retry)[:320])
    self.report()
    raise
  ch=res['choices'][0];ans=ch['message']['content']
  rec=dict(time=now(),key=key,role=self.role,repo=self.model['repo'],sha256=self.model['files'][0]['sha256'],request=cfg,id=res['id'],usage=res['usage'],elapsed=round(time.monotonic()-t,3),finish=ch['finish_reason'],answer=ans)
  atomic_write_json(outfile,rec)
  issue=trace_issue(rec,self.role,key,cfg,self.model)
  if issue:
   quarantine(outfile,issue)
   raise ValueError(self.role+' '+key+': '+issue)
  print(self.role,key,rec['elapsed'],ch['finish_reason'],repr(ans[:120]),flush=True)
  return ans
def obj(**fields):
 return {'type':'object','properties':{k:{'type':'string','enum':v} if isinstance(v,list) else v for k,v in fields.items()},'required':list(fields),'additionalProperties':False}

