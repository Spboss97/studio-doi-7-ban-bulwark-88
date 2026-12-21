"""Collect independent model proposals. This module has no access to any scoring function."""
import sys,os,json,base64,hashlib
from pathlib import Path
from backend import Agent,CONFIG,check,obj,ROOT,SERVER,WEIGHTS,resolve_files,trace_ready,request_config,trace_issue
from team11.doi7_guard import atomic_write_json
BASE=Path(__file__).resolve().parent
TOP=BASE.parent
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def store(p,v):
 p.parent.mkdir(exist_ok=True,parents=True)
 text=json.dumps(v,ensure_ascii=False,indent=1)+'\n'
 if p.exists():
  if read(p)!=v:raise ValueError('Conflicting output '+p.name)
 else:atomic_write_json(p,v)
def paths(role):
 dirs=[Path(os.environ.get('TEAM_MODELS',TOP.parent/'models')),TOP.parent/'models/verified',TOP/'models',TOP.parent/'Doi7-11/models',WEIGHTS,Path(os.environ.get('DOI7_OLD',WEIGHTS))]
 return resolve_files(CONFIG[role],dirs)
def brief(kind,raw,seat):
 tiny=list('0123456789')
 if kind=='gamedev':
  data=raw[0 if seat=='original' else 1]
  if data['kind']=='cluster':
   return data['brief']+'\nExtract the rule. tile = clicked value. minimum = smallest allowed size, independent of how many directions a cell has. empty = filler. towards = direction nonempty values travel. scope = lines to compact. goal = value that must disappear.',dict(tile=tiny,minimum=tiny[1:],empty=tiny,towards=['left','right','up','down'],scope=['single','all'],goal=tiny)
  fields={a+'_'+k:v for a in ['odd','even'] for k,v in [('move',['left','up','right','down']),('steps',tiny[1:]),('reverse',['row','column'])]}
  return data['brief']+'\nFor each parity give movement direction, unsigned step count and the axis to reverse AFTER shifting.',fields
 if kind=='reader_a':
  names=[q['id'] for q in raw['builds']]
  prompt='For each build check: incomplete if levels<total; crash if crashes>0; stale if test<=fix. Only a build with no violations passes. Identify one build per field. Each ID occurs once.'
  opts={k:names for k in ['incomplete','crash','stale','pass']}
 elif kind=='reader_b':
  prompt='Simulate these actions. Top left=(0,0), DOWN adds y. Start is not counted in depth. Invalid movement into wall or outside is blocked, position unchanged. Only successful movement pushes the old position. UNDO pops the last state. Count all blocked attempts. Give final position, blocked count and remaining history depth.'
  if len(raw['actions'])>180 or max(raw['width'],raw['height'])>512:raise ValueError('Bản đồ quá lớn cho ngữ cảnh mô hình. Dùng lệnh 03.')
  opts={k:list(map(str,range(v))) for k,v in [('x',raw['width']),('y',raw['height']),('blocked',len(raw['actions'])+1),('depth',len(raw['actions'])+1)]} if len(raw['actions'])>9 or max(raw['width'],raw['height'])>10 else {k:tiny for k in ['x','y','blocked','depth']}
 elif kind=='literature':
  prompt='Each before constraint [X,Y] requires X earlier than Y. Assign the draft ID violating each named constraint. The sole draft violating none is valid. Use each draft exactly once.'
  opts={k:list(raw['drafts']) for k in [*raw['before'],'valid']}
 elif kind=='screenwriter':
  prompt='At the gate the hero needs every listed item. Boat consumes lamp. Ignore scenes AFTER the gate. Find the routes that spent a lamp before the gate, lack map at gate, get lamp only later, and succeed. Use each route once.'
  opts={k:list(raw['drafts']) for k in ['spent','missing_map','late_lamp','success']}
 elif kind=='qa':
  prompt='Compare each passed count with its total independently. A single missing case means fail. Calculate total minus passed for each rule, choose the one with the greater difference. Deny if ANY rule or review is incomplete.'
  opts={'H1':['pass','fail'],'H2':['pass','fail'],'more_failures':['H1','H2','tie'],'release':['allow','deny']}
 elif kind=='av':
  p=ROOT/'acceptance/results/images'/raw['picture']
  if p.suffix.lower()!='.png' or p.stat().st_size>4*1024**2:raise ValueError('Use a PNG below 4 MiB')
  pic='data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()
  prompt='Look only at the square puzzle board above the landscape. Count its rows. Scan each row separately; add up all cyan diagonal mirror bars, both slash types, then separately sum the dark striped wall tiles. Locate the triangular crystal. The orange beam is not a mirror.'
  return [{'type':'image_url','image_url':{'url':pic}},{'type':'text','text':prompt}],dict(rows=list('34567'),mirrors=list(map(str,range(16))),blockers=list(map(str,range(16))),crystal=['top-left','bottom-left','top-right','bottom-right'])
 else:raise ValueError(kind)
 return prompt+'\n'+json.dumps(raw,separators=(',',':')),opts
class Worker(Agent):
 def __init__(self,id,role,files,out):
  self.role=id.lower()+'-'+role;self.files=files;self.model=CONFIG[role];self.folder=out;self.ctx=3072;self.threads=int(os.environ.get('DOI7_CPU','4'))
def collect(out,live=False,tasks=None,supervisor=None):
 out.mkdir(exist_ok=True,parents=True)
 people=read(TOP/'pairs/roster/roster.json')
 if tasks is None:tasks=read(BASE/'tasks.json')
 if not tasks or set(tasks)-set(people):raise ValueError('Unsupported job types')
 proposals={};problems=[]
 for role in ['gamedev','reader_a','reader_b','literature','screenwriter','av','qa']:
  if role not in tasks:continue
  loaded=None
  for j,seat in enumerate(['original','copy']):
   m=people[role][seat];id=m['id']
   if m!=read(TOP/'pairs/roster'/role/seat/'identity.json') or m['model']!=CONFIG[role] or m['partner']!=people[role]['original' if j else 'copy']['id']:raise ValueError(id)
   prompt,fields=brief(role,tasks[role],seat)
   if j:fields={k:v[::-1] for k,v in reversed(list(fields.items()))}
   schema=obj(**fields)
   system='You are '+id+' in the '+role+' team. Solve independently. '+('Double-check constraints in reverse order.' if j else 'Check each condition in order.')+' Return JSON only.'
   seed=1080+int(id[1:])+j*298
   ident=id.lower()+'-'+role
   path=out/(ident+'-propose.json')
   cfg=request_config(ident,prompt,130,.1,seed,system,schema)
   if not trace_ready(path,ident,'propose',cfg,CONFIG[role],quarantine_bad=live) and live:
    try:
     if not loaded:loaded=paths(role)
     with Worker(id,role,loaded,out) as engine:
      engine.ask('propose',prompt,limit=130,temp=.1,seed=seed,system=system,schema=schema)
    except (OSError,ValueError,RuntimeError,KeyError,TypeError) as exc:
     problems.append(dict(profile=id,status='inference_failed',detail=str(exc)[:200]))
     continue
   if not trace_ready(path,ident,'propose',cfg,CONFIG[role]):
    problems.append(dict(profile=id,status='missing_or_invalid'))
    continue
   rec=read(path);guess=json.loads(rec['answer'])
   proposals[id]=dict(role=role,guess=guess,seconds=rec['elapsed'],finish=rec['finish'])
   if supervisor is not None:supervisor.check_work(id,role,tasks[role],guess)
 if len(proposals)!=2*len(tasks):
  atomic_write_json(out/'Bang-chung-ho-so.json',dict(release='hold',profiles=proposals,problems=problems))
  raise ValueError('Thiếu hồ sơ có vết hợp lệ: '+', '.join(x['profile'] for x in problems))
 store(out/'proposals.json',proposals)
 return proposals
if __name__=='__main__':collect(BASE/'traces','--live' in sys.argv)

