"""Thử Studio 19 (staff19) bằng stub. python3 -I thu19.py <app> <ok|oracle> [map]. In tóm tắt JSON."""
import hashlib,json,os,shutil,stat,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP_SRC=Path(sys.argv[1]).resolve();MODE=sys.argv[2];N=int(sys.argv[3]) if len(sys.argv)>3 else 1
ROLES=['reader_a','reader_b','gamedev','literature','screenwriter','av','qa']
FILES={'reader_a':['reader_a0.gguf'],'reader_b':['reader_b0.gguf'],'gamedev':['coder.gguf'],'literature':['SmolLM2-360M-Instruct-Q4_K_M.gguf'],'screenwriter':['qwen2.5-0.5b-instruct-q4_k_m.gguf'],'av':['av0.gguf','avproj.gguf'],'qa':['qa.gguf']}
tmp=Path(tempfile.mkdtemp(prefix='s19-'));app=tmp/'Doi7-Studio'/'app';shutil.copytree(APP_SRC,app,ignore=shutil.ignore_patterns('work','__pycache__'))
shutil.rmtree(app/'story19'/'lessons',ignore_errors=True);shutil.rmtree(app/'story19'/'packs',ignore_errors=True)
kho=tmp/'kho';kho.mkdir();cfg={}
for role in ROLES:
 files=[]
 for n in FILES[role]:
  data=(n*400).encode()[:4096+len(n)];(kho/n).write_bytes(data)
  files.append({'local':n,'name':n,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()})
 cfg[role]={'repo':'stub/'+role,'revision':'0'*40,'license':'apache-2.0','files':files}
(app/'upgrade/models.json').write_text(json.dumps(cfg))
roster=json.loads((app/'pairs/roster/roster.json').read_text(encoding='utf-8-sig'))
for role in roster:
 for seat in ('original','copy'):roster[role][seat]['model']=cfg[role]
(app/'pairs/roster/roster.json').write_text(json.dumps(roster))
server=HERE/'stub_llama_server.py';server.chmod(server.stat().st_mode|stat.S_IEXEC)
os.environ.update(TEAM_SERVER=str(server),DOI7_HOME=str(app),DOI7_CPU='1')
(HERE/'STUB_MODE.json').write_text(json.dumps(json.loads(os.environ['MODES']) if os.environ.get('MODES') else {'*':MODE}))
out=app/'work'/'19-story-test';sys.path[:0]=[str(app),str(app/'team10'),str(app/'team11')]
import actors,agents
actors.BASE=out;actors.paths=agents.paths=lambda role:[kho/n for n in FILES[role]]
import staff19,backend
tf=b'translator-stub'*300;(kho/'tr.gguf').write_bytes(tf)
backend.CONFIG['translator']={'repo':'stub/translator','revision':'0'*40,'license':'apache-2.0','files':[{'name':'tr.gguf','size':len(tf),'sha256':hashlib.sha256(tf).hexdigest()}]}
FILES['translator']=FILES['assistant']=['tr.gguf']
if os.environ.get('MAPS'):
 from concurrent.futures import ThreadPoolExecutor
 def one(n):
  sub=out/('map%02d'%n);sub.mkdir(parents=True,exist_ok=True)
  pack,gate,log=staff19.work(sub,n);return n,gate['release'],gate['profiles'],len(log),bool(pack.get('vi'))
 with ThreadPoolExecutor(3) as pool:print(json.dumps(list(pool.map(one,staff19.map_list(os.environ['MAPS'])))))
 import threading;print('threads alive',threading.active_count())
 shutil.rmtree(tmp,ignore_errors=True);sys.exit(0)
try:
 pack,gate,log=staff19.work(out,N)
 import build19;build19.report(out);(HERE/"Doi-ngu-19.html").write_bytes((out/"Doi-ngu-19.html").read_bytes())
 res=dict(vi=bool(pack.get('vi')),gate=gate,items=len(log),passed=sum(r['passed'] for r in log),steps={r['key']+':'+r['profile']:r['steps'][-1] for r in log},lessons=sorted(p.stem for p in (app/'story19/lessons').glob('*.json')),checks=pack['checks'])
 if os.environ.get('KEEP'):shutil.copytree(out,os.environ['KEEP'],dirs_exist_ok=True)
 print(json.dumps(res,ensure_ascii=False,indent=1))
finally:shutil.rmtree(tmp,ignore_errors=True)
