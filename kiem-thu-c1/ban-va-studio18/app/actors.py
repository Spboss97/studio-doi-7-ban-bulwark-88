from pathlib import Path
import os,json,sys,hashlib,time
BASE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('DOI7_HOME',BASE.parent/'release13/Doi7-13')).resolve()
sys.path.insert(0,str(ROOT/'team10'))
sys.path.insert(0,str(ROOT/'team11'))
from agents import Worker,paths,read,obj,CONFIG
from runtime import workers,reserve
os.environ['DOI7_CPU']=str(workers())
TEAM=read(ROOT/'pairs/roster/roster.json')
def send(id,key,prompt,limit=65,schema=None,system=None,temp=.05):
 role=list(TEAM)[int(id[1:])-1]
 entry=TEAM[role]['original' if id[0]=='G' else 'copy']
 assert entry['id']==id and entry['model']==CONFIG[role]
 out=BASE/'traces';out.mkdir(exist_ok=True)
 record=out/(id.lower()+'-'+role+'-'+key+'.json')
 from doi7_guard import read_json_safe,quarantine
 rec=None
 if record.exists():
  rec,err=read_json_safe(record)
  if err or not isinstance(rec,dict) or 'answer' not in rec or 'request' not in rec:
   # C1: vết bị cắt khi gián đoạn. Cách ly rồi hỏi lại thay vì dừng cả lượt Tiếp tục.
   print('Vết dở',record.name,'-> cách ly',quarantine(record,'cat-giua-chung').name,flush=True)
   rec=None
 if rec is not None:
  if rec['request']['messages'][-1]['content']!=prompt:raise ValueError('Trace already exists, use new output directory')
  return rec['answer']
 print('start',id,role,key,time.strftime('%T'),flush=True)
 with reserve(BASE/'run'/'compute.lock'):
  files=paths(role)
  with Worker(id,role,files,out) as agent:
   answer=agent.ask(key,prompt,limit=limit,temp=temp,seed=3500+int(id[1:])+int(id[0]=='S')*300,system=system or f'You are {id}, RPG {role}. Respond concisely.',schema=schema)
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
