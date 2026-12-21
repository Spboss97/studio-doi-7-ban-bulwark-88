from pathlib import Path
import os,json,sys,hashlib,time
BASE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('DOI7_HOME',BASE.parent/'release13/Doi7-13')).resolve()
sys.path.insert(0,str(ROOT/'team10'))
sys.path.insert(0,str(ROOT/'team11'))
from agents import Worker,paths,read,obj,CONFIG
from runtime import workers,reserve
from backend import trace_ready,request_config
os.environ['DOI7_CPU']=str(workers())
TEAM=read(ROOT/'pairs/roster/roster.json')
def send(id,key,prompt,limit=65,schema=None,system=None,temp=.05):
 role=list(TEAM)[int(id[1:])-1]
 entry=TEAM[role]['original' if id[0]=='G' else 'copy']
 assert entry['id']==id and entry['model']==CONFIG[role]
 out=BASE/'traces';out.mkdir(exist_ok=True)
 record=out/(id.lower()+'-'+role+'-'+key+'.json')
 system=system or f'You are {id}, RPG {role}. Respond concisely.'
 seed=3500+int(id[1:])+int(id[0]=='S')*300
 cfg=request_config(id.lower()+'-'+role,prompt,limit,temp,seed,system,schema)
 if trace_ready(record,id.lower()+'-'+role,key,cfg,CONFIG[role],quarantine_bad=True):
  return read(record)['answer']
 print('start',id,role,key,time.strftime('%T'),flush=True)
 with reserve(BASE/'run'/'compute.lock'):
  files=paths(role)
  with Worker(id,role,files,out) as agent:
   answer=agent.ask(key,prompt,limit=limit,temp=temp,seed=seed,system=system,schema=schema)
 print('finished',id,time.strftime('%T'),flush=True)
 return answer
def save(name,text):
 p=BASE/'run'/name
 if p.exists():assert p.read_text(encoding='utf8')==text
 else:p.write_text(text,encoding='utf8')
def code(t):
 import re
 m=re.search(r'\x60{3}(?:javascript|js)?\s*\n([\s\S]*?)\x60{3}',t)
 return (m.group(1) if m else t).strip()+'\n'
