"""Tests true Studio 18 code, with tiny fake weights and synthetic traces; no inference."""
import os,sys,tempfile,json,hashlib,io
from pathlib import Path
from unittest.mock import patch
APP=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
sys.path[:0]=[str(APP),str(APP/'team10'),str(APP/'team11')]
os.environ['DOI7_HOME']=str(APP)
import models17,backend,agents,boot,staff17
R=[]
def case(name,fn):
 try:
  import contextlib
  with contextlib.redirect_stdout(sys.stderr):fn()
  R.append(dict(name=name,passed=True))
 except Exception as e:R.append(dict(name=name,passed=False,error=type(e).__name__+': '+str(e)))
def eq(a,b):
 assert a==b,(a,b)
def data_spec(data):
 return dict(name='test.gguf',local='local.gguf',size=len(data),sha256=hashlib.sha256(data).hexdigest())
def trace(role='g01-reader_a',key='brief',ans='{"x":"yes"}',finish='stop',schema=True):
 model=role.split('-',1)[1]; meta=backend.CONFIG[model]
 req=dict(model=role,messages=[dict(role='user',content='test')],max_tokens=65,stream=False,temperature=.05,seed=1)
 if schema:req['response_format']=dict(type='json_schema',json_schema=dict(name='answer',strict=True,schema=backend.obj(x=['yes','no'])))
 return dict(key=key,role=role,repo=meta['repo'],sha256=meta['files'][0]['sha256'],request=req,id='fixture-id',finish=finish,answer=ans,usage={},elapsed=.1,time='fixture')
class Response(io.BytesIO):
 def __init__(self,content,status=200,headers=None):super().__init__(content);self.status=status;self.headers=headers or {'Content-Length':str(len(content))}
 def geturl(self):return 'https://example.invalid/model'
def fetch_case(kind):
 with tempfile.TemporaryDirectory() as q:
  target=Path(q)/'local.gguf';temp=target.with_suffix('.gguf.partial');data=b'correct data';spec=data_spec(data);calls=[]
  if kind=='empty':temp.write_bytes(b'')
  if kind=='wrong':temp.write_bytes(b'x'*len(data))
  if kind=='oversize':temp.write_bytes(b'x'*(len(data)+2))
  if kind=='no-range':temp.write_bytes(data[:4])
  if kind=='interrupt':
   class Interrupt(Response):
    def read(self,*a):
     if self.tell():raise OSError('simulated interrupt')
     return super().read(4)
  def open_(req,timeout=180):
   calls.append(req.headers.get('Range'))
   if kind=='interrupt' and len(calls)==1:return Interrupt(data,headers={'Content-Length':str(len(data))})
   if kind=='interrupt' and len(calls)>1:
    return Response(data[4:],206,{'Content-Range':f'bytes 4-{len(data)-1}/{len(data)}','Content-Length':str(len(data)-4)})
   return Response(data)
  with patch('models17.urllib.request.urlopen',open_):models17._fetch(target,'https://example.invalid/model',spec)
  eq(target.read_bytes(),data)
def shadow():
 with tempfile.TemporaryDirectory() as q:
  p=Path(q);bad=p/'bad';good=p/'good';bad.mkdir();good.mkdir();data=b'actual';spec=data_spec(data)
  (bad/'local.gguf').write_bytes(b'wrong!');(good/'test.gguf').write_bytes(data)
  with patch.object(backend,'ROOT',p),patch.object(backend,'WEIGHTS',good),patch.dict(backend.CONFIG,{'fixture':{'files':[spec]}}):
   (p/'models').mkdir();(p/'models/local.gguf').write_bytes(b'wrong!')
   _,found=backend.locate('fixture');eq(found,[good/'test.gguf'])
def trace_tests(kind):
 with tempfile.TemporaryDirectory() as q:
  p=Path(q)/'g01-reader_a-brief.json'
  z=trace()
  if kind=='truncated':p.write_text('{"answer":')
  else:
   if kind=='length':z['finish']='length'
   if kind=='json':z['answer']='bad'
   if kind=='empty':z['answer']='{}'
   if kind=='model':z['sha256']='0'*64
   if kind=='schema':z['answer']='{"x":"invalid"}'
   p.write_text(json.dumps(z))
  if kind=='valid':eq(backend.trace_ready(p,z['role'],z['key']),True);eq(p.exists(),True)
  else:eq(backend.trace_ready(p,z['role'],z['key'],quarantine_bad=True),False);eq(p.exists(),False);assert list(p.parent.glob('*.hong-*'))
def resume():
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)), patch.dict(os.environ,{'DOI7_LUOT_MOI':'0'},clear=False):
   a=boot.workspace('--job');b=boot.workspace('--job');eq(a,b)
   (b/'DA-XUAT.txt').write_text('complete');c=boot.workspace('--job');assert c!=b
def resume_after_hold():
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)),patch.dict(os.environ,{'DOI7_LUOT_MOI':'0'}):
   held=boot.workspace('--job')
   (held/'traces/fixture.json').write_text(json.dumps(trace()))
   marker=held/'HOAN-TAT.txt';marker.write_text(json.dumps({'status':'HOLD'}))
   eq(boot.workspace('--resume'),held)
   fresh=boot.workspace('--job');assert fresh!=held
   eq(json.loads(marker.read_text())['status'],'HOLD')
   eq(boot.workspace('--job'),fresh)
def resume_shadow():
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)),patch.dict(os.environ,{'DOI7_LUOT_MOI':'0'}):
   genuine=boot.workspace('--job')
   (genuine/'traces/fixture.json').write_text(json.dumps(trace()))
   empty=genuine.parent/'17-job-99991231-235959-empty';(empty/'traces').mkdir(parents=True)
   eq(boot.workspace('--resume'),genuine)
   eq(boot.workspace('--job'),genuine)
def resume_checked_not_exported():
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)),patch.dict(os.environ,{'DOI7_LUOT_MOI':'0'}):
   checked=boot.workspace('--job')
   (checked/'HOAN-TAT.txt').write_text(json.dumps({'status':'CHECKED'}))
   assert boot.workspace('--job')!=checked
def resume_force_new():
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)),patch.dict(os.environ,{'DOI7_LUOT_MOI':'1'}):
   a=boot.workspace('--job')
   (a/'traces/fixture.json').write_text(json.dumps(trace()))
   assert boot.workspace('--job')!=a
def fake_launch(q,fail,interrupt=False):
 import build,deploy,models17
 job=dict(profiles=['p%02d'%i for i in range(17)],rules={'r':dict(failed=False,tested=True)})
 if fail=='team':job['rules']['r']['failed']=True
 def boom(*a,**k):raise (KeyboardInterrupt if interrupt else RuntimeError)('simulated '+fail)
 out=boot.workspace('--job');(out/'traces/fixture.json').write_text(json.dumps(trace()))
 with patch.object(models17,'import_adjacent',lambda *a:({},[])),patch.object(staff17,'work',boom if fail=='work' else lambda o:job),\
      patch.object(build,'assemble',boom if fail=='build' else lambda *a,**k:out/'game.html'),\
      patch.object(deploy,'job_test',boom if fail=='job_test' else lambda *a:{}),patch.object(deploy,'route_failure',lambda *a:None):
  try:boot.launch(out,'--job',Path(sys.executable))
  except (Exception,KeyboardInterrupt):pass
  else:raise AssertionError('launch did not fail')
 return out
def failed_not_reused(fail):
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)),patch.dict(os.environ,{'DOI7_LUOT_MOI':'0'}):
   out=fake_launch(q,fail);fresh=boot.workspace('--job');assert fresh!=out,'--job reused failed run'
   end=json.loads((out/'HOAN-TAT.txt').read_text('utf8'))
   eq(end['status'],'FAILED');eq(end['stage'],fail);assert 'simulated' in end['error'] or fail=='team'
   assert not (out/'DA-XUAT.txt').exists()
   eq(boot.workspace('--resume'),out)
def interrupted_reused(fail):
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)),patch.dict(os.environ,{'DOI7_LUOT_MOI':'0'}):
   out=fake_launch(q,fail,interrupt=fail!='work')
   assert not (out/'HOAN-TAT.txt').exists()
   eq(boot.workspace('--job'),out);eq(boot.workspace('--resume'),out)
def resume_prefers_interrupted():
 with tempfile.TemporaryDirectory() as q:
  with patch.object(boot,'P',Path(q)),patch.dict(os.environ,{'DOI7_LUOT_MOI':'0'}):
   cut=boot.workspace('--job');(cut/'traces/fixture.json').write_text(json.dumps(trace()))
   held=cut.parent/'17-job-99991231-235959-held';(held/'traces').mkdir(parents=True)
   (held/'traces/fixture.json').write_text(json.dumps(trace()));(held/'HOAN-TAT.txt').write_text(json.dumps({'status':'HOLD'}))
   eq(boot.workspace('--job'),cut);eq(boot.workspace('--resume'),cut)
def gate():
 assert hasattr(staff17,'evidence_gate')
 with tempfile.TemporaryDirectory() as q:
  p=Path(q);(p/'traces').mkdir();(p/'checks').mkdir();z=trace();(p/'traces/g01-reader_a-brief.json').write_text(json.dumps(z))
  report=staff17.evidence_gate(p);eq(report['release'],'hold');assert report['problems'];assert (p/'checks/Nghiem-thu-ho-so.json').exists()
def gate_valid(mode):
 assert hasattr(staff17,'evidence_gate')
 with tempfile.TemporaryDirectory() as q:
  p=Path(q);(p/'traces').mkdir();(p/'checks').mkdir();(p/'run').mkdir()
  def wr(path,obj):path.write_text(json.dumps(obj),encoding='utf8')
  def put(pid,model,key):
   role=pid.lower()+'-'+model;f=p/'traces'/(role+'-'+key+'.json');wr(f,trace(role,key));return f
  for i,model in enumerate(staff17.a.TEAM,1):
   for prefix in 'GS':
    pid=prefix+str(i).zfill(2)
    put(pid,model,'accept' if pid in ['G07','S07'] else 'brief')
  wr(p/'checks/training.json',[dict(actor=pid,trace='brief') for pid in ['G03','S03']])
  for pid in ['H10','N11','B12']:
   put(pid,'av','brief');put(pid,'screenwriter','poses');wr(p/'checks'/(pid+'-poses.json'),dict(issues=[],remaining=[]))
  leads={}
  assignments={'T08':{'credits':'recount','restore':'roundtrip','walking':'frames'},'M09':{'frames':'motion','credit':'combat','save':'interface'}}
  for pid,assignment in assignments.items():
   n=1 if pid=='T08' else 4
   history=[]
   for i,model in enumerate(['av','qa','gamedev','reader_a'][:n]):
    if i<3:put(pid,model,'candidate'+str(i+1))
    else:
     for letter in 'abc':put(pid,model,'exam'+str(i+1)+letter)
    history.append(dict(model=model,score=3 if i==n-1 else 2,accepted=i==n-1,assignment=assignment))
   leads[pid]=dict(matched=True,applicants=history,source=history[-1]['model'],effective=assignment)
   wr(p/'run'/(pid+'.json'),leads[pid])
  wr(p/'checks/lead-training.json',leads)
  if mode=='missing':(p/'traces/m09-reader_a-exam4c.json').unlink()
  if mode=='extra':put('M09','qa','extra')
  report=staff17.evidence_gate(p);eq(report['expected_profiles'],19);eq(report['expected_ballots'],27)
  eq(report['profiles']['T08']['need'],1);eq(report['profiles']['M09']['need'],6)
  eq(report['release'],'allow' if mode=='valid' else 'hold')
for k in ['empty','wrong','oversize','no-range','interrupt']:case('W_'+k,lambda k=k:fetch_case(k))
case('W_shadow',shadow)
for k in ['valid','truncated','length','json','empty','model','schema']:case('C_trace_'+k,lambda k=k:trace_tests(k))
case('C_resume',resume);case('C_resume_after_hold',resume_after_hold)
case('C_resume_shadow',resume_shadow);case('C_resume_checked_not_exported',resume_checked_not_exported)
case('C_resume_force_new',resume_force_new);case('C_gate_missing',gate)
for k in ['team','build','job_test']:case('C_failed_'+k,lambda k=k:failed_not_reused(k))
for k in ['work','build','job_test']:case('C_interrupt_'+k,lambda k=k:interrupted_reused(k))
case('C_resume_prefers_interrupted',resume_prefers_interrupted)
for mode in ['valid','missing','extra']:case('C_gate_variable_'+mode,lambda mode=mode:gate_valid(mode))
print(json.dumps(dict(reports=R,passed=sum(x['passed'] for x in R),total=len(R)),ensure_ascii=False,indent=2));sys.exit(0 if all(x['passed'] for x in R) else 1)
